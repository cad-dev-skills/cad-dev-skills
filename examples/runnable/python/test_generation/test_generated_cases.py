"""
Runnable proof for the cad-test-generator skill.

Demonstrates three test patterns the skill teaches:

  1. Boundary-trio  — at-threshold, just-above (pass), just-below (fail).
     Tests the exact flip point of a validator, not just a happy path.

  2. Invalid-geometry gate — non-watertight and non-manifold meshes must
     raise PreconditionError or return verdict='fail' before any measurement.
     Validators must never silently produce a number on dirty input.

  3. Structured-result assertion — tests assert on measured_value + threshold
     + verdict together, not on a bare bool. This proves the validator is
     auditable, not just pass/fail.

Run from the repo root:
    python -B -m pytest examples/runnable/python/test_generation -v
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from math import isclose
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mesh_validation"))

from fixtures.mesh import (  # noqa: E402
    Mesh,
    open_cube,
    duplicate_face_nonmanifold_cube,
    unit_cube,
    weld_vertices,
)
from mesh_validate import PreconditionError, validate_mesh, volume_result_strict  # noqa: E402


# ---------------------------------------------------------------------------
# A minimal wall-thickness validator to demonstrate boundary-trio testing.
# In production this comes from cad-validator-designer; here it is inlined
# to keep this file self-contained and dependency-free.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ThicknessResult:
    verdict: str          # "pass" | "fail" | "error"
    measured_mm: float | None
    threshold_mm: float
    tol_mm: float
    units: str = "mm"
    error_detail: str = ""


def check_min_wall(mesh: Mesh, *, min_mm: float, tol_mm: float = 0.0) -> ThicknessResult:
    """
    Toy wall-thickness check using bounding-box shortest dimension as a proxy.

    Real wall checks use inward ray casting (see cad-validator-designer);
    this stand-in is intentionally simple so the boundary-trio logic is clear.

    Precondition: mesh must be watertight and manifold (checked via validate_mesh).
    Comparison: measured >= min_mm - tol_mm  (inclusive, tolerance-aware, no float ==).
    """
    topology = validate_mesh(mesh)
    if topology.verdict != "pass":
        codes = ", ".join(i.code for i in topology.issues)
        return ThicknessResult(
            verdict="error",
            measured_mm=None,
            threshold_mm=min_mm,
            tol_mm=tol_mm,
            error_detail=f"precondition failed: {codes}",
        )

    meta = topology.geometry_metadata
    bbox_size = meta["bbox_size"]
    measured = min(bbox_size)   # shortest bbox dimension as proxy for min wall

    ok = measured >= min_mm - tol_mm
    return ThicknessResult(
        verdict="pass" if ok else "fail",
        measured_mm=measured,
        threshold_mm=min_mm,
        tol_mm=tol_mm,
    )


# ---------------------------------------------------------------------------
# Pattern 1 — Boundary-trio tests
#
# Rule from cad-test-generator: always test three points around the threshold:
#   - exactly at threshold  → should pass (>= with tol=0)
#   - just above            → must pass
#   - just below            → must fail
#
# These three cases together verify the comparison operator AND its inclusivity.
# Testing only the happy path misses the boundary flip entirely.
# ---------------------------------------------------------------------------

SIDE_MM = 10.0
CUBE = weld_vertices(unit_cube(size_mm=SIDE_MM))


def test_boundary_at_threshold_passes():
    """Measured == threshold with tol=0 must pass (>= is inclusive)."""
    result = check_min_wall(CUBE, min_mm=SIDE_MM, tol_mm=0.0)
    assert result.verdict == "pass", (
        f"at-threshold case must pass; measured={result.measured_mm} threshold={result.threshold_mm}"
    )
    assert result.measured_mm is not None
    assert isclose(result.measured_mm, SIDE_MM, rel_tol=1e-9)


def test_boundary_just_above_passes():
    """Measured > threshold must pass."""
    result = check_min_wall(CUBE, min_mm=SIDE_MM - 0.001, tol_mm=0.0)
    assert result.verdict == "pass", (
        f"just-above case must pass; measured={result.measured_mm} threshold={result.threshold_mm}"
    )


def test_boundary_just_below_fails():
    """Measured < threshold must fail."""
    result = check_min_wall(CUBE, min_mm=SIDE_MM + 0.001, tol_mm=0.0)
    assert result.verdict == "fail", (
        f"just-below case must fail; measured={result.measured_mm} threshold={result.threshold_mm}"
    )


def test_tolerance_tol_mm_widens_pass_region():
    """
    With tol_mm > 0, pass condition is measured >= threshold - tol_mm.
    A measurement that would fail without tolerance must pass when tol covers the gap.
    """
    gap = 0.5
    result_no_tol = check_min_wall(CUBE, min_mm=SIDE_MM + gap, tol_mm=0.0)
    result_with_tol = check_min_wall(CUBE, min_mm=SIDE_MM + gap, tol_mm=gap)

    assert result_no_tol.verdict == "fail", "without tolerance the gap must cause failure"
    assert result_with_tol.verdict == "pass", "tolerance must cover the gap and produce pass"


# ---------------------------------------------------------------------------
# Pattern 2 — Invalid-geometry gate tests
#
# Rule from cad-test-generator: every validator must have at least one test
# confirming it REFUSES to compute on invalid input. If a validator silently
# returns a number on a non-watertight mesh, the test suite is incomplete.
# ---------------------------------------------------------------------------

def test_open_mesh_returns_error_not_a_measurement():
    """
    An open (non-watertight) mesh must not produce a wall-thickness measurement.
    The validator must return verdict='error' with a meaningful error_detail.
    """
    mesh = weld_vertices(open_cube(size_mm=SIDE_MM))
    result = check_min_wall(mesh, min_mm=1.0)

    assert result.verdict == "error", (
        "open mesh must not produce a measurement; validator must gate on precondition"
    )
    assert result.measured_mm is None, "measured_mm must be None when precondition fails"
    assert result.error_detail, "error_detail must explain why the validator could not run"


def test_nonmanifold_mesh_returns_error_not_a_measurement():
    """
    A non-manifold mesh (duplicate face → 3-fan edges) must be rejected.
    """
    mesh = weld_vertices(duplicate_face_nonmanifold_cube(size_mm=SIDE_MM))
    result = check_min_wall(mesh, min_mm=1.0)

    assert result.verdict == "error"
    assert result.measured_mm is None


def test_open_mesh_also_refuses_volume():
    """
    Cross-check: the same invalid mesh that the wall checker rejects
    must also be refused by the volume validator (PreconditionError).
    This confirms the precondition gate is consistently enforced across checks.
    """
    mesh = weld_vertices(open_cube(size_mm=SIDE_MM))
    with pytest.raises(PreconditionError):
        volume_result_strict(mesh)


# ---------------------------------------------------------------------------
# Pattern 3 — Structured-result assertions
#
# Rule from cad-test-generator: assert on the full result contract, not on
# a bare boolean. A validator that returns True/False cannot be audited.
# Tests must verify: verdict + measured_value + threshold + units together.
# ---------------------------------------------------------------------------

def test_result_carries_measured_value_and_threshold():
    """
    A passing result must report what was measured alongside the threshold.
    Bare True/False is un-auditable — the test verifies the contract fields.
    """
    result = check_min_wall(CUBE, min_mm=5.0, tol_mm=0.01)

    assert result.verdict == "pass"
    assert result.measured_mm is not None, "measured_mm must be present even on pass"
    assert result.threshold_mm == 5.0,     "threshold must be recorded in the result"
    assert result.tol_mm == 0.01,          "tol_mm must be recorded in the result"
    assert result.units == "mm",           "units must be explicit in the result"


def test_failing_result_reports_measured_value_for_traceability():
    """
    A failing result must still report the measured value so an engineer
    can see how far below threshold the geometry is — not just that it failed.
    """
    result = check_min_wall(CUBE, min_mm=SIDE_MM + 5.0, tol_mm=0.0)

    assert result.verdict == "fail"
    assert result.measured_mm is not None, (
        "measured_mm must be present on fail so the shortfall is traceable"
    )
    assert result.measured_mm < result.threshold_mm, (
        "measured must be below threshold on a fail result"
    )
