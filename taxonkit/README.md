# pytaxonkit — Python NCBI Taxonomy Lineage Tool

A command-line tool that takes a list of NCBI taxonomic IDs (taxIDs) and returns
their full taxonomic lineage. Data is downloaded automatically from NCBI on first
run and cached locally for all future queries.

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
taxonkit lineage [FILE] [OPTIONS]
```

## See also

- **assembly_meta** — [`../assembly_meta/README.md`](../assembly_meta/README.md)
- **pipeline** — [`../pipeline/README.md`](../pipeline/README.md)
