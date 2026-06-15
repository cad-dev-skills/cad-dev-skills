# Example: Geometry Test Generation (non-manifold mesh cases)

A `/cad-test-generator` session producing regression tests + fixtures for non-manifold and related invalid-geometry cases. Framework: pytest + Trimesh.

## The prompt
> `/cad-test-generator Generate regression tests for non-manifold mesh cases.`

## fixtures.py
```python
import numpy as np
import trimesh

def unit_cube_mesh(size_mm=10.0):
    """Watertight, manifold reference cube. Volume = size^3 mm^3."""
    return trimesh.creation.box(extents=(size_mm,)*3)

def make_open(mesh):
    """Remove one face -> open shell (boundary edges, not watertight)."""
    m = mesh.copy()
    keep = np.ones(len(m.faces), dtype=bool); keep[0] = False
    m.update_faces(keep)
    return m

def make_nonmanifold(mesh):
    """Duplicate a face so one edge is shared by 3 faces (non-manifold edge)."""
    m = mesh.copy()
    m.faces = np.vstack([m.faces, m.faces[0]])
    return m

def add_degenerate_triangle(mesh):
    """Append a zero-area (collinear) triangle."""
    m = mesh.copy(); v = len(m.vertices)
    m.vertices = np.vstack([m.vertices, [[0,0,0],[1,0,0],[2,0,0]]])
    m.faces = np.vstack([m.faces, [v, v+1, v+2]])
    return m

def add_duplicate_vertices(mesh, eps=1e-12):
    """Append a coincident-but-distinct vertex (pre-merge defect)."""
    m = mesh.copy()
    m.vertices = np.vstack([m.vertices, m.vertices[0] + eps])
    return m
```

## test_nonmanifold.py
```python
import pytest
from fixtures import (unit_cube_mesh, make_open, make_nonmanifold,
                      add_degenerate_triangle, add_duplicate_vertices)

def test_reference_cube_is_clean():
    m = unit_cube_mesh(10.0)
    assert m.is_watertight
    assert m.is_winding_consistent
    assert m.volume == pytest.approx(1000.0, abs=1e-6)   # 10^3 mm^3, tolerance not ==

def test_nonmanifold_edge_detected():
    m = make_nonmanifold(unit_cube_mesh())
    # trimesh exposes non-manifold edges; the duplicated face creates one
    assert not m.is_watertight                            # extra face breaks the 2-per-edge rule
    # if your validator returns counts:
    # r = validate_manifold(m); assert r.nonmanifold_edges > 0

def test_open_shell_not_watertight():
    m = make_open(unit_cube_mesh())
    assert not m.is_watertight                            # boundary edges present

def test_volume_rejects_open_shell():
    m = make_open(unit_cube_mesh())
    with pytest.raises(Exception):                        # PreconditionError in your code
        compute_volume_strict(m)                          # must refuse, not return garbage

def test_degenerate_triangle_skipped_no_nan():
    m = add_degenerate_triangle(unit_cube_mesh())
    normals = safe_face_normals(m)                        # your normal routine
    import numpy as np
    assert not np.isnan(normals).any()                   # degenerate must be skipped, not NaN

def test_duplicate_vertices_merge_then_watertight():
    m = add_duplicate_vertices(unit_cube_mesh())
    m.merge_vertices()                                    # merge BEFORE topology checks
    assert m.is_watertight                               # closed again after merge
```

## test_boundary_tolerance.py (thresholds need the boundary trio)
```python
import pytest
from fixtures import unit_cube_mesh

# Example: a "min edge length" cleanliness check at 0.05 mm with tol 0.001 mm
MIN_EDGE_MM, TOL_MM = 0.05, 0.001

@pytest.mark.parametrize("edge_mm,expected", [
    (MIN_EDGE_MM - 2*TOL_MM, "fail"),   # clearly below
    (MIN_EDGE_MM,            "pass"),   # exactly at (define inclusivity in the check!)
    (MIN_EDGE_MM + 2*TOL_MM, "pass"),   # clearly above
])
def test_min_edge_boundary(edge_mm, expected):
    m = cube_with_short_edge(edge_mm)               # fixture that injects one short edge
    r = check_min_edge(m, min_mm=MIN_EDGE_MM, tol_mm=TOL_MM)
    assert r.verdict == expected
```

## Why these tests
- **Invalid-geometry coverage:** open shell, non-manifold edge, degenerate triangle, duplicate vertices — the defects real meshes carry.
- **Tolerance, not `==`:** the reference volume uses `pytest.approx`; counts (integers) compare exactly.
- **Order matters:** `test_duplicate_vertices_merge_then_watertight` encodes the rule that you merge before checking topology.
- **Boundary trio:** every threshold gets below/at/above, using the real tolerance, with inclusivity defined.
- **Refusal is a behavior:** `test_volume_rejects_open_shell` asserts the code *refuses* invalid input rather than returning a confident wrong number.
