"""Output format functions for lineage results."""

from typing import List
from pytaxonkit.traversal import LineageResult

CANONICAL_RANKS = ["superkingdom", "kingdom", "phylum", "class", "order", "family", "genus", "species"]

RANK_ALIASES: dict = {
    "domain": "superkingdom",
    "acellular root": "superkingdom",
}

LINEAGE_HEADER = "taxid\tlineage"
CANONICAL_HEADER = "taxid\tsuperkingdom\tkingdom\tphylum\tclass\torder\tfamily\tgenus\tspecies"
TAXIDS_HEADER = "taxid\tlineage\ttaxids"


def _rank_to_canonical(rank: str) -> str:
    r = rank.lower()
    return RANK_ALIASES.get(r, r)


def format_lineage(result: LineageResult, delimiter: str = ";") -> str:
    if not result.names:
        return f"{result.input_taxid}\t"
    return f"{result.input_taxid}\t{delimiter.join(result.names)}"


def format_canonical(result: LineageResult, delimiter: str = ";") -> str:
    rank_to_name: dict = {}
    for rank, name in zip(result.ranks, result.names):
        canonical = _rank_to_canonical(rank)
        if canonical in CANONICAL_RANKS and canonical not in rank_to_name:
            rank_to_name[canonical] = name
    cols = [str(result.input_taxid)]
    for rank in CANONICAL_RANKS:
        cols.append(rank_to_name.get(rank, ""))
    return "\t".join(cols)


def format_taxids(result: LineageResult, delimiter: str = ";") -> str:
    if not result.names:
        return f"{result.input_taxid}\t\t"
    name_str = delimiter.join(result.names)
    id_str = delimiter.join(str(t) for t in result.taxids)
    return f"{result.input_taxid}\t{name_str}\t{id_str}"


def format_result(result: LineageResult, mode: str = "lineage", delimiter: str = ";") -> str:
    if mode == "lineage":
        return format_lineage(result, delimiter)
    elif mode == "canonical":
        return format_canonical(result, delimiter)
    elif mode == "taxids":
        return format_taxids(result, delimiter)
    else:
        raise ValueError(f"Unknown format mode: {mode!r}")
