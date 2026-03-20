"""
runner.py — Core pipeline orchestration.
"""

import sys
from typing import Optional, Set

from pyassembly.db import open_db as open_assembly_db, get_cached, store_results
from pyassembly.fetcher import fetch_metadata, BATCH_SIZE
from pypipeline.taxonomy import load_tree, lineage_dict, TAXONOMY_COLS
from pypipeline.merger import (
    ASSEMBLY_HEADER, TAXONOMY_HEADER, COMBINED_HEADER,
    format_assembly_row, format_taxonomy_row, format_combined_row,
)


def _read_written_accessions(path: str, expected_header: str) -> Set[str]:
    written: Set[str] = set()
    try:
        with open(path) as fh:
            if fh.readline().rstrip("\n") != expected_header:
                return set()
            for line in fh:
                acc = line.split("\t")[0].strip()
                if acc:
                    written.add(acc)
    except FileNotFoundError:
        pass
    return written


def _read_written_taxids(path: str) -> Set[str]:
    written: Set[str] = set()
    try:
        with open(path) as fh:
            if fh.readline().rstrip("\n") != TAXONOMY_HEADER:
                return set()
            for line in fh:
                tid = line.split("\t")[0].strip()
                if tid:
                    written.add(tid)
    except FileNotFoundError:
        pass
    return written


def run(
    accessions: list, assembly_data_dir: str, taxonomy_data_dir: Optional[str],
    api_key: Optional[str], rebuild: bool, verbose: bool, show_progress: bool,
    assembly_out_path: str, taxonomy_out_path: str, combined_out_path: str,
) -> int:
    already_written: Set[str] = set()
    written_taxids: Set[str] = set()
    resuming = False

    if not rebuild:
        already_written = _read_written_accessions(combined_out_path, COMBINED_HEADER)
        written_taxids = _read_written_taxids(taxonomy_out_path)
        if already_written:
            resuming = True

    mode = "a" if resuming else "w"
    asm_fh = open(assembly_out_path, mode)
    tax_fh = open(taxonomy_out_path, mode)
    comb_fh = open(combined_out_path, mode)

    if not resuming:
        asm_fh.write(ASSEMBLY_HEADER + "\n")
        tax_fh.write(TAXONOMY_HEADER + "\n")
        comb_fh.write(COMBINED_HEADER + "\n")
        asm_fh.flush(); tax_fh.flush(); comb_fh.flush()

    tree = load_tree(data_dir_override=taxonomy_data_dir, rebuild=rebuild, verbose=verbose)
    conn = open_assembly_db(assembly_data_dir)
    pending = [a for a in accessions if a not in already_written]

    if not pending:
        conn.close()
        asm_fh.close(); tax_fh.close(); comb_fh.close()
        return 0

    batches = [pending[i: i + BATCH_SIZE] for i in range(0, len(pending), BATCH_SIZE)]
    try:
        from tqdm import tqdm as _tqdm
        iterator = _tqdm(batches, desc="Batches", unit="batch", file=sys.stderr) if show_progress else batches
    except ImportError:
        iterator = batches

    total_tax_written = 0
    try:
        for batch in iterator:
            batch_cache = {} if rebuild else get_cached(conn, batch)
            missing = [a for a in batch if a not in batch_cache]
            if missing:
                new_records = fetch_metadata(missing, api_key=api_key, show_progress=False, verbose=verbose)
                store_results(conn, new_records)
                for rec in new_records:
                    batch_cache[rec["accession"]] = rec
            for acc in batch:
                asm_rec = batch_cache.get(acc, {"accession": acc})
                tax_id = asm_rec.get("tax_id", "")
                tax_rec = lineage_dict(tree, tax_id)
                asm_fh.write(format_assembly_row(asm_rec) + "\n")
                tid_str = str(tax_id) if tax_id else ""
                if tid_str and tid_str not in written_taxids:
                    tax_fh.write(format_taxonomy_row(tax_id, tax_rec) + "\n")
                    written_taxids.add(tid_str)
                    total_tax_written += 1
                comb_fh.write(format_combined_row(asm_rec, tax_rec) + "\n")
            asm_fh.flush(); tax_fh.flush(); comb_fh.flush()
    finally:
        conn.close()
        asm_fh.close(); tax_fh.close(); comb_fh.close()

    return 0
