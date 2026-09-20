from __future__ import annotations

import pytest

from bridge.instrumentation import observation_batch_v1


def build(**overrides):
    arguments = {
        "batch_id": "observation-batch:gnss-1",
        "observed_at": "2026-09-20T12:00:00Z",
        "received_at": "2026-09-20T12:00:01Z",
        "clock_basis": "sensor:gps-disciplined",
        "components": [
            {"name": "east", "value": 1.25, "unit": "m"},
            {"name": "north", "value": -0.5, "unit": "m"},
        ],
        "covariance_status": "reported",
        "covariance": [[0.04, 0.01], [0.01, 0.09]],
        "frame": {
            "id": "frame:enu:station-a",
            "semantics": "tangent",
            "basis": ["east", "north"],
            "evaluation_point": [-79.5, 43.7, 100.0],
        },
        "covariance_method": "receiver-reported position covariance",
        "covariance_source_refs": ["record:receiver-epoch-1"],
        "source_artifact_refs": ["artifact:raw-ubx-1"],
        "admission_ref": "admission:structured-uncertainty:1",
        "calibration_refs": ["calibration:antenna-1"],
    }
    arguments.update(overrides)
    return observation_batch_v1(**arguments)


def test_exchange_preserves_order_units_frame_time_and_references():
    artifact = build()
    assert artifact["schema"] == "notation.instrument.observation-batch.v1"
    assert artifact["observed_at"] != artifact["received_at"]
    assert artifact["covariance"] == {
        "status": "reported",
        "variables": ["east", "north"],
        "units": ["m", "m"],
        "matrix": [[0.04, 0.01], [0.01, 0.09]],
        "frame": {
            "id": "frame:enu:station-a",
            "semantics": "tangent",
            "basis": ["east", "north"],
            "evaluation_point": [-79.5, 43.7, 100.0],
        },
        "method": "receiver-reported position covariance",
        "source_refs": ["record:receiver-epoch-1"],
        "calibration_refs": ["calibration:antenna-1"],
        "numerical_status": "unchecked",
    }
    assert artifact["source_artifact_refs"] == ["artifact:raw-ubx-1"]


def test_daf_does_not_silently_take_ownership_of_psd_validation():
    artifact = build(covariance=[[1.0, 2.0], [2.0, 1.0]])
    assert artifact["covariance"]["matrix"] == [[1.0, 2.0], [2.0, 1.0]]
    assert artifact["covariance"]["numerical_status"] == "unchecked"


def test_projection_carries_admission_without_reimplementing_the_gate():
    artifact = build(covariance=[[1.0]])
    assert artifact["admission_ref"] == "admission:structured-uncertainty:1"
    assert artifact["admission_status"] == "reference_only"
    assert artifact["covariance"]["numerical_status"] == "unchecked"


def test_unknown_covariance_is_absent_not_a_zero_matrix():
    artifact = build(
        covariance_status="unknown",
        covariance=None,
        covariance_method="not established",
        covariance_source_refs=[],
    )
    assert artifact["covariance"]["matrix"] is None
    assert artifact["covariance"]["status"] == "unknown"

    with pytest.raises(ValueError, match="must be absent"):
        build(covariance_status="unknown", covariance=[[0.0, 0.0], [0.0, 0.0]])


def test_calibration_references_are_explicit_even_when_none_exist():
    artifact = build(calibration_refs=[])
    assert artifact["calibration_refs"] == []
    assert artifact["covariance"]["calibration_refs"] == []


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True, "1", None, {"x": 1}])
def test_components_are_finite_numeric_scalars(value):
    with pytest.raises(ValueError, match="numeric|finite"):
        build(components=[{"name": "x", "unit": "m", "value": value}])


@pytest.mark.parametrize("field", ["source_artifact_refs", "calibration_refs", "covariance_source_refs"])
def test_string_references_are_not_split_into_characters(field):
    with pytest.raises(ValueError, match="sequence"):
        build(**{field: "ref:a"})


