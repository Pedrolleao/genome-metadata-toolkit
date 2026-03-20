# pipeline — Unified Assembly + Taxonomy Pipeline

A single command that takes a list of NCBI genome assembly accessions and produces three output files:

- **Assembly metadata** — 26 columns
- **Taxonomy lineage** — 11 columns per unique taxID
- **Combined** — 36 columns, one row per assembly accession

## Installation

```bash
git clone https://github.com/Pedrolleao/genome-metadata-toolkit.git
cd genome-metadata-toolkit
pip install .
```

## Usage

```
pipeline run [FILE] [OPTIONS]
```

## See also

- **assembly_meta** — [`../assembly_meta/README.md`](../assembly_meta/README.md)
- **taxonkit** — [`../taxonkit/README.md`](../taxonkit/README.md)
