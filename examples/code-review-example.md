# Example: CAD Code Review

A realistic `/cad-code-review` session on a wall-thickness validator. Shows the before code, the findings, and the corrected version.

## The prompt
> `/cad-code-review Review this wall thickness validator.`

## Before (submitted code)
```python
import numpy as np

def check_wall_thickness(mesh, min_thickness=1.0):
    thicknesses = []
    for f in mesh.faces:
        p0, p1, p2 = mesh.vertices[f]
        center = (p0 + p1 + p2) / 3
        normal = np.cross(p1 - p0, p2 - p0)
        # shoot a ray inward, find opposite surface
        hit = ray_hit(mesh, center, -normal)
        thicknesses.append(hit.distance)
    min_t = min(thicknesses)
    return min_t == min_thickness   # pass?
```

## Findings
```
CAD Code Review — check_wall_thickness
[CRITICAL] line 14: `min_t == min_thickness` — float equality on a measured length.
  Why (CAD): floating-point thickness will essentially never equal the threshold exactly;
  this returns False almost always and never expresses "≥".
  Fix: compare with intent: `min_t >= min_thickness - tol` (define inclusivity), tol in mm.

[CRITICAL] no units anywhere. min_thickness=1.0 — mm? in? STL has no units.
  Fix: name it min_mm, log the assumed unit at import, sanity-check bbox.

[CRITICAL] line 8: normal not normalized; line 9 ray direction -normal has arbitrary length.
  Also: degenerate triangles (collinear) give a zero/NaN normal that poisons the ray.
  Fix: normalize; skip triangles with area < eps_area.

[CRITICAL] no watertight/manifold precondition. Inward ray casting on an open or
  non-manifold mesh yields garbage "opposite surface" hits.
  Fix: gate on mesh.is_watertight and mesh.is_winding_consistent.

[WARN] face-center sampling only — one ray per face. Misses thin spots between/within
  large faces. Presenting this as exhaustive is dishonest.
  Fix: state sampling density; for safety-critical walls add an inscribed-sphere pass.

[WARN] returns a bare bool — no measured value, no location. Un-debuggable, not traceable.
  Fix: return {verdict, measured_value, threshold, units, locations}.

[WARN] O(n) rays but ray_hit may be O(n) each → O(n²) on big meshes. Use a BVH.

Summary: 4 critical, 3 warn. Preconditions enforced? No. Test gaps: invalid-geometry,
boundary-tolerance, units.
```

## After (corrected)
```python
import numpy as np
from dataclasses import dataclass, field

class PreconditionError(Exception): pass

@dataclass
class ValidationResult:
    verdict: str            # "pass" | "fail"
    measured_value: float   # min wall, mm
    threshold: float        # min_mm
    units: str = "mm"
    locations: list = field(default_factory=list)
    params_used: dict = field(default_factory=dict)
    limitations: str = ""

def check_wall_thickness(mesh, *, min_mm, tol_mm=0.01, eps_area=1e-12,
                         inclusive=True):
    if not (mesh.is_watertight and mesh.is_winding_consistent):
        raise PreconditionError("mesh must be watertight and consistently wound")

    # one accelerated proximity engine, built once (BVH under the hood)
    prox = mesh.proximity_engine()        # e.g. trimesh ProximityQuery

    min_t, worst_pt = np.inf, None
    for f in mesh.faces:
        p0, p1, p2 = mesh.vertices[f]
        n = np.cross(p1 - p0, p2 - p0)
        area2 = float(n @ n)
        if area2 < eps_area:              # skip degenerate triangle
            continue
        n = n / np.sqrt(area2)            # unit normal
        c = (p0 + p1 + p2) / 3.0
        d = prox.ray_opposite_distance(c, -n)   # nearest opposite surface, mm
        if d is not None and d < min_t:
            min_t, worst_pt = d, c

    ok = (min_t >= min_mm - tol_mm) if inclusive else (min_t > min_mm + tol_mm)
    return ValidationResult(
        verdict="pass" if ok else "fail",
        measured_value=float(min_t), threshold=float(min_mm), units="mm",
        locations=[{"type": "point", "xyz_mm": None if worst_pt is None
                    else worst_pt.tolist(), "note": "thinnest sampled point"}],
        params_used={"tol_mm": tol_mm, "sampling": "per-face center ray"},
        limitations="sampled per face; local thin spots between/within faces may be "
                    "missed — add an inscribed-sphere pass for safety-critical walls; "
                    "mesh-derived, carries tessellation error",
    )
```

## What changed (and why it matters)
- Float `==` → tolerance-aware `>=` with explicit inclusivity.
- Units made explicit (`min_mm`, `tol_mm`) and documented.
- Degenerate triangles skipped before normal use; normals normalized.
- Watertight/manifold precondition enforced (raises, not silently wrong).
- Structured, located, measured result (traceable in a viewer).
- BVH-backed proximity built once (not O(n²)).
- Honest `limitations` string — the validator no longer pretends to be exhaustive.

The AI rewrote and explained the checker; the *checker* still owns the pass/fail.
