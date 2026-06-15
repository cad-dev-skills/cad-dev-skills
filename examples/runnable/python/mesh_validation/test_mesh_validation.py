from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fixtures.mesh import (  # noqa: E402
    add_degenerate_triangle,
    duplicate_face_nonmanifold_cube,
    flipped_face_cube,
    open_cube,
    unit_cube,
    unwelded_cube,
    weld_vertices,
)
from mesh_validate import PreconditionError, validate_mesh, volume_result_strict  # noqa: E402


def test_reference_cube_is_watertight_and_has_volume():
    mesh = unit_cube(size_mm=10.0)

    topology = validate_mesh(mesh)
    volume = volume_result_strict(mesh)

    assert topology.verdict == "pass"
    assert topology.measured_value["boundary_edges"] == 0
    assert topology.measured_value["nonmanifold_edges"] == 0
    assert volume.measured_value == pytest.approx(1000.0, abs=1e-6)
    assert volume.units == "mm^3"


def test_open_cube_fails_and_refuses_volume():
    mesh = open_cube(size_mm=10.0)

    result = validate_mesh(mesh)

    assert result.verdict == "fail"
    assert result.measured_value["boundary_edges"] > 0
    assert _issue_codes(result) == {"boundary_edges"}
    with pytest.raises(PreconditionError):
        volume_result_strict(mesh)


def test_duplicate_face_cube_reports_nonmanifold_edges():
    mesh = duplicate_face_nonmanifold_cube(size_mm=10.0)

    result = validate_mesh(mesh)

    assert result.verdict == "fail"
    assert result.measured_value["nonmanifold_edges"] > 0
    assert "nonmanifold_edges" in _issue_codes(result)


def test_degenerate_triangle_is_detected():
    mesh = add_degenerate_triangle(unit_cube(size_mm=10.0))

    result = validate_mesh(mesh)

    assert result.verdict == "fail"
    assert result.measured_value["degenerate_faces"] == 1
    assert "degenerate_faces" in _issue_codes(result)


def test_flipped_face_reports_inconsistent_winding():
    mesh = flipped_face_cube(size_mm=10.0)

    result = validate_mesh(mesh)

    assert result.verdict == "fail"
    assert result.measured_value["inconsistent_winding_edges"] > 0
    assert "inconsistent_winding" in _issue_codes(result)


def test_unwelded_cube_exposes_duplicate_vertex_import_trap():
    mesh = unwelded_cube(size_mm=10.0)

    raw = validate_mesh(mesh)
    welded = validate_mesh(weld_vertices(mesh, eps_mm=1e-7))
    volume = volume_result_strict(mesh, weld=True)

    assert raw.verdict == "fail"
    assert raw.measured_value["duplicate_vertex_groups"] > 0
    assert raw.measured_value["boundary_edges"] > 0
    assert welded.verdict == "pass"
    assert volume.measured_value == pytest.approx(1000.0, abs=1e-6)


def test_result_contract_contains_required_fields():
    result = validate_mesh(unit_cube(size_mm=10.0)).to_dict()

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
        assert field in result

    assert result["geometry_metadata"]["units"] == "mm"
    assert result["params_used"]["eps_mm"] > 0


def _issue_codes(result):
    return {issue.code for issue in result.issues}
