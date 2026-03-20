# assembly_meta — NCBI Assembly Metadata Tool

A command-line tool that takes a list of NCBI genome assembly accession numbers
(GCA_*/GCF_*) and retrieves full metadata for each one: organism information,
assembly statistics, BioProject and BioSample links, and the full environmental
and sampling context embedded in each BioSample record (geographic location,
coordinates, isolation source, MIxS environmental fields, depth, and more).
Results are fetched from the NCBI Datasets API and cached locally so that
re-running the same accessions is instant.

---

## Installation

```bash
git clone https://github.com/Pedrolleao/genome-metadata-toolkit.git
cd genome-metadata-toolkit
pip install .
```

Or from PyPI:

```bash
pip install genome-metadata-toolkit
```

## Usage

```
assembly-meta fetch [FILE] [OPTIONS]
```

## See also

- **taxonkit** — [`../taxonkit/README.md`](../taxonkit/README.md)
- **pipeline** — [`../pipeline/README.md`](../pipeline/README.md)
