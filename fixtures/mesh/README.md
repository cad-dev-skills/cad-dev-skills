# Mesh Fixtures

Pure Python triangle-mesh fixtures for CAD validation tests.

All default dimensions are millimeters. The reference cube is `10 mm` on each side,
so the expected watertight volume is `1000 mm^3`.

## Fixtures

| Fixture | Expected state | Purpose |
|---|---|---|
| `unit_cube()` | watertight, manifold, consistently wound | happy-path volume and topology |
| `open_cube()` | boundary edges, not watertight | volume precondition refusal |
| `duplicate_face_nonmanifold_cube()` | non-manifold edges | manifoldness failure |
| `flipped_face_cube()` | one triangle has reversed winding | normal/orientation consistency failure |
| `add_degenerate_triangle(unit_cube())` | one zero-area triangle | degenerate-face handling |
| `unwelded_cube()` | geometrically closed but topologically open before welding | duplicate-vertex import trap |

## Usage

```python
from fixtures.mesh import unit_cube, open_cube, weld_vertices

cube = unit_cube(size_mm=10.0)
broken = open_cube(size_mm=10.0)
welded = weld_vertices(cube, eps_mm=1e-7)
```

`write_ascii_stl(mesh, path)` can emit an inspectable ASCII STL for external tools.
STL files carry no unit metadata; keep units in the surrounding test or manifest.
