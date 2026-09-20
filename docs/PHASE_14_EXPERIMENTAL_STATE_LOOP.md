# Phase N — Experimental Result → ModelState Closed-Loop Integration

**Status:** audited, implemented, and validated — again the smallest
possible footprint: **one new test file, zero new production code.**
This phase proves the complete, executable scientific state-transition
loop `ModelState_t → predict → ActionCandidate → ExperimentalCampaign →
ExperimentalCampaignEntry → ExperimentalResult → Observation → update()
→ ModelState_(t+1)` object-by-object, extends it to a three-state
trajectory with recoverability, proves trajectory-level (not just
single-step) determinism, and — the one genuinely new piece of coverage
neither Phase M nor the vendored suite exercised directly — proves the
information-value seam (`materials.information.estimate_information_value`
+ `materials.model_state.ModelStateInformationValueModel`) correctly
reports a "before vs. after" change in predictive uncertainty across a
real state transition.

---

## Post-implementation report (deliverable, per section 21)

### 1. Architecture audit

See the pre-implementation report above (items 1–8) — reached by direct
reading of `materials/model_state.py`, `materials/results.py`,
`materials/candidates.py`, `materials/campaign.py`, `materials/design.py`,
`materials/information.py`, and the vendored test
`tests/test_materials_model_state.py`, none of which were modified.
`materials/decision.py`/`materials/analysis.py`/`materials/value.py`
were re-confirmed against Phase M's own prior audit and found unchanged
and correctly understood there; not re-derived from scratch here where
Phase M's findings already stood.

### 2. Actual object lifecycle

```
MaterialProgramQuery + Criterion(s)
        │  reevaluate_program(pool, engine, query, criteria)
        ▼
MaterialsIteration (program_answer, decision, audit, gap_analysis, specification)
        │  generate_candidates(iteration.specification)
        ▼
CandidateSet → ActionCandidate (id, action_class, formulation, property, target_context, ...)
        │  evaluate_candidates → select_candidates → assemble_experiment_plan
        │  → assemble_experimental_design → assemble_experimental_campaign
        ▼
ExperimentalCampaign { entries: Tuple[ExperimentalCampaignEntry, ...] }
        │  make_experimental_result(campaign, entry, content, record_id, extracted_at)
        ▼
ExperimentalResult (candidate_id, formulation, property, content)
        │  admit_experimental_result(pool, result, confidence)
        ▼
Observation (admitted, durable) + ClaimedRelationship (tested_during)
        │  update(state, candidate, result, observation)
        ▼
ModelState_(t+1)
        │  predict(state, candidate)
        ▼
Prediction (predicted_value, uncertainty, state_id, model_state_key)
```

### 3. State-transition diagram

```
S0 (EMPTY_MODEL_STATE)
  │  predict(S0, candidate) -> Prediction(predicted_value=None, sample_count=0)
  │  update(S0, candidate, result_1, observation_1)
  ▼
S1
  │  predict(S1, candidate) -> Prediction(predicted_value=76.0, uncertainty=None, sample_count=1)
  │  estimate_information_value(candidate, iteration, ModelStateInformationValueModel(S1)) -> NOT_DETERMINABLE
  │  update(S1, candidate, result_2, observation_2)
  ▼
S2
  │  predict(S2, candidate) -> Prediction(predicted_value=80.0, uncertainty=16.0, sample_count=2)
  │  estimate_information_value(candidate, iteration, ModelStateInformationValueModel(S2)) -> ESTIMATED(16.0)
```

`S0.id != S1.id != S2.id`, all pairwise distinct; `S0`/`S1` remain
independently re-predictable after `S2` exists, with results identical
to what was computed at the time (`test_three_state_trajectory_with_recoverability`).

### 4. Experiment/result semantics

An `ExperimentalResult` is "what was actually obtained" for one campaign
entry — `content` is an open mapping the caller supplies, required to
already include `content["property"]` matching the entry's property
(enforced, never injected). No confidence/quality/probability field
exists on it; confidence is supplied separately, at admission time, to
`admit_experimental_result`.

### 5. Observation semantics

Unchanged from Phase M's audit: content-addressed identity over
`(record_ids, extraction_method, content)`, `confidence`/`extracted_at`
excluded from identity, `content` fully open. This phase's tests
directly inspect `observation.content.get("value")`,
`observation.record_ids`, and `observation.id` at the object level
(`test_full_object_by_object_state_transition_loop`), not merely
trusting that `update()` succeeded.

### 6. ModelState transition semantics

Proven directly: `update()` returns a new `ModelState` whose relevant
cell gains exactly one new `Sample(value, observation_id)`; the prior
`ModelState` object is provably unchanged (`state_t.samples == {}` still
holds after `update()` returns); `Prediction.state_id` always matches
the state it was computed against, at every point in a 3-state
trajectory.

### 7. DAF boundary

Untouched. `daf/` gained no new file, no modified file. `DurablePool` is
used in every test exactly as `daf.storage.durable_pool.DurablePool` —
DAF's own, unmodified, Phase K-built class — demonstrating (not merely
asserting) that DAF's durable evidence storage and the materials-side
experimental/state machinery compose with zero coupling of ownership:
DAF never constructs, references, or imports `ModelState`/`ActionCandidate`/
`ExperimentalResult` anywhere in its own code (confirmed unchanged since
Phase L/M's own AST-level checks — this phase adds no new DAF-side
import to check, since it adds no DAF-side code at all).

### 8. SCOUT boundary

