# genome-metadata-toolkit

A suite of Python command-line tools for retrieving NCBI genome assembly metadata, taxonomic lineages, and running both together in a unified pipeline.

[![CI](https://github.com/Pedrolleao/genome-metadata-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/Pedrolleao/genome-metadata-toolkit/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/genome-metadata-toolkit.svg)](https://pypi.org/project/genome-metadata-toolkit/)
[![Python](https://img.shields.io/pypi/pyversions/genome-metadata-toolkit.svg)](https://pypi.org/project/genome-metadata-toolkit/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Tools

| Tool | Description | CLI command |
|------|-------------|-------------|
| **assembly_meta** | Fetch assembly statistics and BioSample environmental attributes for GCA_*/GCF_* accessions from the NCBI Datasets API | `assembly-meta fetch FILE` |
| **taxonkit** | Retrieve full NCBI taxonomic lineage for any taxID; data downloaded automatically on first run | `taxonkit lineage FILE` |
| **pipeline** | Run both tools together — produces three synchronized TSV files (assembly, taxonomy, combined) in one command | `pipeline run FILE` |

---

## Installation

```bash
git clone https://github.com/Pedrolleao/genome-metadata-toolkit.git
cd genome-metadata-toolkit
pip install .
```

With optional progress bars:

```bash
pip install ".[progress]"
```

Or from PyPI:

```bash
pip install genome-metadata-toolkit
```

---

## Quick start

```bash
# Fetch assembly metadata for a list of accessions
assembly-meta fetch accessions.txt -o assembly_metadata.tsv

# Get taxonomic lineage for a list of taxIDs
taxonkit lineage taxids.txt -o lineage.tsv

# Run the full pipeline (assembly + taxonomy + combined) in one command
pipeline run accessions.txt -d results/
```

---

## Documentation

Each tool has its own detailed README and technical Wiki:

- **assembly_meta** — [`assembly_meta/README.md`](assembly_meta/README.md) · [`assembly_meta/Wiki.md`](assembly_meta/Wiki.md)
- **taxonkit** — [`taxonkit/README.md`](taxonkit/README.md) · [`taxonkit/Wiki.md`](taxonkit/Wiki.md)
- **pipeline** — [`pipeline/README.md`](pipeline/README.md) · [`pipeline/Wiki.md`](pipeline/Wiki.md)

---

## Requirements

- Python 3.10 or newer
- `requests` (for NCBI API calls)
- `tqdm` (optional, for progress bars)

---

## License

MIT — see [LICENSE](LICENSE).
