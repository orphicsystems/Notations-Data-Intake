"""Instrument-exchange projection over already-admitted observations.

This module is in ``bridge`` because DAF must remain usable with no
scientific layer installed.  The adapter does not rerun a scientific gate;
it carries the exact admission/correspondence reference produced upstream.
SET (or another numerical consumer) independently validates matrix shape,
symmetry, and positive-semidefiniteness.
"""

from __future__ import annotations

from typing import Mapping, Sequence


OBSERVATION_SCHEMA = "notation.instrument.observation-batch.v1"
MATRIX_STATUSES = frozenset({"reported", "estimated", "propagated"})
EMPTY_STATUSES = frozenset({"unknown", "not_applicable"})


def _text(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _refs(values: Sequence[str], name: str, *, allow_empty: bool = False) -> list[str]:
    result = [_text(value, f"{name}[]") for value in values]
    if not allow_empty and not result:
        raise ValueError(f"{name} must not be empty")
    if len(set(result)) != len(result):
        raise ValueError(f"{name} must not contain duplicates")
    return result


def observation_batch_v1(
    *,
    batch_id: str,
    observed_at: str,
    received_at: str,
    clock_basis: str,
    components: Sequence[Mapping[str, object]],
    covariance_status: str,
    covariance: Sequence[Sequence[float]] | None,
    frame: Mapping[str, object],
    covariance_method: str,
    covariance_source_refs: Sequence[str],
    source_artifact_refs: Sequence[str],
    admission_ref: str,
    calibration_refs: Sequence[str] = (),
) -> dict[str, object]:
    """Project admitted component values into a v1 observation batch.

    ``admission_ref`` names the upstream decision that established local
    observation correspondence.  This projection deliberately does not
    duplicate that gate and marks covariance numerics ``unchecked``.
    """
    if not components:
        raise ValueError("components must not be empty")

    names: list[str] = []
    units: list[str] = []
    wire_components: list[dict[str, object]] = []
    for index, component in enumerate(components):
        name = _text(component.get("name"), f"components[{index}].name")
        unit = _text(component.get("unit"), f"components[{index}].unit")
        if "value" not in component:
            raise ValueError(f"components[{index}].value is required")
        names.append(name)
        units.append(unit)
        wire_components.append({"name": name, "value": component["value"], "unit": unit})
    if len(set(names)) != len(names):
        raise ValueError("component names must be unique and ordered")

    if covariance_status in MATRIX_STATUSES:
        if covariance is None:
            raise ValueError(f"covariance is required when status is {covariance_status}")
        matrix: object = [list(row) for row in covariance]
    elif covariance_status in EMPTY_STATUSES:
        if covariance is not None:
            raise ValueError(f"covariance must be absent when status is {covariance_status}")
        matrix = None
    else:
        raise ValueError("unsupported covariance_status")

    wire_frame = dict(frame)
    wire_frame["id"] = _text(frame.get("id"), "frame.id")
    wire_frame["semantics"] = _text(frame.get("semantics"), "frame.semantics")
    calibration = _refs(calibration_refs, "calibration_refs", allow_empty=True)
    return {
        "schema": OBSERVATION_SCHEMA,
        "batch_id": _text(batch_id, "batch_id"),
        "observed_at": _text(observed_at, "observed_at"),
        "received_at": _text(received_at, "received_at"),
        "clock_basis": _text(clock_basis, "clock_basis"),
        "components": wire_components,
        "covariance": {
            "status": covariance_status,
            "variables": names,
            "units": units,
            "matrix": matrix,
            "frame": wire_frame,
            "method": _text(covariance_method, "covariance_method"),
            "source_refs": _refs(
                covariance_source_refs, "covariance_source_refs", allow_empty=True
            ),
            "calibration_refs": list(calibration),
            "numerical_status": "unchecked",
        },
        "source_artifact_refs": _refs(source_artifact_refs, "source_artifact_refs"),
        "admission_ref": _text(admission_ref, "admission_ref"),
        "calibration_refs": calibration,
    }

