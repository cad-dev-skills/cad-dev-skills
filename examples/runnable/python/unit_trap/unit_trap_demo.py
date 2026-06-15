"""
Unit-trap demo: the 16387x volume bug.

A part modelled in inches, volume measured as if in mm -- the length
scale factor (25.4) cubes into 25.4^3 = 16387.

Run:
    python examples/runnable/python/unit_trap/unit_trap_demo.py

No external dependencies required.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from math import isclose
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT))

from fixtures.mesh import unit_cube, weld_vertices  # noqa: E402

# ---------------------------------------------------------------------------
# Build a 1-inch cube (side = 25.4 mm) using the fixture library.
# The fixture is created with size_mm units, but we treat coordinates as
# dimensionless "units" to simulate a part authored in inches.
# ---------------------------------------------------------------------------
INCH_IN_MM = 25.4
cube_in_inches = unit_cube(size_mm=1.0)   # side = 1.0 "unit" -- intended as 1 inch


# ---------------------------------------------------------------------------
# WRONG: compute volume without converting units.
# The algorithm sees coordinates in the range [0, 1] and treats them as mm.
# ---------------------------------------------------------------------------
def _signed_volume(mesh):
    total = 0.0
    for a_i, b_i, c_i in mesh.faces:
        a, b, c = mesh.vertices[a_i], mesh.vertices[b_i], mesh.vertices[c_i]
        total += (a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return abs(total)


wrong_volume_mm3 = _signed_volume(cube_in_inches)
expected_volume_mm3 = INCH_IN_MM ** 3   # 1 in^3 = 16387.064 mm^3

print("=" * 60)
print("Unit-trap demo: 1-inch cube, volume measured without conversion")
print("=" * 60)
print(f"  Coordinate range (raw):         0.0 -- {cube_in_inches.vertices[6][0]:.4f}  (1 inch stored as 1.0)")
print(f"  Wrong volume (no conversion):   {wrong_volume_mm3:.6f} mm^3")
print(f"  Expected volume (1 in^3):       {expected_volume_mm3:.6f} mm^3")
ratio = expected_volume_mm3 / wrong_volume_mm3
print(f"  Ratio expected/wrong:           {ratio:.2f}x  (= 25.4^3 = {INCH_IN_MM**3:.2f})")
print()

# ---------------------------------------------------------------------------
# FIX: scale coordinates at import time, then compute volume.
# ---------------------------------------------------------------------------
scaled_vertices = tuple(
    (v[0] * INCH_IN_MM, v[1] * INCH_IN_MM, v[2] * INCH_IN_MM)
    for v in cube_in_inches.vertices
)
cube_in_mm = replace(cube_in_inches, vertices=tuple(scaled_vertices), units="mm")
cube_in_mm = weld_vertices(cube_in_mm)  # ensure topology is clean after scale

correct_volume_mm3 = _signed_volume(cube_in_mm)
print("After applying the 25.4x conversion at import:")
print(f"  Coordinate range (mm):   0.0 -- {cube_in_mm.vertices[6][0]:.4f}")
print(f"  Correct volume:          {correct_volume_mm3:.6f} mm^3")
print(f"  Matches expected:        {isclose(correct_volume_mm3, expected_volume_mm3, rel_tol=1e-6)}")
print()
print("Rule: convert units at the import boundary, log the factor,")
print("      and sanity-check the bounding box before computing anything.")
