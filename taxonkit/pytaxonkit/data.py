"""Download, extract, and parse NCBI taxonomy dump files."""

import os
import sys
import tarfile
import urllib.request
from pathlib import Path
from typing import Generator, Optional, Tuple

TAXDUMP_URL = "https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump.tar.gz"
NEEDED_FILES = {"nodes.dmp", "names.dmp", "merged.dmp", "delnodes.dmp"}
DB_FILENAME = "taxonomy.db"


def get_data_dir(override: Optional[str] = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    env = os.environ.get("TAXONKIT_DB")
    if env:
        return Path(env).expanduser().resolve()
    return Path.home() / ".taxonkit"


def ensure_data_available(data_dir: Path, force_download: bool = False, verbose: bool = False) -> None:
    from pytaxonkit.db import db_is_valid, build_index, open_db
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = data_dir / DB_FILENAME
    if not force_download and db_path.exists():
        conn = open_db(data_dir)
        if db_is_valid(conn):
            conn.close()
            return
        conn.close()
    dmp_files_present = all((data_dir / f).exists() for f in NEEDED_FILES)
    if not dmp_files_present or force_download:
        download_taxdump(data_dir, verbose=verbose)
        extract_taxdump(data_dir, verbose=verbose)
    build_index(data_dir, verbose=verbose)


def download_taxdump(data_dir: Path, verbose: bool = False, max_retries: int = 10) -> None:
    dest = data_dir / "taxdump.tar.gz"
    try:
        from tqdm import tqdm
        _has_tqdm = True
    except ImportError:
        _has_tqdm = False
    CHUNK = 1 << 17
    for attempt in range(1, max_retries + 1):
        existing = dest.stat().st_size if dest.exists() else 0
        try:
            req_head = urllib.request.Request(TAXDUMP_URL, method="HEAD")
            with urllib.request.urlopen(req_head, timeout=30) as resp:
                total_size = int(resp.headers.get("Content-Length", 0))
        except Exception:
            total_size = 0
        if existing > 0 and existing == total_size:
            return
        headers = {}
        if existing > 0:
            headers["Range"] = f"bytes={existing}-"
        req = urllib.request.Request(TAXDUMP_URL, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                mode = "ab" if existing > 0 else "wb"
                if _has_tqdm:
                    pbar = tqdm(unit="B", unit_scale=True, unit_divisor=1024, miniters=1,
                                desc="Downloading taxdump", total=total_size if total_size > 0 else None,
                                initial=existing, file=sys.stderr)
                with open(dest, mode) as fh:
                    while True:
                        chunk = resp.read(CHUNK)
                        if not chunk:
                            break
                        fh.write(chunk)
                        if _has_tqdm:
                            pbar.update(len(chunk))
                if _has_tqdm:
                    pbar.close()
        except Exception as exc:
            print(f"\n[data] Download error (attempt {attempt}): {exc}", file=sys.stderr)
            if attempt == max_retries:
                raise
            import time
            time.sleep(2 * attempt)
            continue
        final_size = dest.stat().st_size
        if total_size > 0 and final_size < total_size:
            if attempt == max_retries:
                raise RuntimeError(f"Download incomplete after {max_retries} attempts")
            import time
            time.sleep(2 * attempt)
            continue
        return
    raise RuntimeError(f"Failed to download {TAXDUMP_URL} after {max_retries} attempts")


def extract_taxdump(data_dir: Path, verbose: bool = False) -> None:
    archive = data_dir / "taxdump.tar.gz"
    with tarfile.open(archive, "r:gz") as tf:
        members = [m for m in tf.getmembers() if m.name in NEEDED_FILES]
        for member in members:
            member.name = Path(member.name).name
        tf.extractall(path=data_dir, members=members)


def parse_nodes_dmp(path: Path) -> Generator[Tuple[int, int, str], None, None]:
    sep = "\t|\t"
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\t|\n").split(sep)
            if len(parts) < 3:
                continue
            try:
                taxid = int(parts[0])
                parent = int(parts[1])
            except ValueError:
                continue
            yield taxid, parent, parts[2]


def parse_names_dmp(path: Path) -> Generator[Tuple[int, str], None, None]:
    sep = "\t|\t"
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\t|\n").split(sep)
            if len(parts) < 4:
                continue
            if parts[3].strip() != "scientific name":
                continue
            try:
                taxid = int(parts[0])
            except ValueError:
                continue
            yield taxid, parts[1]


def parse_merged_dmp(path: Path) -> Generator[Tuple[int, int], None, None]:
    sep = "\t|\t"
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\t|\n").split(sep)
            if len(parts) < 2:
                continue
            try:
                old = int(parts[0])
                new = int(parts[1])
            except ValueError:
                continue
            yield old, new


def parse_delnodes_dmp(path: Path) -> Generator[int, None, None]:
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.split("\t")
            if not parts:
                continue
            try:
                yield int(parts[0])
            except ValueError:
                continue
