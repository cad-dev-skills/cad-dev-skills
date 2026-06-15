from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from brep_validate import validate_brep_topology  # noqa: E402
from fixtures.brep import (  # noqa: E402
    box_solid,
    geometry_gap_box,
    micro_edge_box,
    nonmanifold_box_duplicate_face,
    open_box_missing_face,
)


def test_box_solid_fixture_passes_topology_contract():
    result = validate_brep_topology(box_solid(size_mm=10.0))

    assert result.verdict == "pass"
    assert result.measured_value["boundary_edges"] == 0
    assert result.measured_value["nonmanifold_edges"] == 0
    assert result.geometry_metadata["units"] == "mm"


def test_open_box_fixture_reports_boundary_edges():
    result = validate_brep_topology(open_box_missing_face(size_mm=10.0))

    assert result.verdict == "fail"
    assert result.measured_value["boundary_edges"] > 0
    assert "open_shell" in _issue_codes(result)


def test_duplicate_face_fixture_reports_nonmanifold_edges():
    result = validate_brep_topology(nonmanifold_box_duplicate_face(size_mm=10.0))

    assert result.verdict == "fail"
    assert result.measured_value["nonmanifold_edges"] > 0
    assert "nonmanifold_edges" in _issue_codes(result)


def test_micro_edge_fixture_reports_kernel_tolerance_defect():
    result = validate_brep_topology(micro_edge_box(size_mm=10.0, kernel_tolerance_mm=0.001))

    assert result.verdict == "fail"
    assert result.measured_value["micro_edges"] == 1
    assert result.measured_value["unused_edges"] == 1
    assert {"micro_edges", "unused_edges"}.issubset(_issue_codes(result))


def test_geometry_gap_fixture_reports_geometry_topology_mismatch():
    result = validate_brep_topology(geometry_gap_box(size_mm=10.0, kernel_tolerance_mm=0.001))

    assert result.verdict == "fail"
    assert result.measured_value["geometry_topology_mismatches"] == 1
    assert "geometry_topology_mismatch" in _issue_codes(result)


def test_brep_result_contract_contains_required_fields():
    result = validate_brep_topology(box_solid(size_mm=10.0))

    for field in (
        "verdict",
        "measured_value",
        "threshold",
        "units",
        "locations",
        "params_used",
        "geometry_metadata",
        "limitations",
    ):
        assert hasattr(result, field), f"missing field: {field}"

    assert result.params_used["kernel_tolerance_mm"] == 0.001
    assert result.geometry_metadata["representation"] == "topological_brep_fixture"


def test_brep_result_to_dict_is_serialisable():
    result = validate_brep_topology(box_solid(size_mm=10.0))
    d = result.to_dict()

    assert isinstance(d, dict)
    assert d["verdict"] == "pass"
    assert "geometry_metadata" in d


def _issue_codes(result):
    return {issue.code for issue in result.issues}
