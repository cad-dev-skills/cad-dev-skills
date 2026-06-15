# Spatial Indexing & Performance Patterns

Reference for `cad-performance-optimizer/SKILL.md`.

## Broad-phase / narrow-phase pattern (the core idea)
Most O(n²) geometry problems become near-linear with two phases:
1. **Broad phase:** cheap bounding-volume overlap (AABB/BVH/R-tree) to produce a small candidate set.
2. **Narrow phase:** exact/expensive test only on candidates.
```
candidates = spatial_index.query_overlaps()      # ~O(n log n) total
for (a, b) in candidates:                          # k << n^2
    if exact_intersect(a, b): report(a, b)
```
The cull must be *conservative* (never drop a true positive). Verify against brute force.

## BVH (bounding volume hierarchy)
- Nodes hold AABBs; leaves hold triangles/primitives. Build top-down (median or SAH split) or bottom-up.
- Ray query, overlap query, and nearest-distance query all traverse in ~O(log n).
- **Refit vs rebuild:** after a rigid transform of the whole body, transform the query instead, or refit AABBs (cheap); after deformation, rebuild.
- Libraries: Trimesh uses an internal r-tree/`ProximityQuery`; Open3D has `RaycastingScene` (built on a BVH); CGAL `AABB_tree`; embree for high-performance ray/overlap.

## KD-tree
- Best for point-cloud nearest-neighbor / radius search. `scipy.spatial.cKDTree`, Open3D `KDTreeFlann`, nanoflann (C++).
- Degrades as dimensionality rises; for 3D points it's excellent.
- Build once for a static cloud; rebuild if points change.

## R-tree
- Indexes arbitrary AABBs; great for large assemblies (index each part's box) and disk-backed/GIS-scale data. `rtree` (libspatialindex) in Python.
- Insert/bulk-load all part boxes once; query candidate overlapping parts in ~O(log n).

## Uniform grid / spatial hash
- Bucket primitives by cell. O(1) average insert/query when density is uniform. Cell size ≈ average primitive size.
- Fails (degenerates to scanning a full bucket) under highly non-uniform density — use a tree there.

## Memory tactics for large models
- **Lazy loading:** load metadata + AABBs first; load full tessellation/B-Rep on demand.
- **Streaming/chunking:** process triangles/parts in batches; don't materialize everything.
- **Compact buffers:** indexed vertices (share vertices across faces); float32 for display/storage buffers; **keep float64 for the math that decides verdicts**.
- **Drop intermediates:** free per-stage temporaries; avoid keeping both source and derived in RAM.
- **Out-of-core / mmap:** memory-map huge files; let the OS page.

## Parallelization
- Per-triangle / per-part checks are embarrassingly parallel (threads, multiprocessing, GPU).
- **Determinism:** the *verdict* must not depend on thread scheduling. Use:
  - associative, order-independent reductions, or
  - collect per-thread results then merge in a fixed order, or
  - exact/integer arithmetic for the decisive comparison.
- Beware false sharing and GIL (Python: use processes or native extensions for CPU-bound geometry).

## Complexity cheat sheet
| Problem | Naive | With index |
|---|---|---|
| All-pairs interference | O(n²) | ~O(n log n + k) |
| Nearest neighbor (points) | O(n) per query | ~O(log n) per query |
| Ray vs mesh | O(n) per ray | ~O(log n) per ray |
| Mesh–mesh min distance | O(n·m) | ~O((n+m) log) |
| Duplicate vertex merge | O(n²) | O(n) with hash/grid |

## Validation discipline
After any optimization, run the accelerated path and a brute-force reference on the same fixtures (including degenerate cases). If verdicts differ on any fixture, the optimization is wrong — revert or fix. Speed never justifies a changed engineering answer.
