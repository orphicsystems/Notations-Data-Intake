# Phase M — Evidence / Model-State Integration Audit and Minimal Bridge

**Status:** audited, validated, and implemented — the smallest possible
footprint: **one new test file, zero new production code, zero changes
to DAF, zero changes to vendored `evidence`/`materials`.** This phase
proves the exact path Phase L's reconciliation identified — admitted
`Observation` → `materials.model_state.update()` → `ModelState` →
`predict()` — already works correctly using existing, unmodified public
interfaces on both sides, while honestly documenting the one real
DAF-source limitation the audit found: none of EDGAR, USGS, or NOAA can
honestly participate in the full chain without fabricating materials-
science semantics they do not have.

---

## Post-implementation report

### 1. Audit findings

Summarized in the pre-implementation report above (items 1–9); all
findings were reached by direct reading of `materials/model_state.py`,
`materials/results.py`, `materials/candidates.py`, `materials/campaign.py`,
`materials/decision.py`, `materials/analysis.py`, `evidence/types.py`,
`evidence/admission.py`, and the vendored test
`tests/test_materials_model_state.py`, none of which were modified.

### 2. Actual ModelState semantics

See item 1 above. `ModelState` is a deterministic empirical estimator —
sample mean/variance per `(formulation, property, target_context)` cell,
recomputed on demand, nothing incrementally accumulated, nothing
physically or causally modeled. Confirmed unchanged by this phase.

### 3. Actual Observation semantics

An `Observation` guarantees: content-addressed identity over
`(record_ids, extraction_method, content)`; an open, extractor-defined
`content` mapping with no required keys beyond non-emptiness; a
required, range-checked `confidence`; and `extracted_at` excluded from
identity. It guarantees NOTHING about `content`'s internal shape — the
"value" convention is a `materials`-side expectation of ONE particular
consumer (`update()`), never an `evidence`-layer contract.

### 4. "value" semantics

See item 5 above: scalar, numeric (`int`/`float`), required (no missing-
value support), no unit, no categorical support, read at exactly one
line of `materials/model_state.py`.

### 5. State-resolution decision

Preserved exactly as Phase 53 left it: `(formulation, property,
target_context)`, never `(formulation, property)` alone. This audit
re-derived and confirmed the reasoning independently rather than citing
it — no change made.

### 6. CanonicalState decision

Kept out of the Evidence → ModelState path — confirmed by direct
re-reading, not merely re-cited. See item 8 above.

### 7. Morpho decision

Not touched, not integrated. Its future attachment point remains
`CanonicalState → core.projection → Morpho`, per Phase L, reaffirmed
here. See item 9 above.

### 8. Bridge design

No new bridge abstraction. See items 13–14 above for the full
reasoning and the three designs considered.

### 9. Files changed

```
tests/test_model_state_integration.py   (new, 8 tests)
docs/PHASE_13_MODEL_STATE_INTEGRATION.md   (this file)
```

Nothing else. No file under `daf/` (production code), no file under
`vendor/scout-retrieval-agent/` (vendored `evidence`/`scout`/`materials`/
`core`/`morpho`) was touched.

### 10. Invariants preserved

All of Phase 52/53's invariants hold, unmodified, verified by this
phase's own tests (not merely re-asserted from the vendored suite):
immutable `ModelState` (`test_historical_model_state_is_unchanged_after_update`);
deterministic `ModelState.id`
(`test_deterministic_state_transition_same_inputs_same_state_id`);
`Prediction.state_id` correctness across sequential transitions
(`test_sequential_updates_and_predictions_reference_the_correct_state`);
`update(state, ...)` returning a new state, never mutating the old one
(same test); `predict`/`update` never touching `EvidencePool`
(`test_update_and_predict_never_access_evidencepool`, proven by
monkeypatching every `EvidencePool` method to raise and confirming
neither function trips it); no DAF dependency anywhere in
`materials.model_state` (`test_model_state_module_has_no_daf_dependency`,
AST-verified against the vendored source directly).

### 11. Information-loss analysis

See item 12 above — a table of preserved/transformed/ignored/unavailable
fields, concluding the transformation is minimally lossy at the durable-
storage level (nothing is discarded from the pool) and appropriately
lossy at the `ModelState` level (irrelevant metadata correctly excluded
from predictive state).

### 12. Revision semantics

