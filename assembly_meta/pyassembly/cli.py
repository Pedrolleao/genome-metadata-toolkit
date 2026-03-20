"""
cli.py — argparse definitions and main dispatch.
"""

import argparse
import os
import sys
from pathlib import Path
from typing import List, Set

from .db import open_db, get_cached, store_results
from .fetcher import fetch_metadata, BATCH_SIZE
from .formatter import HEADER, format_record

DEFAULT_DATA_DIR = "~/.assembly_meta"


def _read_accessions(source: str) -> List[str]:
    if source == "-":
        lines = sys.stdin.read().splitlines()
    else:
        try:
            with open(source) as fh:
                lines = fh.read().splitlines()
        except FileNotFoundError:
            sys.exit(f"ERROR: Input file not found: {source}")
    accessions = [ln.strip() for ln in lines if ln.strip()]
    if not accessions:
        sys.exit("ERROR: No accessions provided.")
    return accessions


def _load_written_accessions(output_path: str) -> Set[str]:
    written: Set[str] = set()
    try:
        with open(output_path) as fh:
            first = fh.readline().rstrip("\n")
            if first != HEADER:
                return set()
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                acc = line.split("\t")[0]
                if acc:
                    written.add(acc)
    except FileNotFoundError:
        pass
    return written


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="assembly_meta",
        description="Retrieve NCBI assembly metadata for GCA/GCF accessions.",
    )
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    fetch = sub.add_parser(
        "fetch",
        help="Fetch metadata for a list of assembly accessions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    fetch.add_argument("input", metavar="FILE", help="Input file with one accession per line, or '-' for stdin.")
    fetch.add_argument("-o", "--output", metavar="FILE", default="-", help="Output file (default: stdout).")
    fetch.add_argument("--data-dir", metavar="DIR", default=DEFAULT_DATA_DIR)
    fetch.add_argument("--rebuild", action="store_true")
    fetch.add_argument("--api-key", metavar="KEY", default=None)
    fetch.add_argument("--no-progress", action="store_true")
    fetch.add_argument("--verbose", action="store_true")
    return parser


def _cmd_fetch(args: argparse.Namespace) -> int:
    accessions = _read_accessions(args.input)
    api_key = args.api_key or os.environ.get("NCBI_API_KEY")
    show_progress = not args.no_progress
    verbose = args.verbose

    already_written: Set[str] = set()
    resuming = False
    if args.output != "-" and not args.rebuild:
        already_written = _load_written_accessions(args.output)
        if already_written:
            resuming = True
            if verbose:
                print(f"  Resuming: {len(already_written)} accessions already in '{args.output}'.", file=sys.stderr)

    if args.output == "-":
        out_fh = sys.stdout
        opened = False
    elif resuming:
        out_fh = open(args.output, "a")
        opened = True
    else:
        out_fh = open(args.output, "w")
        opened = True

    conn = open_db(args.data_dir)
    try:
        if not resuming:
            out_fh.write(HEADER + "\n")
            out_fh.flush()

        pending = [a for a in accessions if a not in already_written]
        if not pending:
            return 0

        batches = [pending[i: i + BATCH_SIZE] for i in range(0, len(pending), BATCH_SIZE)]
        total_cached = 0
        total_fetched = 0

        try:
            from tqdm import tqdm as _tqdm
            iterator = _tqdm(batches, desc="Batches", unit="batch", file=sys.stderr) if show_progress else batches
        except ImportError:
            iterator = batches

        for batch in iterator:
            batch_cache = {} if args.rebuild else get_cached(conn, batch)
            total_cached += len(batch_cache)
            missing = [a for a in batch if a not in batch_cache]
            if missing:
                new_records = fetch_metadata(missing, api_key=api_key, show_progress=False, verbose=verbose)
                store_results(conn, new_records)
                for rec in new_records:
                    batch_cache[rec["accession"]] = rec
                total_fetched += len(new_records)
            for acc in batch:
                rec = batch_cache.get(acc, {"accession": acc})
                out_fh.write(format_record(rec) + "\n")
            out_fh.flush()
    finally:
        conn.close()
        if opened:
            out_fh.close()
    return 0


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "fetch":
        return _cmd_fetch(args)
    parser.print_help()
    return 1
