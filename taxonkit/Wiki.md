# pytaxonkit — Technical Wiki

## What is this program and why does it exist?

Every living organism known to science has been assigned a unique number by
NCBI called a **taxID** (taxonomic identifier). NCBI also maintains a complete
**taxonomy tree** — a hierarchical classification of all life with over
2 million nodes.

pytaxonkit answers one question: **given a list of taxIDs, what is the full
taxonomic lineage of each one?**

---

## The four stages

1. **Obtain the data** — download NCBI's taxonomy dump if not already present
2. **Build the index** — parse `.dmp` files and store them in a SQLite database
3. **Load the tree** — read the entire taxonomy into memory as Python dicts
4. **Query and output** — walk the tree for every taxID and write results

---

## Stage 1 — Obtaining the data

NCBI publishes its taxonomy as `taxdump.tar.gz` (~69 MB compressed) on the
NCBI FTP server. Only four files are needed: `nodes.dmp`, `names.dmp`,
`merged.dmp`, `delnodes.dmp`. Download uses HTTP Range requests for
resume support, with up to 10 retries.

---

## Stage 2 — Building the index

The `.dmp` files are parsed once and stored in `taxonomy.db` (SQLite).
This is a one-time operation taking ~30–60 s. All future runs skip this step.

---

## Stage 3 — Loading the tree into memory

The entire database is read into RAM (~2–3 s, ~150 MB) as four Python dicts:

- **`parent_of`** — taxID → parent taxID
- **`rank_of`** — taxID → rank
- **`name_of`** — taxID → scientific name
- **`merged`** — old taxID → new taxID
- **`deleted`** — set of deleted taxIDs

After loading, every query is answered by dict lookups — no disk access.

---

## Stage 4 — Querying

To find the lineage of any taxID, the program **walks up the tree** from the
taxID to the root (taxID 1), collecting names/ranks/IDs at each step, then
reverses to give top-down order. Typical depth: 25–40 steps. Results are
cached so shared ancestors are only computed once.

**Deleted taxIDs** — empty lineage written, warning to stderr.
**Merged taxIDs** — automatically redirected to current ID, warning to stderr.

---

## The three output formats

- **`lineage`** — `taxid\tname1;name2;...`
- **`canonical`** — 9-column table with fixed ranks (superkingdom→species)
- **`taxids`** — lineage plus taxID chain as third column

**Note on 2025 NCBI rank rename:** NCBI renamed "superkingdom" to "domain"
for Bacteria/Archaea/Eukaryota. pytaxonkit maps both to the `superkingdom`
column automatically.

---

## File and folder layout

```
taxonkit/
├── taxonkit.py
└── pytaxonkit/
    ├── __init__.py
    ├── data.py       download, extract, parse .dmp files
    ├── db.py         SQLite schema and index builder
    ├── traversal.py  in-memory tree and lineage walker
    ├── formatter.py  output format functions
    └── cli.py        argparse CLI

~/.taxonkit/
    ├── taxdump.tar.gz
    ├── nodes.dmp / names.dmp / merged.dmp / delnodes.dmp
    └── taxonomy.db
```

---

## Performance

- First run: download + ~30–60 s index build
- Subsequent runs: ~2–3 s tree load; 100,000 taxID queries: ~1–3 s
