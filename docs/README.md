# Provenance-Preserving Data Acquisition documentation

For the current public component inventory and integration boundaries, see the
[Notation Systems stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md) and [this component's role](STACK_ROLE.md).

This repository acquires source material and produces observations with source
identity, extraction lineage, and explicit missingness. It is the acquisition
component of Notation Systems' computational instrumentation stack.

## Current references

| Reference | Scope |
| --- | --- |
| [Component overview](../README.md) | Current name, implemented capabilities, stack responsibilities, and setup. |
| [Acquisition architecture](ARCHITECTURE_RECONNAISSANCE.md) | Acquisition, evidence, scientific interpretation, and downstream authority boundaries. |
| [Acquisition semantics](DAF_DOMAIN_RECONNAISSANCE.md) | Granularity, checkpoint movement, revisions, and corrections. |
| [Storage architecture](DAF_STORAGE_ARCHITECTURE.md) | Content-addressed bytes and the local metadata index. |

## Interface documentation and phase history

The following reports document the development and validation of the named
interfaces. Their phase status, test counts, inspections, upstream names, and
run results describe the work recorded at that phase. They are not a claim
that the same validation was repeated during this repository rename. Later
reports and the current implementation may refine an earlier interface.

| Interface | Report |
| --- | --- |
| Initial admission contract | [SCOUT vertical slice](SCOUT_VERTICAL_SLICE.md) |
| Durable persistence | [Durable artifact substrate](DAF_DURABLE_STORAGE.md) |
| Source registry and orchestration | [Acquisition orchestration](DAF_ORCHESTRATION.md) |
| Catalog and operator plans | [Catalog and repeatable plans](DAF_CATALOG_AND_PLANS.md) |
| Checkpoints and scheduling | [Incremental acquisition](DAF_INCREMENTAL_ACQUISITION.md) |
| SEC EDGAR | [Daily-index adapter](DAF_EDGAR_ADAPTER.md) |
| USGS earthquakes | [Earthquake adapter](DAF_USGS_EARTHQUAKE_ADAPTER.md) |
| NOAA water levels | [Water-level adapter](DAF_NOAA_WATER_LEVEL_ADAPTER.md) and [artifact identity correction](PHASE_18_NOAA_ARTIFACT_IDENTITY.md) |
| Indexed storage | [Blob storage and SQLite metadata](DAF_INDEXED_STORAGE.md) |
| Scientific-state boundary | [Boundary reconnaissance](DAF_STATE_SPACE_BOUNDARY.md) |

`PHASE_*.md` continues the phase history in numerical order. The corresponding
`architecture/` records, digests, fixtures, and enforcing tests retain their
recorded meanings. Documents under `generated/` are projections of named
sources and must be regenerated through their stated generators when those
sources change.

## Naming and identity

Use **Provenance-Preserving Data Acquisition** for the component's current
display name and `Provenance-Preserving-Data-Acquisition` for its repository.
`Data-Acquisition-Channel` is the former repository name. Data Acquisition
Fabric, DAF, and DAQ remain in historical reports and compatibility names;
the distribution name `data-acquisition-fabric`, Python import `daf`, existing
document paths, and contract identifiers remain valid.

Repository locations and display names are distinct from artifact, observation,
operation, execution, verification, and runtime-binding identities. Renaming
this repository does not change source observations, hashes, schemas, evidence
records, shared exchange artifacts, or historical dependency pins.
