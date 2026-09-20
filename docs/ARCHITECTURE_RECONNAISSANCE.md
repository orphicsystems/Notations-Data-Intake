# Acquisition architecture reference

DAF owns source acquisition, extraction, artifact persistence and acquisition orchestration. The vendored evidence layer supplies admission and content identity; source acquisition does not mutate canonical scientific state.

The implemented interfaces and limits are documented in:

- [Source adapters and orchestration](DAF_ORCHESTRATION.md)
- [Catalog and acquisition plans](DAF_CATALOG_AND_PLANS.md)
- [Incremental acquisition](DAF_INCREMENTAL_ACQUISITION.md)
- [Durable storage](DAF_DURABLE_STORAGE.md) and [indexed storage](DAF_INDEXED_STORAGE.md)
- [Scientific-state boundary](DAF_STATE_SPACE_BOUNDARY.md)

Adapters provide source observations, not inferred values. A value's provenance contributes to its identity. Source access, extraction, admission and scientific interpretation remain separate operations.
