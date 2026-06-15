# Mesh Checks — Algorithms, Thresholds, Repair Risks

Reference for `mesh-quality-review/SKILL.md`.

## Check catalog

| Check | Algorithm idea | Threshold / rule | Severity |
|---|---|---|---|
| Duplicate vertices | spatial hash / KD-tree within eps | eps = max(1e-9, 1e-7·bbox_diag) | merge first |
| Degenerate triangle | area = ½|(p1−p0)×(p2−p0)| | area < eps_area, or any edge < eps_len | remove/flag |
| Non-manifold edge | edge→incident-face count | count ≠ 2 | CRITICAL |
| Boundary edge (hole) | edge with exactly 1 face | none expected if closed | CRITICAL for closed parts |
| Watertight | 0 boundary edges + edges form closed loops + 1+ closed components | — | CRITICAL |
| Winding consistency | adjacent faces agree on shared-edge direction | propagate orientation by BFS over dual graph | WARN |
| Inverted normals | after consistent winding, majority outward via signed volume / ray test | flip whole shells if net volume < 0 | WARN |
| Self-intersection | BVH broad phase + triangle–triangle (Möller) narrow phase, skip edge-adjacent | any non-adjacent intersection | CRITICAL for print/boolean |
| Aspect ratio | circumradius/inradius (Shewchuk quality measure; equals 1 for equilateral, → ∞ for degenerate). Alternative: longest_edge / shortest_edge (simpler, less sensitive). These are different metrics — commit to one and state it. | flag circumradius/inradius > ~2 for FEA (solver-dependent; equilateral = 1; >10 is poor; >30 is near-degenerate) | INFO/WARN |
| Min angle / skew | smallest triangle angle | < ~10° poor for FEA | INFO |

## Watertight, precisely
A surface mesh is watertight when:
1. Every edge is shared by exactly 2 faces (manifold), AND
2. There are no boundary edges (no holes), AND
3. Each connected component forms a closed 2-manifold.

A mesh can be manifold but not watertight (a manifold sheet with a boundary), and non-manifold but appear closed. Check both edge counts and boundary loops.

## Recomputing normals
- Per-face: n = normalize((p1−p0)×(p2−p0)). Skip if degenerate.
- Consistent orientation: pick a seed face, BFS across shared edges flipping neighbors whose shared-edge direction disagrees.
- Global outward sense: compute signed volume via divergence theorem ( Σ (p0·(p1×p2))/6 ); if negative, flip all (mesh is inside-out). Valid only when watertight.

## Volume from a watertight mesh (divergence theorem)
```
V = (1/6) · Σ_triangles  p0 · (p1 × p2)
```
Sign depends on consistent outward winding; magnitude valid only if watertight+manifold. Carries the tessellation error of the source — report as approximate.

## Mesh repair risks (state these whenever recommending repair)
| Repair | What it does | Risk |
|---|---|---|
| Vertex welding | merges within eps | too-large eps collapses thin walls / real features |
| Hole filling | triangulates boundary loops | invents geometry; can bridge intended openings |
| Remeshing | regenerates topology | departs from original surface; changes measurements |
| Normal unification | flips for consistency | wrong if the mesh has genuine separate shells |
| Decimation | reduces triangle count | increases deviation from source surface |
| Boolean-based repair | union with itself | can fail on the very defects you're repairing |

Repair changes geometry. Always keep the original, record the operation + parameters, and re-run QA after repair. Never present a repaired mesh as the original measured part without noting the change.

## Library notes (accurate API shapes)
- **Trimesh (Python):** `mesh.is_watertight`, `mesh.is_winding_consistent`, `mesh.fill_holes()`, `mesh.merge_vertices()`, `mesh.remove_degenerate_faces()`, `mesh.volume` (valid only if watertight). `trimesh.repair.fix_normals(mesh)`.
- **Open3D:** `mesh.is_watertight()`, `mesh.is_edge_manifold()`, `mesh.is_vertex_manifold()`, `mesh.remove_duplicated_vertices()`, `mesh.remove_degenerate_triangles()`, `mesh.compute_triangle_normals()`.
- **CGAL:** `Polygon_mesh_processing::does_self_intersect`, `self_intersections`, degenerate edge/face predicates, AABB trees for spatial queries, and exact kernels when topology decisions must be robust. See `../computational-geometry/cgal-reference.md`.
