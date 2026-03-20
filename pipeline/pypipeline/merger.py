"""
merger.py — Headers and row-format functions for the three pipeline outputs.
"""

from pyassembly.formatter import HEADER as _ASSEMBLY_HEADER, _FIELDS as _ASSEMBLY_FIELDS
from pypipeline.taxonomy import TAXONOMY_COLS

ASSEMBLY_HEADER = _ASSEMBLY_HEADER
TAXONOMY_HEADER = "\t".join(["tax_id"] + TAXONOMY_COLS)
COMBINED_HEADER = ASSEMBLY_HEADER + "\t" + "\t".join(TAXONOMY_COLS)


def format_assembly_row(rec: dict) -> str:
    values = []
    for key, _ in _ASSEMBLY_FIELDS:
        val = rec.get(key, "")
        values.append("" if val is None else str(val))
    return "\t".join(values)


def format_taxonomy_row(tax_id, tax_rec: dict) -> str:
    cols = [str(tax_id)]
    for field in TAXONOMY_COLS:
        val = tax_rec.get(field, "")
        cols.append("" if val is None else str(val))
    return "\t".join(cols)


def format_combined_row(asm_rec: dict, tax_rec: dict) -> str:
    asm_part = format_assembly_row(asm_rec)
    tax_part = "\t".join("" if tax_rec.get(f) is None else str(tax_rec.get(f, "")) for f in TAXONOMY_COLS)
    return asm_part + "\t" + tax_part
