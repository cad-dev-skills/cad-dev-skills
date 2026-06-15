---
name: mesh-quality-review
description: Review and validate triangle/polygon meshes for CAD, CAE, and 3D printing. Use whenever the task involves STL/OBJ/3MF/PLY import pipelines, mesh repair, or any question about watertightness, manifoldness, inverted/flipped normals, duplicate vertices, degenerate triangles, self-intersection, holes, triangle aspect ratio, or mesh quality before volume/FEA/printing. Use this skill when checking whether a mesh is valid, printable, or watertight, and when reviewing mesh-loading code.
---

# Mesh Quality Review

A mesh that renders fine can still be unusable for volume computation, FEA, or 3D printing. This skill enumerates the checks that actually matter, in priority order, with deterministic algorithms and honest failure modes. See `mesh-checks.md` for the per-check algorithm details and thresholds.

## When to use this skill

- Reviewing an STL/OBJ/3MF/PLY import or repair pipeline.
- Deciding whether a mesh is fit for purpose (printing, FEA, volume, booleans).
- Diagnosing a wrong volume, leaking slicer, or failed simulation mesh.

## The check priority order

Run cheap, decisive checks first; later checks assume earlier ones passed.

1. **Duplicate/coincident vertices** — merge within eps before topology checks, or edge counts lie.
2. **Degenerate triangles** — zero/near-zero area (collinear vertices, or an edge < eps). Remove/flag before normal computation.
3. **Manifoldness** — every edge shared by exactly two faces. Non-manifold edges (1 or ≥3 faces) break most algorithms.
4. **Watertightness** — closed surface, no boundary edges (every edge has 2 faces AND they form closed loops). Required for volume/inside-outside/printing.
5. **Consistent winding / normals** — all faces oriented consistently (outward). Detect flipped facets.
6. **Self-intersection** — no two non-adjacent triangles intersect. Expensive; do after the above.
7. **Holes** — boundary loops in a surface meant to be closed.
8. **Triangle quality** — aspect ratio, min angle, skewness (matters for FEA accuracy, less for printing).

## Step-by-step workflow

1. State units (STL/OBJ have none — assume and log) and the eps used for vertex merging.
2. Build the half-edge / edge-adjacency structure after vertex merge.
3. Run checks in priority order; stop early only if a check is a hard precondition for the next.
4. For each issue, report **count, locations (triangle/vertex indices or coordinates), and severity**.
5. Recommend repair only with its risk noted (repair can change geometry — see mesh-repair risks).

## Common mistakes to catch

- **Checking watertightness before merging duplicate vertices** — coincident-but-distinct vertices create phantom boundary edges; the mesh is actually closed but reports open (or vice versa).
- **Computing normals on degenerate triangles** → NaN normals that poison shading and inside/outside tests.
- **Trusting per-facet normals from the file** (STL stores a normal per facet that exporters often get wrong or leave zero) — recompute from winding.
- **Equating "renders solid" with watertight.** Backface culling hides flipped faces.
- **Volume/centroid from a non-watertight or non-manifold mesh** reported as exact.
- **eps too large** in vertex merge → collapses real thin features; too small → fails to weld seams.
- **Self-intersection check skipped** before boolean/printing → slicer artifacts or boolean failure.

## Output format

```
Mesh QA Report
Units (assumed): __   Vertex-merge eps: __
[CRIT] Non-manifold edges: N  (edge indices / coords: …)
[CRIT] Open/boundary edges: N (loops: …)  -> not watertight
[WARN] Degenerate triangles: N (indices: …)
[WARN] Flipped faces: N (indices: …)
[INFO] Duplicate vertices merged: N
[INFO] Self-intersections: N pairs
[INFO] Worst aspect ratio: R (triangle idx)  Min angle: __°
Fit-for-purpose: printing=[Y/N], volume=[Y/N], FEA=[Y/N]
Repair suggestions (with risk): …
```

## Examples

**Example 1 — STL import pipeline review**
Input: "Review this STL loader that computes part volume."
Findings to flag: (1) no vertex welding before volume → divergence-theorem volume sums over duplicated/boundary edges incorrectly; (2) using file facet normals instead of recomputed winding; (3) no watertight check guarding the volume call; (4) assuming mm. Fix order: weld (eps from bbox), drop degenerates, verify manifold+watertight, recompute normals, then volume — and report volume as approximate with the chord-tolerance caveat.

**Example 2 — "printable?" check**
Input: "Is this mesh printable?" Output: deterministic answer requires watertight + manifold + no self-intersection + consistent outward normals + min feature ≥ printer resolution. Report each; do not assert "printable" from appearance.

## CAD-specific rules

- Merge coincident vertices (unit-aware eps) before any topology check.
- Recompute normals from winding; never trust stored STL facet normals.
- Volume/inside-outside requires watertight + manifold — gate the computation on it.
- Report issue *locations*, not just counts, so they're fixable and traceable (see cad-3d-ui-review).
- Distinguish "invalid" (non-manifold/open) from "low quality" (bad aspect ratio).

## Limitations / what this skill does NOT do

- It validates the mesh; it does not guarantee a repair preserves design intent — repairs (hole filling, remeshing) alter geometry and can mask real defects.
- Self-intersection detection is O(n²) without acceleration; on huge meshes use a BVH (see cad-performance-optimizer) and accept it's the costliest check.
- Mesh quality ≠ accuracy to the original B-Rep; a perfectly clean mesh can still be a coarse approximation (tessellation tolerance governs that).

See `mesh-checks.md` for algorithms, thresholds, and repair risk tables.
