# Data Intake

**Acquire source material while retaining provenance, extraction lineage and explicit missingness.**

## Organization

**Notation Systems Inc.** is the parent organization in the owner-declared
parent/child company hierarchy. It is a scientific computing and systems
engineering company developing computational instruments, software and
interactive environments for understanding and building physical and virtual
systems.

Its development direction connects measurement, state estimation and sensor
fusion, scientific modelling, simulation and execution, from materials and
machines to interactive worlds. Each repository's implemented capabilities and
qualification limits remain those documented for that component.

| Activity area | Focus |
| --- | --- |
| **Notations Gaming** | Games, graphics, world building, interactive environments and gameplay simulation. |
| **Notations Manufacturing** | Design, machinery integration, process development, fabrication and production systems. |
| **Notations Laboratories** | Research and experimental validation in scientific computing, measurement, physics and chemistry modelling, materials and simulation. |

Data Intake is shared acquisition infrastructure across these companies.
It retains source artifacts and extraction lineage through the existing
source-specific interfaces and admission contracts.

Evidence, operation, execution and verification identities remain separate.
Game and simulation state do not acquire industrial evidence or canonical-state
authority through shared tooling. Cross-company handoffs use explicit contracts
and the existing admission, execution and release boundaries.

Scientific and industrial applications require calibration, uncertainty,
repeatability, validation and documented operating envelopes appropriate to the
application. Simulation alone does not validate a physical model or authorize
machinery control. Gaming prioritizes interaction, visual quality and play;
reusable simulations do not make gameplay state scientific evidence.

## Instrument role

**Notation Systems develops evidence-backed industrial intelligence and computational instrumentation, connecting domain expertise, observations and declared models to bounded, inspectable work.** Its industrial domains remain **PAYLOAD** (organizations, facilities, materials, shipments and networks, including Caravan), **LANDSHARK** (land/site, ownership/use and spatial constraints), and **TRADEWIND** (contracts, prices and exposure). PayloadOS/ESM retain governed industrial evidence/state responsibilities; Dossier Services packages scoped service outputs.

