# Validator Template & Recipes

Reference for `cad-validator-designer/SKILL.md`.

## Canonical result schema
```json
{
  "schema_version": "1.0",
  "validator_id": "wall_thickness_ray",
  "verdict": "fail",
  "preconditions_ok": true,
  "measured_value": 0.82,
  "threshold": 1.0,
  "comparison": ">=",
  "units": "mm",
  "coordinate_frame": "part",
  "params_used": { "tolerance_mm": 0.01, "sample_density_per_mm2": 4, "pull_dir": null },
  "locations": [
    { "kind": "point", "id": "sample_0", "point": [12.4, -3.1, 8.0], "note": "thinnest sampled point" }
  ],
  "limitations": "sampled; local thin spots between samples may be missed"
}
```
Counts are integers (exact); measured values are floats (tolerance-compared in tests). `locations` enables viewer traceability (see cad-3d-ui-review).

## Reusable skeleton (Python)
```python
from dataclasses import dataclass, field

@dataclass
class ValidationResult:
    schema_version: str        # always "1.0"
    validator_id: str
    verdict: str               # "pass" | "fail" | "warning" | "not_applicable" | "error"
    measured_value: float | None
    threshold: float | None
    comparison: str            # ">=" | ">" | "<=" | "<" | "==" | "!=" | "in_range" | "none"
    units: str
    preconditions_ok: bool
    params_used: dict
    coordinate_frame: str = "world"
    locations: list = field(default_factory=list)
    limitations: str = ""
    error_detail: str = ""     # required when verdict="error"
    input_hash: str = ""       # optional SHA-256 hex prefix of geometry input

def validate(geometry, *, threshold, units, tolerance, **params) -> ValidationResult:
    if not preconditions_met(geometry):               # gate first
        return ValidationResult("1.0","X","error",None,threshold,"none",units,False,params,
                                error_detail="preconditions not met")
    measured, where = measure(geometry, **params)     # deterministic measurement
    inclusive = True                                   # define boundary behavior explicitly
    ok = measured >= threshold if inclusive else measured > threshold
    return ValidationResult("X","pass" if ok else "fail",
                            measured, threshold, units, True, params, where)
```

## Per-check recipes

### Wall thickness
- **Ray method:** sample surface points; cast ray along −normal; first opposite-surface hit gives local thickness; report min. Density bounds miss-risk.
- **Sphere/medial method:** grow the largest inscribed sphere at sampled interior points; 2×radius ≈ thickness. Better for blobby parts.
- **Opposite-face (B-Rep):** pair faces with anti-parallel normals; min gap. Good for plate-like parts.
- **Limits:** ray/sample methods miss thin features between samples; report density + recommend a second method for safety-critical walls.

### Draft angle
- For pull direction d and outward face normal n: draft = 90° − angle(n, d) (sign by convention). Pass if draft ≥ required everywhere on the face. Curved faces: evaluate per parametric region; report the worst region.

### Undercut
- Face is a potential undercut if n·d < −sin(θ_tol) (points away from pull) AND occluded along d (ray from face toward tool exit hits other material). Depends on correct d and clean normals.

### Interference / clearance / collision
- **Interference:** BVH broad-phase cull → narrow-phase intersection. Distinguish touching (gap ≤ eps), clearance violation (gap < required), penetration (shared interior). Report which.
- **Clearance:** BVH-accelerated min distance; closest-point must cover face/edge/vertex Voronoi regions.
- **Collision along motion:** swept volume, or discrete steps fine enough that no part moves more than its thinnest dimension per step (else tunneling).

### Hole detection
- **B-Rep:** recognize cylindrical faces; classify blind vs through by capping faces; radius from surface. Chamfers/counterbores need feature logic.
- **Mesh:** detect boundary loops (through-holes as openings) or fit cylinders to triangle clusters (approximate).

### Section analysis
- Intersect a cutting plane with the solid → 2D profile; compute area, perimeter, min wall in section, enclosed regions. Degenerate when the plane lies exactly on a face/edge — offset the plane sub-tolerance or handle explicitly.

### Measurement validation
- On B-Rep: exact distance/angle/radius between recognized entities. On mesh: same queries carry tessellation error — report the error band. Never present a mesh measurement as exact.

## Determinism checklist
- [ ] No reliance on hash/set iteration order affecting the verdict.
- [ ] Sampling seeds fixed (if random sampling used at all — prefer deterministic grids).
- [ ] Stable summation for accumulated quantities feeding a verdict.
- [ ] Same result across platforms (avoid platform-specific FP where decisive).

## Honesty checklist
- [ ] False-negative modes documented (what it can miss).
- [ ] False-positive modes documented (what it over-flags).
- [ ] Sampling density stated; not presented as exhaustive.
- [ ] Mesh measurements flagged as carrying tessellation error.
