"""
cli.py — argparse definitions and main dispatch for the unified pipeline.
"""

import argparse
import os
import sys
from pathlib import Path
from typing import List

DEFAULT_OUTPUT_DIR   = "."
DEFAULT_ASSEMBLY_OUT = "assembly_metadata.tsv"
DEFAULT_TAXONOMY_OUT = "taxonomy_lineage.tsv"
DEFAULT_COMBINED_OUT = "combined.tsv"
DEFAULT_ASSEMBLY_DATA_DIR = os.path.expanduser("~/.assembly_meta")
DEFAULT_TAXONOMY_DATA_DIR = os.path.expanduser("~/.taxonkit")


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


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pipeline", formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    run_p = sub.add_parser("run", help="Run the full pipeline on a list of assembly accessions.",
                           formatter_class=argparse.RawDescriptionHelpFormatter)
    run_p.add_argument("input", metavar="FILE")
    out_group = run_p.add_argument_group("output")
    out_group.add_argument("--output-dir", "-d", metavar="DIR", default=DEFAULT_OUTPUT_DIR)
    out_group.add_argument("--assembly-out", metavar="FILE", default=None)
    out_group.add_argument("--taxonomy-out", metavar="FILE", default=None)
    out_group.add_argument("--combined-out", metavar="FILE", default=None)
    data_group = run_p.add_argument_group("data")
    data_group.add_argument("--data-dir", metavar="DIR", default=DEFAULT_ASSEMBLY_DATA_DIR)
    data_group.add_argument("--taxonomy-dir", metavar="DIR", default=None)
    run_p.add_argument("--rebuild", action="store_true")
    run_p.add_argument("--api-key", metavar="KEY", default=None)
    run_p.add_argument("--no-progress", action="store_true")
    run_p.add_argument("--verbose", action="store_true")
    return parser


def _resolve_output_path(output_dir: str, filename_override, default_name: str) -> str:
    if filename_override:
        p = Path(filename_override)
        if p.is_absolute() or p.parent != Path("."):
            return str(p)
        return str(Path(output_dir) / p)
    return str(Path(output_dir) / default_name)


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "run":
        return _cmd_run(args)
    parser.print_help()
    return 1


def _cmd_run(args: argparse.Namespace) -> int:
    from pypipeline.runner import run
    accessions = _read_accessions(args.input)
    api_key = args.api_key or os.environ.get("NCBI_API_KEY")
    taxonomy_data_dir = args.taxonomy_dir or os.environ.get("TAXONKIT_DB") or DEFAULT_TAXONOMY_DATA_DIR
    output_dir = str(Path(args.output_dir).expanduser())
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    assembly_out = _resolve_output_path(output_dir, args.assembly_out, DEFAULT_ASSEMBLY_OUT)
    taxonomy_out = _resolve_output_path(output_dir, args.taxonomy_out, DEFAULT_TAXONOMY_OUT)
    combined_out = _resolve_output_path(output_dir, args.combined_out, DEFAULT_COMBINED_OUT)
    return run(
        accessions=accessions, assembly_data_dir=args.data_dir,
        taxonomy_data_dir=taxonomy_data_dir, api_key=api_key,
        rebuild=args.rebuild, verbose=args.verbose,
        show_progress=not args.no_progress,
        assembly_out_path=assembly_out, taxonomy_out_path=taxonomy_out, combined_out_path=combined_out,
    )
