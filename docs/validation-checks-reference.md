# Validation Checks Reference

A cross-skill table of the deterministic checks this pack helps you build. "Algorithm idea" is a sketch — see `cad-validator-designer/validator-template.md` for detail and `cad-validator-designer/SKILL.md` for the contract every check must satisfy.

| Check | Input geometry | Algorithm idea | Common failure | Output |
|---|---|---|---|---|
| Watertightness | mesh | 0 boundary edges + closed manifold components | duplicate verts create phantom boundaries | bool + boundary-edge locations |
| Manifoldness | mesh | each edge incident to exactly 2 faces | counts wrong if verts unmerged | non-manifold edge list |
| Degenerate triangles | mesh | area = ½|(p1−p0)×(p2−p0)| < eps_area | tiny-but-nonzero slivers slip through | triangle indices |
| Normal consistency | mesh | BFS orient across shared edges; signed volume sign | mixed shells flipped independently | flipped-face list |
| Self-intersection | mesh | BVH broad-phase + triangle–triangle (Möller) | O(n²) without BVH; adjacent-face false hits | intersecting pairs |
| Volume / mass | watertight mesh / valid solid | divergence theorem Σ p0·(p1×p2)/6 (mesh) | non-watertight → meaningless | scalar + units + caveat |
| Point-in-solid | watertight mesh / B-Rep | ray-parity (watertight test) or winding number | edge/vertex hits double-counted | inside/on/outside |
| B-Rep validity | B-Rep | topology graph + geometry-on-topology within tol | open shells, micro-gaps after import | valid/open/invalid + ids |
| Boolean readiness | B-Rep ×2 | validate each body; detect coplanar/tangent/tol mismatch | booleans don't repair invalid input | ready + blocking issues |
| Wall thickness | watertight mesh / B-Rep | inward ray cast / inscribed-sphere / opposite faces | sampling misses local thin spots | min value + worst point |
| Draft angle | B-Rep (or mesh, approx) | angle(face normal, pull dir) | curved faces vary across face | per-face/region angle |
| Undercut | B-Rep | normal opposes pull dir + occluded along it | wrong/absent pull direction | undercut face list |
| Rib DFM (molding) | B-Rep preferred | classify thin web features; measure web thickness, height, sidewall draft, root radius, spacing, and base thickening | feature recognition confuses ribs/walls/gussets; thresholds invented | rib IDs + measured ratios/locations |
| Boss DFM (molding) | B-Rep preferred | detect cylindrical stand-offs; measure OD/ID, wall ratio, cored hole, height, root fillet, support ribs, and base thickening | structural screw/insert needs are outside geometry-only DFM | boss IDs + measured ratios/locations |
| Shutoff DFM (molding) | B-Rep | identify mold-half closing faces; measure shutoff angle, land width, knife-edge risk, and mold-half accessibility | missing parting assumption; tool steel strength not modeled | shutoff faces + angle/land verdict |
| Sink-risk DFM (molding) | valid solid / watertight mesh approx | wall-thickness heat map + thick clusters at rib/boss bases and abrupt transitions | geometry-only risk is mistaken for mold-flow prediction | risk regions + local thickness ratios |
| Parting-line consistency (molding) | B-Rep | verify supplied parting line/surface, side assignment, draft signs, tangent regions, and unclassified undercuts | validator chooses tooling intent instead of checking assumptions | ambiguous faces + assumption report |
| Interference | 2 bodies | BVH broad-phase + exact narrow-phase | AABB false positives; touching≠clash | clash/contact/clear + region |
| Clearance | 2 bodies | BVH-accelerated min distance | closest-point misses edge/vertex regions | min gap + the two points |
| Collision (motion) | body + path | swept volume / fine discrete steps | coarse steps tunnel thin parts | first-contact step + location |
| Hole detection | B-Rep / mesh | cylindrical-face recognition / boundary loops | blind vs through; chamfer confusion | holes + radius/depth/type |
| Section analysis | solid + plane | plane–solid intersection → 2D profile | plane exactly on a face/edge | profile + area/min-wall |
| Measurement | B-Rep (exact) / mesh (approx) | exact entity distance/angle/radius | mesh value carries tessellation error | value + units + error band |
| Position (GD&T) | feature + datums | √(dx²+dy²) ≤ t/2 (cylindrical zone) + MMC bonus | square zone instead of cylinder | within-zone? + deviation |
| Flatness (GD&T) | surface points | min gap of two parallel enclosing planes | confused with tessellation error | gap vs tol |
| Min feature / DFM | per process | geometric measure vs process threshold | threshold invented, not from spec | per-rule measured vs threshold |

## Universal output contract
Every check returns: `verdict`, `measured_value`, `threshold`, `units`, `locations[]`, `params_used`, and (recommended) `limitations`. Verdicts come from the deterministic check — never from prose. Counts are integers (compare exactly); measurements are floats (compare with tolerance).

Canonical schema: [`docs/validator-result-schema.md`](validator-result-schema.md) and [`schemas/validator-result.schema.json`](../schemas/validator-result.schema.json).

## Precondition gates (enforce before computing)
- Volume / point-in-solid / boolean → **watertight + manifold** (mesh) or **valid solid** (B-Rep).
- Exact measurement → **exact geometry** (B-Rep); on mesh, report the tessellation error band.
- Draft / undercut / overhang → a **direction** (pull / parting / build) is required input.
- Injection-molding DFM → **material/spec thresholds, valid units, pull direction, and parting-line/core-cavity assumptions** are required before draft, shutoff, undercut, rib/boss, and sink-risk verdicts.
