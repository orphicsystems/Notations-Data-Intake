"""Instrument-exchange projection carrying upstream admission references.

This module is in ``bridge`` because DAF must remain usable with no
scientific layer installed.  The adapter does not rerun a scientific gate;
it carries the supplied admission/correspondence reference, without resolving
or authenticating that reference. Presence of a string is not an admission.
SET (or another numerical consumer) independently validates matrix shape,
symmetry, and positive-semidefiniteness.
"""

from __future__ import annotations

import json
import math
import re
from datetime import datetime
from typing import Mapping, Sequence


OBSERVATION_SCHEMA = "notation.instrument.observation-batch.v1"
MATRIX_STATUSES = frozenset({"reported", "estimated", "propagated"})
EMPTY_STATUSES = frozenset({"unknown", "not_applicable"})


def _text(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _refs(values: Sequence[str], name: str, *, allow_empty: bool = False) -> list[str]:
    _sequence(values, name)
    result = [_text(value, f"{name}[]") for value in values]
    if not allow_empty and not result:
        raise ValueError(f"{name} must not be empty")
    if len(set(result)) != len(result):
        raise ValueError(f"{name} must not contain duplicates")
    return result


def _sequence(value: object, name: str) -> None:
    if isinstance(value, (str, bytes, bytearray)) or not isinstance(value, Sequence):
        raise ValueError(f"{name} must be a sequence, not a string or mapping")


def _finite(value: object, name: str) -> float | int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    try:
        finite = math.isfinite(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be finite") from error
    if not finite:
        raise ValueError(f"{name} must be finite")
    return value


def _frame_snapshot(frame: Mapping[str, object]) -> dict[str, object]:
    if not isinstance(frame, Mapping):
        raise ValueError("frame must be a mapping")
    wire_frame = dict(frame)
    wire_frame["id"] = _text(frame.get("id"), "frame.id")
    wire_frame["semantics"] = _text(frame.get("semantics"), "frame.semantics")
    try:
        return json.loads(json.dumps(wire_frame, allow_nan=False, sort_keys=True))
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("frame must contain finite JSON data") from error


def _telemetry_snapshot(value: Mapping[str, object], count: int) -> dict[str, object]:
    """Retain a declared single-channel temporal axis, without interpreting it.

    The consumer resolves the clock/frame mappings, orders or refuses samples,
    and checks covariance numerics. This transport never repairs those values.
    """
    if not isinstance(value, Mapping):
        raise ValueError("telemetry must be a mapping")
    fields = {
        "channel_id", "sample_times", "received_times", "clock_mapping_ref",
        "frame_mapping_ref", "crosscov_policy", "epoch",
    }
    if set(value) != fields:
        raise ValueError("telemetry must carry exactly the declared temporal-axis fields")
    output: dict[str, object] = {
        name: _text(value.get(name), f"telemetry.{name}")
        for name in ("channel_id", "clock_mapping_ref", "frame_mapping_ref", "epoch")
    }
    epoch = str(output["epoch"])
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z", epoch):
        raise ValueError("telemetry.epoch must be an explicit UTC instant")
    try:
        datetime.fromisoformat(epoch[:-1] + "+00:00")
    except ValueError as error:
        raise ValueError("telemetry.epoch must be a valid UTC instant") from error
    for name in ("sample_times", "received_times"):
        times = value.get(name)
        if not isinstance(times, (list, tuple)) or len(times) != count:
            raise ValueError(f"telemetry.{name} must follow component order and length")
        output[name] = [_finite(item, f"telemetry.{name}[]") for item in times]
    policy = _text(value.get("crosscov_policy"), "telemetry.crosscov_policy")
    if policy not in {"declared", "declared_zero", "unknown"}:
        raise ValueError("unsupported telemetry.crosscov_policy")
    output["crosscov_policy"] = policy
    return output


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
    telemetry: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Project declared numeric components into a v1 observation batch.

    ``admission_ref`` names the upstream decision that established local
    observation correspondence.  This projection deliberately does not
    duplicate that gate, marks admission ``reference_only``, and marks
    covariance numerics ``unchecked``. Finite JSON encoding is not PSD or
    scientific validation. Missing values require an explicit upstream
    missingness representation, not NaN masquerading as a scalar sample.
    """
    _sequence(components, "components")
    if not components:
        raise ValueError("components must not be empty")

    names: list[str] = []
    units: list[str] = []
    wire_components: list[dict[str, object]] = []
    for index, component in enumerate(components):
        if not isinstance(component, Mapping):
            raise ValueError(f"components[{index}] must be a mapping")
        name = _text(component.get("name"), f"components[{index}].name")
        unit = _text(component.get("unit"), f"components[{index}].unit")
        if "value" not in component:
            raise ValueError(f"components[{index}].value is required")
        names.append(name)
        units.append(unit)
        wire_components.append({
            "name": name,
            "value": _finite(component["value"], f"components[{index}].value"),
            "unit": unit,
        })
    if len(set(names)) != len(names):
        raise ValueError("component names must be unique and ordered")

    matrix: list[list[float | int]] | None
    if covariance_status in MATRIX_STATUSES:
        if covariance is None:
            raise ValueError(f"covariance is required when status is {covariance_status}")
        _sequence(covariance, "covariance")
        matrix_rows: list[list[float | int]] = []
        for row in covariance:
            _sequence(row, "covariance row")
            matrix_rows.append([_finite(value, "covariance value") for value in row])
        matrix = matrix_rows
    elif covariance_status in EMPTY_STATUSES:
        if covariance is not None:
            raise ValueError(f"covariance must be absent when status is {covariance_status}")
        matrix = None
    else:
        raise ValueError("unsupported covariance_status")

    wire_frame = _frame_snapshot(frame)
    calibration = _refs(calibration_refs, "calibration_refs", allow_empty=True)
    output: dict[str, object] = {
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
        "admission_status": "reference_only",
        "calibration_refs": calibration,
    }
    if telemetry is not None:
        output["telemetry"] = _telemetry_snapshot(telemetry, len(wire_components))
    return output
