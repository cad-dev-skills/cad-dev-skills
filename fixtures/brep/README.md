# B-Rep Fixtures

Generated topology-level B-Rep fixtures for validity and kernel-readiness tests.

These fixtures do not replace a real CAD kernel. They model the topology contract
that exact kernels enforce: vertices, edges, oriented edge uses, face loops, shells,
and kernel tolerance. They are intentionally small so validity failures are easy to
inspect in code review.

All default dimensions are millimeters. The reference box is `10 mm` on each side.
Default kernel tolerance is `0.001 mm`.

## Fixtures

| Fixture | Expected topology state | Intended failure mode |
|---|---|---|
| `box_solid()` | closed, manifold, consistently oriented shell | valid reference solid |
| `open_box_missing_face()` | open shell with boundary edges | volume/boolean readiness must fail |
| `nonmanifold_box_duplicate_face()` | one face duplicated in the shell | edges incident to 3 faces |
| `micro_edge_box()` | valid box plus one unused edge below kernel tolerance | micro-edge and unused-edge defects |
| `geometry_gap_box()` | topology is closed but one face carries gap metadata above tolerance | topology/geometry mismatch |

## Usage

```python
from fixtures.brep import box_solid, open_box_missing_face

solid = box_solid(size_mm=10.0, kernel_tolerance_mm=0.001)
broken = open_box_missing_face(size_mm=10.0)
```

Use these fixtures for topology-level regression tests and skill examples. Use a
real kernel such as OpenCascade, Parasolid, ACIS, or CGAL for production validity
verdicts and healing.