def test_projection_snapshots_nested_frame_and_matrix():
    frame = {"id": "frame:local", "semantics": "tangent", "basis": ["east", "north"],
             "evaluation_point": [1.0, 2.0]}
    covariance = [[1.0, 0.0], [0.0, 2.0]]
    artifact = build(frame=frame, covariance=covariance)
    frame["basis"][0] = "changed"
    frame["evaluation_point"][0] = 999.0
    covariance[0][0] = 999.0
    assert artifact["covariance"]["frame"]["basis"] == ["east", "north"]
    assert artifact["covariance"]["frame"]["evaluation_point"] == [1.0, 2.0]
    assert artifact["covariance"]["matrix"][0][0] == 1.0


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True, "1"])
def test_covariance_wire_encoding_is_finite_numeric(value):
    with pytest.raises(ValueError, match="numeric|finite"):
        build(covariance=[[value]])


def test_scalar_dimensionless_observation_does_not_require_spatial_frame():
    artifact = build(components=[{"name": "gain", "value": 1, "unit": "1"}],
                     covariance=[[0.1]], frame={"id": "frame:gain", "semantics": "feature"})
    assert artifact["covariance"]["variables"] == ["gain"]


def test_unknown_admission_reference_cannot_establish_admission():
    artifact = build(admission_ref="admission:does-not-exist")
    assert artifact["admission_status"] == "reference_only"


def test_nonfinite_nested_frame_is_not_a_valid_wire_artifact():
    with pytest.raises(ValueError, match="finite JSON"):
        build(frame={"id": "frame:bad", "semantics": "feature", "metadata": {"x": float("nan")}})


def telemetry(**overrides):
    declaration = {
        "channel_id": "channel:level",
        "sample_times": [0.0, 1.0],
        "received_times": [0.25, 1.25],
        "clock_mapping_ref": "clock-map:local-to-utc:1",
        "frame_mapping_ref": "frame-map:identity:1",
        "crosscov_policy": "declared",
        "epoch": "2026-09-20T12:00:00Z",
    }
    declaration.update(overrides)
    return declaration


def test_temporal_axis_is_additive_and_snapshotted_without_interpretation():
    declaration = telemetry(sample_times=[1.0, 0.0])
    artifact = build(telemetry=declaration)
    assert artifact["telemetry"] == declaration
    assert artifact["covariance"]["numerical_status"] == "unchecked"
    declaration["sample_times"][0] = 99.0
    assert artifact["telemetry"]["sample_times"] == [1.0, 0.0]
    assert "telemetry" not in build()


@pytest.mark.parametrize("field,value", [
    ("sample_times", [0.0]),
    ("received_times", "01"),
    ("sample_times", [True, 1.0]),
    ("sample_times", ["0", 1.0]),
    ("received_times", [0.0, float("nan")]),
    ("clock_mapping_ref", ""),
    ("frame_mapping_ref", None),
    ("epoch", "2026-09-20"),
    ("epoch", "2026-02-30T00:00:00Z"),
    ("crosscov_policy", "independent_by_default"),
])
def test_temporal_axis_refuses_ambiguous_or_coercive_metadata(field, value):
    with pytest.raises(ValueError):
        build(telemetry=telemetry(**{field: value}))


def test_temporal_axis_cannot_omit_mapping_or_hide_extra_policy():
    missing = telemetry()
    del missing["clock_mapping_ref"]
    with pytest.raises(ValueError, match="exactly"):
        build(telemetry=missing)
    with pytest.raises(ValueError, match="exactly"):
        build(telemetry=telemetry(impute="zero"))


def test_unknown_crosscovariance_is_preserved_for_downstream_refusal():
    artifact = build(telemetry=telemetry(crosscov_policy="unknown"))
    assert artifact["telemetry"]["crosscov_policy"] == "unknown"
    # Transport does not manufacture a block diagonal or check numerical law.
    assert artifact["covariance"]["matrix"] == [[0.04, 0.01], [0.01, 0.09]]