PPDA owns source acquisition and extraction lineage. [Notations Systems Terminal (NET)](https://github.com/atomtrapping/Notations-Systems-Terminal) coordinates investigations and typed operations without absorbing this implementation. Existing NET / `net` / `ciw`, `daf`, source policies and recorded pins remain intact. Notations Gaming is the firm's games, graphics, physics and simulation label; 1792 is the initial game-production reference workload. Manufacturing, robotics, materials/chemistry, GIS/remote sensing, DSP and analytics are engineering workload families, not completed-adapter claims or additional public product rooms.

The intended expertise-amplification path is **expert input → retained capture → reviewed specification → typed work → observed execution → verification → authorized integration/release**. Keep observations, attributed claims, oral accounts, heuristics, interpretations and uncertainty distinct. Acquisition and extraction do not authenticate every claim or promote industrial canonical state. A game interpretation retains game-owned authority. General free-form capture, dependency-aware rebuilds and secured agent workers remain development targets; logical containers and MCP interfaces are not OS isolation. Specialist contracts, licences and the implementation limits below remain unchanged. Evaluate accepted useful work against human effort, cost, rework and domain-specific validation.

| NET micro-tool | Identity and scope |
| --- | --- |
| User-facing name | **Data Intake** |
| Proposed NET operation | `data.acquire` |
| Implementation repository | `Provenance-Preserving-Data-Acquisition` |
| Existing provider | Provenance-Preserving Data Acquisition / PPDA |
| Existing distribution and import | `data-acquisition-fabric`; `daf` |
| Current boundary | Registered source adapters, artifact retention, extraction and declared observation-admission interfaces |

`data.acquire` is the agreed NET-facing operation target, **not a newly installed
command or permission to collect from arbitrary sources**. Existing operator
interfaces and source-specific constraints below remain authoritative. Acquisition
and extraction do not promote downstream canonical state or grant release rights.

NET owns session composition and dispatch; this provider owns source acquisition.
**Sensor Adapter** handles declared measurement-chain records and **State Ledger**
handles governed retention, state and releases. Evidence, operation specifications,
execution attempts and verification records remain distinct. Repository URLs,
package imports, source pins, contracts and licensing terms are unchanged.

Part of **Notation Systems' computational instrumentation and evidence infrastructure** for industrial and cyber-physical systems.

[Stack map](https://github.com/atomtrapping/Notations-Systems-Terminal/blob/main/docs/STACK.md) · [Component role and interfaces](docs/STACK_ROLE.md)

**Acquire source material and produce observations while preserving source identity, extraction lineage, and explicit missingness.**

Provenance-Preserving Data Acquisition is the source acquisition component in
Notation Systems' computational instrumentation stack. It retains external
artifacts, records their acquisition and extraction, and supplies observations
through explicit evidence-admission contracts. Its implemented sources include
scientific measurements and public records; the role is not limited to one
scientific domain.

The Python package remains `data-acquisition-fabric`, with imports under `daf`.
The repository was previously named `Data-Acquisition-Channel`; older reports
also use Data Acquisition Fabric, DAF, or DAQ. These retained names identify
existing packages, contracts, and historical work, not additional components.

## Acquisition at a glance

Solid arrows show the implemented local orchestration path. The SCOUT call is
the existing extraction/admission write boundary; the orchestrator does not
write observations directly.

```mermaid
flowchart TD
    request["AcquisitionRequest"] --> registry{"Source and adapter available?"}
    registry -->|Yes| fetch["Fetch source documents"]
    registry -->|No| failure["Classified failure result"]
    fetch -->|Documents| scout["SCOUT extraction and admission"]
    fetch -->|Fetch failure| failure
    scout -->|Persisted items| retained["Artifacts and observations"]
    scout -->|Completed| result["AcquisitionResult"]
    scout -->|Extraction or storage failure| failure
    result --> acquired["ACQUIRED or DUPLICATE"]
    result --> rejected["Named admission failures"]
```

A failure can leave earlier items retained: this path does not promise a
cross-object rollback. Source evidence, extraction products and the acquisition
outcome remain distinct; none is a downstream canonical-state promotion.
See [the component diagrams](docs/STACK_ROLE.md#retention-and-exchange-diagrams)
and [Diagram atlas](https://github.com/atomtrapping/Notations-Systems-Terminal/blob/main/docs/DIAGRAMS.md).

## Implemented capabilities

- **Source acquisition:** adapter bindings, a source registry, persisted source
  and plan catalogs, acquisition orchestration, and an operator CLI. Included
  adapters cover SEC EDGAR daily indexes, USGS earthquakes, and NOAA CO-OPS water
  levels.
- **Retention and retrieval:** content-addressed artifact bytes, durable
  evidence storage, a local SQLite metadata index, and query interfaces.
- **Repeatable acquisition:** snapshot and incremental plans, source-specific
  opaque checkpoints, and deterministic due-plan scheduling.
- **Scientific observation boundaries:** source vocabulary translation,
  uncertainty and method provenance, structural absence, replicate pairing,
  and aligned observation tables. Acquisition checks required presence;
  scientific gates decide admissibility against their declared vocabularies.
- **Evidence identity:** observations name their source records and extraction
  method. Provenance contributes to content identity, so a fixture and an
  instrument observation carrying the same number remain distinct objects.
- **Instrument exchange:** `bridge.instrumentation.observation_batch_v1`
  projects admitted components into `notation.instrument.observation-batch.v1`,
  carrying ordered values, units, frame, observation and receipt times,
  source-artifact references, admission reference, and calibration references.
  Covariance numerics remain explicitly `unchecked` for the consuming
  instrument to validate.

Adapters define acquisition granularity. Extractors translate source content;
they do not fill missing scientific facts. Missing cells carry explicit absence
reasons rather than numerical sentinels. Source artifacts, extraction products,
admission outcomes, and downstream state retain separate identities.

## Responsibility in the instrumentation stack

The table describes component responsibilities. It does not imply a deployed
connection to every repository; implemented acquisition interfaces and limits
are described in the [architecture reference](docs/ARCHITECTURE_RECONNAISSANCE.md).

| Component | Responsibility |
| --- | --- |
| **Data Intake / Provenance-Preserving Data Acquisition** | Acquire and retain source material; produce provenance-bearing observations. |
| [State Ledger / Evidence and State Management](https://github.com/atomtrapping/Notations-State-Ledger) | Retain and govern evidence, versioned state, admission, review, and release. |
| [Scientific Computation Runtime](https://github.com/atomtrapping/Notations-Compute-Runtime) | Specify, dispatch, and record declared scientific computations. |
| [Notations Engineering Terminal (CIW)](https://github.com/atomtrapping/Notations-Systems-Terminal) | Operate and inspect instruments through the existing sessions, adapters, and replay. |
| [Frame Mapper / Geospatial Systems Compiler (GSC)](https://github.com/atomtrapping/Notations-FrameMapper-RunTime) | Separately maintained browser presentation and visualization project, formerly Payload Terminal V0; inspection does not confer acquisition, admission, or execution authority. |
| [Geospatial State Visualization](https://github.com/atomtrapping/Notations-Real-Time-Globe) | Present geographic entities, routes, flows, and temporal states. |
| [Estimator Bench / State Estimation Evaluation Testbed](https://github.com/atomtrapping/Notations-Estimator-Bench) | Evaluate state reconstruction under declared observation degradation. |
| [Constraint-Based State Reconciliation](https://github.com/atomtrapping/Constraint-Based-State-Reconciliation) | Reconcile estimates against declared constraints; specific methods and maturity belong to that repository. |

This acquisition repository does not confer execution or state-promotion
authority on an observation. Consumers must use explicit contracts to select,
interpret, compute from, or admit retained evidence. The workbench is now
Notations Systems Terminal; `ciw` remains its runtime and contract namespace,
not a newly created component. Older navigation titles above retain historical context.

## Existing dependencies and enforced boundaries

The repository vendors
[scout-retrieval-agent](https://github.com/notationsystems/scout-retrieval-agent)
read-only at `vendor/scout-retrieval-agent`. The git submodule pin is the
referent of the retained architecture records; the repository rename does not
change it. Existing exchange artifacts with
[Scientific Compute Layer](https://github.com/notationsystems/scientific-compute-layer-scl-)
have their own integrity and coordinated-reissue checks. The numerical compute
layer and Scientific Computation Runtime have distinct responsibilities.

Import-boundary tests enforce the separation between `daf`, `science`,
`boundary`, `bridge`, `epistemics`, `assertion`, and the independent `instrument`
checks. Acquisition does not reach into scientific vocabulary membership
validation or mutate canonical scientific state directly.

## Run and inspect

Use Python 3.10 or newer. The vendored dependency is required for the tests and
runtime imports:

```bash
git clone --recurse-submodules https://github.com/atomtrapping/Notations-Data-Intake.git
cd Notations-Data-Intake
python3 -m pip install pytest mypy ruff pyyaml
python3 -m pytest tests/ -q
python3 -m mypy daf/ science/ boundary/ bridge/ epistemics/ session/ commerce/ tools/
python3 architecture/exchange/build_invariant_register.py
```

Read command exit codes directly. Network-marked tests exercise external
services and may skip when those services are unreachable. CI retains full git
history because chronology checks verify that preregistrations precede the
runs they judge.

See the [documentation index](docs/README.md) for interface references and
historical phase reports. Generated documents, shared exchange files, evidence
fixtures, operation and schema identifiers, and recorded runtime pins retain
their original identities. A repository rename does not reissue evidence or
make a historical validation result a new test run.

## License

Copyright 2026 Bespoke Polymer Inc. Licensed under the [Apache License, Version 2.0](LICENSE).