Untouched. Every admission in this phase's tests goes through the
unmodified `evidence.admission` gates (`admit_document`/`admit_record`/
`admit_referent`/`admit_observation`/`admit_claimed_relationship`),
exactly as `scout.pipeline.run_scout` itself does for DAF's own
acquisitions. No vendored file was modified; the vendored regression
suite (1273 tests) passes unchanged.

### 9. CanonicalState decision

Not introduced. This phase's audit of the full multi-step trajectory —
including the information-value seam — found no computation anywhere in
`materials.model_state`/`materials.information`/`materials.candidates`/
`materials.campaign` that references or requires `core.canonical` in any
form. The Phase L/M finding stands, reconfirmed against this phase's
broader scope: `CanonicalState` is genuinely irrelevant to the Evidence
→ ModelState loop, not merely unused by convenience.

### 10. Information-value boundary

**Fully supported by existing machinery, now proven by test.**
`test_information_value_before_and_after_state_update` demonstrates the
complete `state → uncertainty/information gap → candidate → experiment →
result → updated state` loop section 13 asks about, using
`ModelStateInformationValueModel` + `estimate_information_value` exactly
as they already exist: before a second, independent observation exists,
the model honestly reports `NOT_DETERMINABLE` (not a fabricated number);
after it exists, it reports the real sample variance (`16.0`), matching
`predict()`'s own computation exactly. `estimate_before.information_value
== estimate_after.information_value` confirms only the MODEL's own
number changed between the two calls — the underlying structural
candidate/requirement/gap/audit chain (Phase 46) was correctly
unaffected, proving the "before vs. after" comparison is honest and not
an artifact of re-evaluating something that should have stayed fixed.
**No active-learning/selection/ranking logic exists or was added** —
this seam only ever answers "how uncertain is the model at this state,"
never "which experiment should be run next."

### 11. Implementation

Zero production code. One new test file:
`tests/test_experimental_state_loop.py` (5 tests, ~290 lines, including
one shared campaign-assembly helper and one shared result-admission
helper, both reused across all 5 tests).

### 12. Tests

1. `test_full_object_by_object_state_transition_loop` — section 15's
   required test: inspects the actual `ActionCandidate`/
   `ExperimentalCampaign`/`ExperimentalCampaignEntry`/`ExperimentalResult`/
   `Observation`/`ModelState`/`Prediction` objects at every boundary, not
   merely final success.
2. `test_three_state_trajectory_with_recoverability` — section 18: S0 →
   S1 → S2, all pairwise distinct, S0/S1 independently re-predictable
   after S2 exists with byte-identical results.
3. `test_trajectory_is_deterministic_when_repeated` — section 7,
   extended beyond Phase M's single-step determinism proof to a whole
   two-transition trajectory, built independently twice.
4. `test_information_value_before_and_after_state_update` — section 13,
   genuinely new coverage (see item 10 above).
5. `test_revised_evidence_in_the_durable_pool_does_not_mutate_existing_state`
   — sections 8/16/17 combined: new evidence admitted into the SAME
   durable pool an existing `ModelState` was built from never
   retroactively changes that state.

### 13. Determinism proof

`test_trajectory_is_deterministic_when_repeated`: two independently
constructed pools/campaigns/results (separate `tmp_path` roots, fresh
objects throughout) produce identical `candidate.id`, `s1.id`, and
`s2.id`. Combined with `test_three_state_trajectory_with_recoverability`'s
re-prediction checks, this covers both "the same trajectory reproduces
the same identities" and "a historical state's own answer never drifts
after later states are built."

### 14. Historical-state proof

Embedded in tests 1, 2, and 5 above: `state_t.samples == {}` (test 1)
and `predict(s0, candidate) == prediction_s0` /
`predict(s1, candidate) == prediction_s1` (test 2) after later states
exist; test 5 additionally proves a historical state survives NEW,
UNRELATED evidence being admitted into its own source pool afterward.

### 15. Trajectory proof

`test_three_state_trajectory_with_recoverability` (item 2 above) is the
first concrete demonstration in this repository of a 3-point State-Space
trajectory built entirely from real (if fixture-scoped) experimental
observations, with every state independently recoverable — the
literal "S0 → S1 → S2" the task's stop condition names explicitly.

### 16. Durable-pool integration

Every test in this phase uses `daf.storage.durable_pool.DurablePool`,
never a bare `EvidencePool` — extending Phase M's single-transition
proof to a full multi-state trajectory plus the information-value seam,
still with zero coupling: `DurablePool` is used exactly as DAF's own
acquisition code would use it, and the materials-side machinery never
knows or cares that the pool happens to be durable.

### 17. Remaining limitations

- Identical to Phase M's own honestly-stated limitation, unchanged: no
  current DAF source (EDGAR, USGS, NOAA, arXiv, local/incremental
  dataset) can supply a real `ExperimentalResult`/`ActionCandidate`,
  because none represent an executed materials experiment. This phase's
  trajectory, like Phase M's, is built from a controlled fixture
  scenario for that reason — an accurate reflection of what these
  sources are, not a limitation this phase's tests could or should paper
  over.
- The information-value proof (item 10) demonstrates the seam is wired
  and honest, not that its statistics are scientifically meaningful
  beyond what a sample mean/variance ever claims (per `model_state.py`'s
  own extensive "what this model is, and is not" documentation, already
  audited in Phase M and reconfirmed, not re-litigated, here).
- No new `InformationValueModel` implementation was written or
  motivated — `ModelStateInformationValueModel` already existed and
  already sufficed for everything this phase needed to prove.
