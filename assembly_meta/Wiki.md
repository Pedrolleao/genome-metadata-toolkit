# assembly_meta — Technical Wiki

## What is this tool and why does it exist?

Every genome assembly publicly deposited in NCBI is assigned a unique accession
number in the format **GCA_XXXXXXXXX.V** (GenBank) or **GCF_XXXXXXXXX.V**
(RefSeq), where X is a nine-digit number and V is a version. These accessions
are how researchers refer to specific genome sequences in publications and
databases.

Beyond the raw sequence, each assembly comes with a rich set of **metadata**:
which organism it belongs to, how complete the assembly is, how large the
genome is, which BioProject funded the work, and so on. This information lives
in NCBI's Datasets system but requires API calls to retrieve — which is slow
and repetitive to do manually for more than a handful of accessions.

assembly_meta answers one question: **given a list of GCA/GCF accessions,
retrieve the full metadata for each one — including the environmental and
sampling context from its linked BioSample record — and write it as a flat
table.** It caches everything locally so that re-running the same accessions
never hits the network again.

---

## The big picture: what happens when you run the program?

When you run a command like:

```bash
python3 assembly_meta.py fetch accessions.txt -o results.tsv
```

The program goes through four stages, in order:

1. **Read input** — load accessions from the file or stdin
2. **Check the cache** — look up which accessions are already stored locally
3. **Fetch from NCBI** — query the API for any accessions not in the cache
4. **Write output** — stream results to the output file as each batch completes

---

## Stage 2 — Cache lookup

Every accession successfully fetched from NCBI is stored in a local
**SQLite database** at `~/.assembly_meta/cache.db`. The cache lookup
chunks the input into batches of 900 accessions to stay under SQLite's
999-variable limit.

---

## Stage 3 — Fetching from NCBI

The program calls the **NCBI Datasets v2 REST API** directly:

```
GET https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/{accessions}/dataset_report
```

Batches of 200 accessions are sent per request. Rate limiting: 5 req/s
(10 req/s with an API key), with exponential backoff on HTTP 429.

---

## Stage 4 — Writing output

Results are written **streaming** — the header row is flushed immediately,
then each batch of 200 rows is written and flushed to disk before the next
batch begins. Output always reflects a consistent state.

---

## Resume mechanism

**Layer 1 — SQLite cache**: every fetched batch is stored immediately.
On re-run, cached accessions are instant hits with no API calls.

**Layer 2 — Output file resume**: when `--output FILE` is used and the file
exists, the tool reads which accessions are already in it, opens in append
mode, and skips those accessions entirely.

`--rebuild` disables both layers and re-fetches everything from scratch.

---

## File and folder layout

```
assembly_meta/
├── assembly_meta.py       Entry point.
└── pyassembly/
    ├── __init__.py
    ├── fetcher.py         NCBI API calls, batching, rate limiting.
    ├── db.py              SQLite cache.
    ├── formatter.py       HEADER constant and format_record().
    └── cli.py             CLI, resume detection, streaming output.

~/.assembly_meta/
    └── cache.db
```

---

## Performance

| Accessions | Batches | ~Time (no key) | ~Time (with key) |
|---|---|---|---|
| 200 | 1 | ~1 s | ~1 s |
| 1,000 | 5 | ~5 s | ~3 s |
| 5,000 | 25 | ~25 s | ~13 s |
| 50,000 | 250 | ~4 min | ~2 min |
