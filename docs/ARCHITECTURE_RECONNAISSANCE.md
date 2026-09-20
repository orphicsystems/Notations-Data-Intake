# Provenance-Preserving Data Acquisition: architecture reference

Provenance-Preserving Data Acquisition owns source acquisition, extraction, artifact persistence and acquisition orchestration within Notation Systems' computational instrumentation stack. Its retained Python package is `daf`. The vendored evidence layer supplies admission and content identity; source acquisition does not mutate canonical scientific state.

The implemented interfaces and limits are documented in:

- [Source adapters and orchestration](DAF_ORCHESTRATION.md)
- [Catalog and acquisition plans](DAF_CATALOG_AND_PLANS.md)
- [Incremental acquisition](DAF_INCREMENTAL_ACQUISITION.md)
- [Durable storage](DAF_DURABLE_STORAGE.md) and [indexed storage](DAF_INDEXED_STORAGE.md)
- [Scientific-state boundary](DAF_STATE_SPACE_BOUNDARY.md)

Adapters provide source observations, not inferred values. A value's provenance contributes to its identity. Source access, extraction, admission and scientific interpretation remain separate operations.

Source identity, extraction lineage and explicit missingness travel with the
observation contract. The source artifact is not a computational execution, and
an acquisition or admission result does not authorize a downstream state
transition. Evidence retention, scientific computation, workbench operation,
visualization, estimator evaluation and constraint reconciliation have the
separate responsibilities listed in the [component overview](../README.md).

Those stack roles do not assert that each external component is already wired
to this repository. Existing integrations are grounded in the vendored
dependency, `boundary/` and `bridge/` interfaces, and shared exchange artifacts.

## Instrument observation exchange

`bridge.instrumentation.observation_batch_v1` projects component values supplied
under an upstream admission reference into
`notation.instrument.observation-batch.v1`. It carries ordered component names
and units, frame metadata, `observed_at`, `received_at`, `clock_basis`, source
artifact references, covariance provenance and calibration references. The
projection checks required fields and covariance-presence status; it does not
rerun the admission gate or verify the referenced upstream decision.

For `unknown` or `not_applicable` covariance, the matrix is absent rather than
replaced by zeros. For matrix-bearing statuses, the adapter sets
`numerical_status` to `unchecked`: the numerical consumer must validate matrix
shape, symmetry and positive semidefiniteness. This preserves the distinction
between source acquisition, admission evidence and numerical verification.

The optional `telemetry` extension retains one channel's ordered temporal axis:
`channel_id`, `sample_times`, `received_times`, `clock_mapping_ref`,
`frame_mapping_ref`, `crosscov_policy`, and an explicit UTC `epoch`. Time arrays
have one finite real value per component, expressed in seconds in the declared
mapped timebase relative to the epoch. Mapping references identify retained
declarations; this bridge does not resolve or authenticate them. The extension
does not reorder samples, infer receipt order, resample, impute missing values,
or validate PSD. Cross-covariance policy is explicitly `declared`,
`declared_zero`, or `unknown`; none is inferred from the matrix. Downstream
windowing and estimation must resolve mapping artifacts and verify consistency
between this policy and the full covariance. Omission preserves legacy v1
output and does not claim eligibility for temporal feature extraction.

This is an acquisition-side projection boundary. Its presence and local tests
do not establish a registered Computational Instrumentation Workbench adapter
or an end-to-end workbench session integration.

The [documentation index](README.md) separates current references from retained
phase reports and generated records.