`test_revised_artifact_version_does_not_automatically_mutate_model_state`
uses REAL USGS revision data (Phase H's own synthetic fixtures, real
adapter/extractor/orchestrator code) to prove directly: acquiring a
revised artifact version (same `artifact_id`, new `version_id`, `is_new
=True`) leaves an already-built `ModelState` byte-for-byte unchanged.
The sequence is, and must remain: revised evidence (an acquisition-layer
fact) → an explicit, separate `update()` call (a scientific-domain
decision, never automatic) → a new `ModelState`. DAF's acquisition layer
never silently mutates scientific state, confirmed by test, not merely
asserted by design intent.

### 13. Temporal semantics

`ModelState`/`Prediction`/`update`/`predict` have no temporal field —
confirmed and documented (item 11 above), not augmented. No time field
was added anywhere by this phase.

### 14. Real-data integration

`test_real_noaa_observation_reaches_the_evidence_boundary_in_a_durable_pool`
acquires a real (Phase I synthetic-fixture-backed, real-code) NOAA
water-level window through DAF's actual `daf.orchestration`/
`scout.pipeline.run_scout` path into a real `DurablePool`, confirms it
is genuinely durable and admitted, and confirms — empirically, not by
assertion — that its `content` has the numeric information `update()`
eventually wants (`content["readings"][i]["value"]`) one level deeper
than `update()` reads (`content["value"]` directly), and stops there
deliberately. `test_model_state_transition_from_a_fixture_result_shares_the_real_acquisition_pool`
then reuses the SAME `DurablePool` (already containing that real NOAA
evidence) for a controlled fixture experimental-campaign scenario,
proving the two coexist and that the full `update`/`predict` chain
works correctly against a `DurablePool`, not just a bare vendored
`EvidencePool`.

### 15. Tests

8 new tests in `tests/test_model_state_integration.py`, all deterministic,
none a large matrix or benchmark: real-evidence-boundary proof, fixture-
chain state transition, historical-state immutability, cross-fixture-
instance determinism, sequential update/predict consistency, USGS
revision-does-not-mutate-state, no-EvidencePool-access proof, no-DAF-
dependency proof.

### 16. Ruff

`ruff check tests/test_model_state_integration.py`: zero correctness
findings after removing four genuinely unused imports found during
development. The one remaining finding (`I001`, blank-line-separated
vendored/DAF import grouping) matches the same established, deliberate
style convention every EDGAR/USGS/NOAA integration test file in this
project already uses — matched, not refactored away, per every prior
phase's identical precedent.

### 17. Mypy

`mypy daf/` → **Success: no issues found in 42 source files** (unchanged
— this phase added no file under `daf/`, so DAF's own type-checked
surface is identical to Phase K's).

### 18. Full validation

`pytest tests/` (DAF, all ten phases): **270 passed** — 262 (Phases
A–L) + 8 new. Full vendored State-Space suite: **1273 passed, 0 failed,
0 files modified** — confirming this phase, like Phase L, never touched
a single vendored file, only read it and called its existing public
API from a new DAF-side test.

### 19. Remaining limitations

- No current DAF extractor (arXiv, EDGAR, USGS, NOAA, local_dataset,
  incremental_dataset) can honestly supply `ExperimentalResult`/
  `ActionCandidate` scaffolding, because none of their sources are
  materials-experiment results. This is not a defect to fix — it is an
  accurate reflection of what those sources actually are. A future
  source that genuinely IS an executed-experiment result (e.g. a lab
  instrument's data export) could connect meaningfully; none built so
  far is that shape, and none should be forced to pretend otherwise.
- The controlled fixture scenario in this phase's tests mirrors the
  vendored test suite's own `_setup()` pattern closely, by design (a
  proven, already-tested recipe, not a new invention) — but this means
  it is not independently novel science, only a faithful reuse of an
  existing, working example, exactly as intended.
- `materials.model_state.update()`'s reliance on a full
  `ExperimentalCampaign`/`ActionCandidate` assembly (itself requiring
  `materials.iteration`/`materials.candidates`/`materials.evaluation`/
  `materials.selection`/`materials.plan`/`materials.design`/
  `materials.campaign` — the Phase 27–44 pipeline) means connecting ANY
  new evidence to `ModelState`, from any source, always requires a
  deliberate, upstream act of experimental design (a `Criterion`, a
  `MaterialProgramQuery`) by a human or a future planning system — never
  something an acquisition layer alone can supply. This is accurately
  reflected, not worked around, by this phase's tests.
