# Example: Mesh Validator (STL import pipeline)

A `/mesh-quality-review` session on an STL import that computes part volume. Shows the diagnosis and the corrected pipeline.

## The prompt
> `/mesh-quality-review Review this STL import pipeline.`

## Before (submitted code)
```python
import trimesh

def part_volume(path):
    mesh = trimesh.load(path)          # an STL
    return mesh.volume                 # report volume
```

## Diagnosis
```
Mesh QA Report — part_volume
Units (assumed): UNKNOWN — STL carries no units. Assuming mm; bbox not checked.
[CRIT] No watertight/manifold check before mesh.volume. If the STL is open or
       non-manifold, volume is meaningless (trimesh may still return a number).
[CRIT] No duplicate-vertex merge. STL stores per-triangle vertices; coincident
       vertices are distinct until merged, creating phantom boundary edges →
       is_watertight can read False on an actually-closed part (or hide real gaps).
[WARN] Stored STL facet normals trusted implicitly. Recompute from winding.
[WARN] No bbox sanity check — a 25.4× unit error would silently cube into volume
       (×16387).
[WARN] No reporting of the tessellation-error caveat on the returned volume.
Fit-for-purpose: volume = NO (preconditions not established).
```

## After (corrected)
```python
import numpy as np
import trimesh

class PreconditionError(Exception): pass

def part_volume(path, *, units="mm", expected_bbox_mm=None, merge_eps=None):
    mesh = trimesh.load(path, process=False)   # we control processing explicitly

    # 1) merge coincident vertices (unit-aware eps) BEFORE topology checks
    if merge_eps is None:
        diag = float(np.linalg.norm(mesh.bounds[1] - mesh.bounds[0]))
        merge_eps = max(1e-9, 1e-7 * diag)
    mesh.merge_vertices(digits_vertex=None)     # trimesh merges within its tol
    mesh.remove_degenerate_faces()
    mesh.remove_duplicate_faces()

    # 2) unit sanity (STL has no units): catch 25.4x / 1000x errors
    size = mesh.bounds[1] - mesh.bounds[0]
    if expected_bbox_mm is not None:
        ratio = np.max(size) / max(expected_bbox_mm, 1e-12)
        if ratio > 5 or ratio < 0.2:
            raise PreconditionError(
                f"bbox {size} {units} implausible vs expected ~{expected_bbox_mm} "
                f"{units}; suspect a unit mismatch (×25.4 or ×1000)")

    # 3) recompute normals from winding; enforce watertight + consistent winding
    mesh.fix_normals()                          # consistent winding + outward
    if not (mesh.is_watertight and mesh.is_winding_consistent):
        raise PreconditionError("mesh not watertight/consistent; volume undefined")

    # 4) volume valid now; report with caveat
    vol = float(mesh.volume)                     # mm^3 (divergence theorem)
    return {
        "volume": vol, "units": f"{units}^3",
        "watertight": True, "vertices": len(mesh.vertices),
        "limitations": "value carries the source STL tessellation error; "
                       "STL has no units — assumed " + units,
    }
```

## Why each step
1. **Merge first** — otherwise edge counts (and thus watertight/manifold verdicts) are wrong.
2. **Unit sanity** — STL has no units; a bbox plausibility check catches the 25.4×/1000× class before it cubes into the volume.
3. **Recompute normals + enforce watertight** — `mesh.volume` (divergence theorem `Σ p0·(p1×p2)/6`) is only valid on a watertight, consistently wound mesh; the sign depends on outward winding.
4. **Report the caveat** — the number is approximate to the STL's tessellation; never present it as exact.

## Suggested fixtures (route to cad-test-generator)
- `unit_cube` (volume = 1000 mm³ at 10 mm): happy path.
- `open_cube` (one face removed): must raise PreconditionError.
- `nonmanifold_cube`: must be detected after merge.
- `inch_cube` (×25.4): must trip the bbox sanity check.
