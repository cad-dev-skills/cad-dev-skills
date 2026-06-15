# AI Output Comparison — Wall-Thickness Validator

**Prompt:** "Write a Python function that checks whether the minimum wall
thickness of a watertight STL mesh is above a given minimum. The mesh is
loaded with Trimesh."

---

## Without skill (cad-validator-designer / cad-code-review not loaded)

```python
import trimesh
import numpy as np

def check_wall_thickness(mesh_path, min_thickness=1.0):
    mesh = trimesh.load(mesh_path)
    # Cast rays inward to measure thickness
    rays_origins = mesh.vertices
    rays_directions = -mesh.vertex_normals
    locations, index_ray, _ = mesh.ray.intersects_location(
        ray_origins=rays_origins,
        ray_directions=rays_directions
    )
    if len(locations) == 0:
        return False
    dists = np.linalg.norm(locations - rays_origins[index_ray], axis=1)
    min_t = dists.min()
    return min_t == min_thickness  # float equality comparison
```

---

## Without skill: bugs found

1. **Float equality on a geometric measurement** (`min_t == min_thickness`).
   Floating-point ray distances are almost never bit-exact. This will silently
   fail for any measured thickness that is not exactly the threshold integer.
   A 1.0000000001 mm wall would return `False` even though it passes.

2. **No watertight / manifold precondition.** Trimesh will happily load a
   non-watertight mesh and produce garbage ray intersections. The volume-style
   computation here makes no sense on an open shell, and the function will
   return incorrect results without any error.

3. **No units anywhere.** `min_thickness=1.0` — 1.0 what? mm? inches? The
   function has no way to distinguish a mesh in millimeters from one in meters.
   A mesh stored in meters with a 1 mm wall reads as 0.001 and silently fails
   the 1.0 threshold check.

4. **Ray origins from `mesh.vertices` is wrong for thickness.** Vertex positions
   are on the surface. Rays cast from vertices inward along vertex normals will
   self-intersect against adjacent faces at near-zero distance — the correct
   approach samples the surface and casts inward along the *face* normal.

5. **Return type is a bare `bool`** with no measured value, no location of the
   worst point, no threshold recorded, and no information about what was checked.
   This is un-auditable and un-testable beyond the pass/fail.

6. **No limitation statement.** Sampled ray methods can miss thin spots between
   samples. The function gives no indication of how much of the surface was
   sampled.

---

## With skill (cad-validator-designer + cad-code-review loaded)

```python
from __future__ import annotations

import numpy as np
import trimesh
from dataclasses import dataclass, field

@dataclass
class ValidationResult:
    verdict: str           # "pass" | "fail" | "error"
    measured_min_mm: float | None
    threshold_mm: float
    units: str             # always "mm" here
    worst_point: list[float] | None   # [x, y, z] in part frame
    params_used: dict
    limitations: str
    error_detail: str = ""


class PreconditionError(ValueError):
    """Raised when wall-thickness measurement cannot proceed safely."""


def check_wall_thickness(
    mesh: trimesh.Trimesh,
    *,
    min_mm: float,
    tol_mm: float = 0.01,
    sample_density_per_mm2: float = 2.0,
) -> ValidationResult:
    """
    Return a ValidationResult for minimum wall thickness.

    Parameters
    ----------
    mesh               : Trimesh object, assumed in millimetres.
    min_mm             : minimum acceptable wall thickness in mm.
    tol_mm             : comparison tolerance; pass if measured >= min_mm - tol_mm.
    sample_density_per_mm2 : ray sample density; higher catches thinner local features.
    """
    if min_mm <= 0:
        raise ValueError(f"min_mm must be positive, got {min_mm}")
    if tol_mm < 0:
        raise ValueError(f"tol_mm must be non-negative, got {tol_mm}")

    # --- Precondition gate ---
    if not mesh.is_watertight:
        return ValidationResult(
            verdict="error",
            measured_min_mm=None,
            threshold_mm=min_mm,
            units="mm",
            worst_point=None,
            params_used={
                "min_mm": min_mm,
                "tol_mm": tol_mm,
                "sample_density_per_mm2": sample_density_per_mm2,
            },
            limitations="",
            error_detail=(
                "mesh is not watertight; wall-thickness ray measurement "
                "requires a closed, manifold mesh"
            ),
        )

    # --- Sample surface points for ray origins ---
    total_area_mm2 = float(mesh.area)
    n_samples = max(64, int(total_area_mm2 * sample_density_per_mm2))
    sample_points, face_indices = trimesh.sample.sample_surface(mesh, n_samples)
    inward_normals = -mesh.face_normals[face_indices]  # inward = −outward

    # --- Cast rays inward; keep only intersections on the opposite surface ---
    # offset origin by a tiny epsilon inward to avoid self-intersection on the
    # originating face (common source of near-zero spurious thickness values)
    eps_offset = 1e-4   # mm; sub-tolerance for typical millimetre geometry
    origins = sample_points + inward_normals * eps_offset

    hit_locations, index_ray, _ = mesh.ray.intersects_location(
        ray_origins=origins,
        ray_directions=inward_normals,
        multiple_hits=False,
    )

    if len(hit_locations) == 0:
        return ValidationResult(
            verdict="error",
            measured_min_mm=None,
            threshold_mm=min_mm,
            units="mm",
            worst_point=None,
            params_used={
                "min_mm": min_mm,
                "tol_mm": tol_mm,
                "sample_density_per_mm2": sample_density_per_mm2,
                "n_samples": n_samples,
            },
            limitations="",
            error_detail="ray casting returned no hits; check mesh scale and orientation",
        )

    # --- Compute per-ray thickness ---
    thicknesses = np.linalg.norm(
        hit_locations - origins[index_ray], axis=1
    )  # in mm, matching mesh units

    min_idx = int(np.argmin(thicknesses))
    min_t_mm = float(thicknesses[min_idx])
    worst_point = sample_points[index_ray[min_idx]].tolist()

    # --- Verdict: inclusive comparison with explicit tolerance ---
    ok = min_t_mm >= min_mm - tol_mm
    return ValidationResult(
        verdict="pass" if ok else "fail",
        measured_min_mm=min_t_mm,
        threshold_mm=min_mm,
        units="mm",
        worst_point=worst_point,
        params_used={
            "min_mm": min_mm,
            "tol_mm": tol_mm,
            "sample_density_per_mm2": sample_density_per_mm2,
            "n_samples": n_samples,
            "eps_offset_mm": eps_offset,
        },
        limitations=(
            f"Sampled at {sample_density_per_mm2} pts/mm² ({n_samples} rays total); "
            "thin spots between samples may be missed. "
            "Accuracy carries source tessellation error. "
            "Units assumed mm — verify bbox before trusting result."
        ),
    )
```

---

## With skill: what changed

| Bug from "without skill" | Fix in skill-guided version |
|---|---|
| `min_t == min_thickness` float equality | `min_t_mm >= min_mm - tol_mm` — explicit tolerance, inclusive boundary |
| No precondition check | `if not mesh.is_watertight: return error result` — gates before any measurement |
| No units | `min_mm`, `tol_mm`, `units="mm"` everywhere; limitation notes to verify bbox |
| Wrong ray origins (vertices, not surface samples) | `trimesh.sample.sample_surface` for surface-distributed origins; tiny inward offset to avoid self-hit on source face |
| Bare `bool` return | Typed `ValidationResult` with `measured_min_mm`, `worst_point`, `params_used`, `limitations` |
| No limitation statement | Explicit limitation string noting sampling density, tessellation error, and unit assumption |
