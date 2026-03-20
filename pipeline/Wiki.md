# pipeline — Technical Wiki

## What is this tool and why does it exist?

The pipeline wrapper answers the question: **given a list of genome assembly
accession numbers, what do I know about where each one came from, what organism
it represents, and how that organism fits into the tree of life?**

Answering that question requires two separate data sources:

- **NCBI Datasets API** — assembly statistics and BioSample environmental context
- **NCBI Taxonomy** — full lineage from root to species for any taxID

Both are handled by `assembly_meta` (`pyassembly`) and `pytaxonkit` as
co-installed packages. The pipeline imports from both without modifying either.

---

## The big picture

```
pipeline run accessions.txt -d results/ --verbose
```

1. **Read input** — load accessions from the file or stdin
2. **Load taxonomy** — ensure NCBI taxonomy data is present, load full tree into RAM
3. **Process batches** — for each batch of 200 accessions: cache check → API fetch → taxonomy lookup → write three outputs
4. **Finish** — close all files, report summary

---

## Stage 2 — Loading the taxonomy tree

`pytaxonkit`'s `load_all()` reads the entire NCBI taxonomy SQLite database
into four Python dicts: `parent_of`, `rank_of`, `name_of`, `merged`, and a
`deleted` set. One-time cost: ~3 s and ~150 MB RAM. All subsequent lineage
queries are pure dict lookups.

---

## Stage 3 — Processing batches

For each batch of 200 accessions:
1. Check assembly SQLite cache
2. Fetch missing accessions from the NCBI Datasets API
3. Look up lineage for each taxID via the in-memory taxonomy tree
4. Write and flush all three output files

---

## Resume mechanism

**Layer 1** — Assembly SQLite cache (shared with `assembly_meta`).

**Layer 2** — `combined.tsv` is the master resume checkpoint. On re-run,
accessions already in it are skipped in all three output files (append mode).

**Layer 3** — `taxonomy_lineage.tsv` taxID set is restored on startup so the
taxonomy file stays deduplicated across interrupted runs.

---

## File and folder layout

```
pipeline/
├── pipeline.py
└── pypipeline/
    ├── __init__.py
    ├── taxonomy.py   wraps pytaxonkit
    ├── merger.py     wraps pyassembly.formatter
    ├── runner.py     core batch loop
    └── cli.py        argparse + orchestration

~/.assembly_meta/cache.db
~/.taxonkit/taxonomy.db
```

---

## Performance

| Stage | Cost |
|---|---|
| Read input | Negligible |
| Load taxonomy | ~3 s (once per run) |
| Assembly API (no key) | ~N/200 × 0.2 s |
| Assembly API (with key) | ~N/200 × 0.1 s |
| Taxonomy lookup | ~0 s per record |
| Writing output | Negligible |
