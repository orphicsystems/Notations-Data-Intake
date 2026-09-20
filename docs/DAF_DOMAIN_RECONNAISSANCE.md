# Provenance-Preserving Data Acquisition: semantics reference

This reference describes the acquisition component of Notation Systems'
computational instrumentation stack. `daf` remains its implementation package;
see the [documentation index](README.md) for current naming and retained phase
history.

Source adapters and bindings define acquisition granularity, checkpoint movement and revision handling. The generic orchestrator preserves their artifacts and reports admission outcomes; it does not interpret a source's domain meaning.

## Snapshot and incremental acquisition

Snapshot plans acquire the explicitly requested source view. Incremental plans carry a source-specific checkpoint. `AcquisitionCheckpoint.position` is opaque to the generic scheduler; the binding computes its successor from the previous position and the acquired artifacts.

The implemented adapters exercise different units:

| Adapter | Acquisition unit |
| --- | --- |
| SEC EDGAR daily index | One index file |
| USGS earthquake catalog | One event record |
| NOAA CO-OPS water level | One bounded time window |

Each adapter's locator must distinguish scientifically different request dimensions. The logical artifact identity and a particular version's content identity are separate.

## Revision and correction

Changed bytes at the same logical locator create a distinct retained version. A source correction with its own locator is a distinct artifact. Acquisition preserves these objects; interpreting a correction, resolving competing claims or deciding which observation a scientific model should use belongs to a downstream contract.

## 11. Late data and overlapping windows

Source timestamps do not guarantee acquisition order. A binding can advance conservatively and reacquire a trailing interval instead of advancing to the largest timestamp or sequence it saw. Identical retained content is handled idempotently, while changed content remains distinguishable as a new version.

`tests/test_late_arrival_safety_window.py` exercises this mechanism. The NOAA binding uses `revision_lookback_days` to reacquire windows whose published content may have changed. This is a revision policy; it is not a guarantee that arbitrary late arrivals are covered. The selected window determines which earlier changes can be observed.

## Scope

Transport, extraction, evidence admission and scientific interpretation remain separate. Consult the [NOAA](DAF_NOAA_WATER_LEVEL_ADAPTER.md), [USGS](DAF_USGS_EARTHQUAKE_ADAPTER.md) and [EDGAR](DAF_EDGAR_ADAPTER.md) references for source-specific behavior and limits.
