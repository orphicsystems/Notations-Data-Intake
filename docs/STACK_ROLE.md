# Provenance Preserving Data Acquisition in the instrumentation stack

Notation Systems Inc. is a scientific computing and systems engineering company developing computational instruments, software and interactive environments for understanding and building physical and virtual systems.
The shared development direction connects measurement, state estimation and sensor fusion, scientific modelling, simulation and execution. This component contributes through the current boundary below; the expanded company scope does not imply new implemented capabilities.
This component owns **source acquisition and observation lineage**. The [stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md) locates all public components and distinguishes implemented paths from specifications and scaffolds.

## Current boundary

| Property | Scope |
| --- | --- |
| Implementation | Executable acquisition, storage and source adapters |
| Workbench connection | Read-only exchange inspection; no native measurement adapter |
| Inputs | Explicit source requests, supplied or acquired source bytes and extraction declarations. |
| Outputs | Artifacts, observations, lineage, missingness and acquisition/checkpoint records. |

Acquisition does not establish source truth, physical validity or admission into a downstream canonical state.

## Retention and exchange diagrams

The first diagram follows `AcquisitionOrchestrator.run`: artifact identity
names a source/locator, document identity names its retained version, and
`is_new` compares that version against the pool before acquisition. Solid
arrows are implemented computations and data dependencies. A process reopening
durable storage must restore the pool before relying on duplicate detection.

```mermaid
flowchart TD
    raw["Raw document"] --> source["Source identity"]
    source --> document["Document version identity"]
    raw --> document
    source --> artifact["Artifact identity"]
    locator["Record locator"] --> artifact
    document --> seen{"Version already in restored pool?"}
    seen -->|Yes| reused["is_new = false"]
    seen -->|No| fresh["is_new = true"]
    artifact --> item["AcquiredArtifact"]
    document --> item
    reused --> item
    fresh --> item
    item --> outcome["AcquisitionResult"]
```

The exchange builder is a separate projection over caller-supplied admitted
components. Its solid arrows show local construction; the dotted edge names a
read-only inspection relationship, not a native CIW measurement adapter.

```mermaid
flowchart TD
    values["Ordered values, units and frame"] --> project["observation_batch_v1"]
    lineage["Source and observation references"] --> project
    admission["Admission reference"] --> project
    uncertainty{"Covariance declaration"} -->|Matrix status| matrix["Finite supplied matrix"]
    uncertainty -->|Unknown or not applicable| absent["No matrix"]
    matrix --> project
    absent --> project
    project --> batch["Observation batch artifact"]
    batch --> limits["Admission reference-only; numerics unchecked"]
    batch -.->|Inspection relationship only| ciw["CIW exchange inspector"]
```

The builder does not resolve the admission reference, validate covariance PSD,
authenticate source bytes, or mint an execution or verification record.
Sources: [`orchestrator.py`](../daf/orchestration/orchestrator.py) and
[`bridge/instrumentation.py`](../bridge/instrumentation.py). [Diagram atlas](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/DIAGRAMS.md).

## Interoperability

Integrations use the component's documented contract and an explicit adapter. They preserve source observations, ordered quantities, units, coordinate/frame meaning, time semantics, missingness and declared uncertainty where applicable. An unimplemented field or conversion must be reported as unsupported rather than silently inferred.

Evidence identity names the source record; operation identity names the versioned computation; execution identity names an invocation; result identity names its output; verification identity names a scoped check. These are integration requirements, not a claim that every standalone repository already implements all five record types.

Display names and repository locations do not rename packages, schemas, operation IDs, retained corpus keys or historical runtime pins. CIW integrations use the exact source revisions named in its runtime manifests and operating guides; a provider's current default branch is not a substitute for that binding. Published numerical records retain their original run scope.

## Technical references

- [Overview and runnable instructions](../README.md)
- [docs/README.md](README.md)
- [docs/ARCHITECTURE_RECONNAISSANCE.md](ARCHITECTURE_RECONNAISSANCE.md)

Private customer state, deployment configuration and calibration knowledge are outside this public component description. Applicable repository licenses and source-data rights remain controlling; a shared stack identity is not a license grant or a change of repository visibility.

## Read-only exchange path

CIW's [instrument-exchange inspector](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/EXCHANGE.md)
checks supported `notation.instrument.*.v1` acquisition/runtime artifacts with
an explicitly pinned State Estimation Evaluation Testbed validator. It retains
full or explicitly unknown covariance and reports content/reference checks.
This is read-only conformance inspection: it does not import a native workspace,
run a scientific provider, admit source evidence or authenticate verification.
The operating guide records the producer/checker revisions and exact limits.
