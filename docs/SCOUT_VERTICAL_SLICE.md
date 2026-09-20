# SCOUT Live Ingestion — Vertical Slice

**Status:** implemented and passing. This is DAF Phase A/first-slice work,
per `docs/ARCHITECTURE_RECONNAISSANCE.md` section 19's phased sequence:
proving the existing SCOUT admission contract can ingest one real,
permitted external source end-to-end, before industrializing acquisition
at scale.

**Scope decision:** this implementation lives entirely inside
`Data-Acquisition-Fabric`, on `daf/`, with the existing State-Space
repository (`notationsystems/scout-retrieval-agent`) vendored, read-only,
as a pinned git submodule at `vendor/scout-retrieval-agent`. No file in
that submodule was modified. This repo has push access; the upstream
repo does not, and the user explicitly chose the "Data-Acquisition-Fabric
only" scope for this phase.

---

## Post-implementation report

### 1. Files changed

All new files; nothing pre-existing was modified.

```
.gitmodules                                              (new)
vendor/scout-retrieval-agent                              (new git submodule, pinned commit)
pyproject.toml                                            (new)
conftest.py                                               (new)
daf/__init__.py                                           (new)
daf/_vendor.py                                            (new)
daf/adapters/__init__.py                                  (new)
daf/adapters/arxiv.py                                     (new)
daf/extractors/__init__.py                                (new)
daf/extractors/arxiv.py                                   (new)
daf/vertical_slice.py                                     (new)
tests/fixtures/arxiv_single_entry_v1.xml                  (new)
tests/fixtures/arxiv_single_entry_v1_revised.xml          (new)
tests/fixtures/arxiv_two_entries.xml                      (new)
tests/fixtures/arxiv_entry_missing_id.xml                 (new)
tests/test_arxiv_adapter.py                               (new)
tests/test_arxiv_extractor.py                             (new)
tests/test_vertical_slice.py                              (new)
docs/SCOUT_VERTICAL_SLICE.md                              (new, this file)
```

### 2. Adapter/extractor added

`daf.adapters.arxiv.ArxivSourceAdapter` (real `SourceAdapter`) and
`daf.extractors.arxiv.ArxivExtractor` (real `Extractor`), both against
the public arXiv API, as designed above.

### 3. Exact evidence path (as actually exercised by the tests)

```
real arXiv API (or an injected fixture byte-string, for deterministic tests)
  -> ArxivSourceAdapter.fetch() -> RawDocument (one per <entry>)
  -> scout.pipeline.run_scout (UNMODIFIED)
       -> evidence.types.make_source/make_document/make_record
       -> evidence.admission.admit_document/admit_record (UNMODIFIED gate)
       -> ArxivExtractor.extract(record) -> ExtractionCandidate
       -> evidence.types.make_observation/make_referent/make_claimed_relationship
       -> evidence.admission.admit_observation/admit_referent/admit_claimed_relationship (UNMODIFIED gate)
       -> evidence.pool.EvidencePool.put_* (UNMODIFIED)
  -> ScoutFinding (source, document, record, observation, referents, relationships, ...)
```

### 4. Tests added

19 tests across three files, covering every one of the 10 required
properties (see inline docstrings/comments in the test files naming
which property each test proves) plus two additional structural tests
(multi-entry parsing, rejection of non-entry content):

- `tests/test_arxiv_adapter.py` — 6 tests (including one live network test)
- `tests/test_arxiv_extractor.py` — 4 tests
- `tests/test_vertical_slice.py` — 9 tests (the end-to-end admission-gate,
  provenance, identity, dedup/versioning, and boundary properties)

### 5. Validation results

```
$ pytest tests/ -v          -> 19 passed (including the live arXiv network test)
$ pytest (vendored repo)    -> 1273 passed, 0 failed, 0 modified  -- no regressions
$ ruff check daf/ tests/ conftest.py    -> All checks passed!
$ mypy daf/                              -> Success: no issues found in 7 source files
```

The live network test (`test_live_fetch_against_the_real_arxiv_api`) was
confirmed to actually exercise the real, live `export.arxiv.org` API
during this run — it is written to `pytest.skip()` cleanly on an `OSError`
so CI without network access degrades gracefully rather than failing.

### 6. Remaining bypasses

The interactive-workbench bypass documented in section 10 above remains
unaddressed — it lives in `scout-retrieval-agent`, out of this phase's
scope, and is recorded as a follow-up rather than silently left
undocumented.

### 7. Limitations

- `EvidencePool` remains fully in-memory; nothing acquired by this slice
  survives past one Python process (as designed for this phase — see
  `docs/ARCHITECTURE_RECONNAISSANCE.md` section 12).
- The vendored repo is consumed via a git submodule + `sys.path`
  injection (`daf/_vendor.py`), not a real package install, because
  `scout-retrieval-agent`'s own `pyproject.toml` has no `[build-system]`
  table. Its top-level package names (`evidence`, `scout`, `core`, etc.)
  are generic enough to risk collision in a larger environment — flagged
  in `daf/_vendor.py`'s own docstring.
- The `<entry>`-boundary extraction in `ArxivSourceAdapter` uses a regex
  over the raw response text rather than a namespace-aware XML parse, to
  guarantee byte-identical raw content preservation; this assumes arXiv's
  Atom output never contains a literal, unescaped `<entry>`/`</entry>`
  substring inside escaped text (true for well-formed XML, where such
  characters are always escaped as `&lt;`/`&gt;`).
- Only one source (arXiv) and one extraction method were built, exactly
  per the task's "ONE source only" instruction.
