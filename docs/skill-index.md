# Skill Index

The 15 skills in this pack, what each is for, and an example invocation. All skills work as explicit invocations (slash commands in Claude Code, `@workspace /skill` in Copilot, prompt-prefixed in Cursor/Codex) and as context hints when you describe a geometry problem.

| Skill | Use case | Best for | Example command |
|---|---|---|---|
| `cad-domain-context` | Ground the model in mesh vs B-Rep, units, tolerance, deterministic-validation mindset | Starting any CAD task; shared vocabulary | `/cad-domain-context Set up context for reviewing this STEP pipeline.` |
| `computational-geometry` | Robust geometry algorithms + degeneracy handling | Ray casting, intersections, hulls, booleans, distance/collision | `/computational-geometry Design a robust ray-casting point-in-solid check.` |
| `geometry-math` | Vectors, transforms, quaternions, normals, units | Transform-chain bugs, normal/placement errors | `/geometry-math Explain the transform-chain bug in this assembly placement code.` |
| `mesh-quality-review` | Validate triangle meshes | STL/OBJ/3MF import, watertight/manifold checks, printing/FEA prep | `/mesh-quality-review Review this STL import pipeline.` |
| `brep-topology-review` | Validate exact B-Rep solids/surfaces | STEP/IGES validity, boolean failures, invalid solids | `/brep-topology-review Why did this boolean subtract fail?` |
| `cad-file-interop` | Format conversion & loss reasoning | STEP/IGES/STL/glTF import-export, unit metadata | `/cad-file-interop My STEP imports with zero volume — diagnose.` |
| `cad-code-review` | CAD-aware code review | Float-equality, units, mesh/B-Rep confusion, perf | `/cad-code-review Review this wall thickness validator.` |
| `cad-test-generator` | Generate tests + fixtures | Boundary-tolerance, invalid-geometry, golden-file, perf tests | `/cad-test-generator Generate regression tests for non-manifold mesh cases.` |
| `cad-validator-designer` | Design deterministic validators | Wall thickness, draft, undercut, interference, clearance | `/cad-validator-designer Design an undercut detection validator.` |
| `dfm-manufacturing-checks` | Design-for-manufacturing checks | Molding, CNC, sheet metal, 3D printing rules | `/dfm-manufacturing-checks Review this injection-molding feasibility rule set.` |
| `tolerance-gdt-review` | Tolerance & GD&T logic review | Position/flatness/runout zones, datums, stack-up | `/tolerance-gdt-review Check this position-tolerance evaluation.` |
| `cad-performance-optimizer` | Speed/memory for large geometry | Killing O(n²), BVH/KD-tree/R-tree, streaming | `/cad-performance-optimizer This interference check is O(n²) — fix it.` |
| `cad-3d-ui-review` | 3D viewer & validation UI | Issue overlays, section cuts, traceability | `/cad-3d-ui-review Review this Three.js validation overlay.` |
| `cad-debugging-assistant` | Systematic geometry debugging | Wrong volume, failed boolean, flipped normals | `/cad-debugging-assistant My volume is 16387× too big.` |
| `cad-documentation-writer` | Engineering docs | Validator docs, assumptions, failure modes, schemas | `/cad-documentation-writer Document this wall-thickness validator.` |

## Symptom → skill router

Use this table when you have a specific error or symptom and aren't sure which skill to reach for first.

| Symptom | Start here |
|---|---|
| Volume is 0, negative, or `nan` after import | `cad-file-interop` → `brep-topology-review` (open shell / unsewn faces) |
| Volume is ~16 387× or ~1000× wrong | `cad-debugging-assistant` (unit scale: mm↔in cubed = ×16 387; m↔mm cubed = ×10⁹) |
| Boolean (union/subtract/intersect) returns the original body or raises an exception | `brep-topology-review` (decision tree: coplanar faces, tolerance mismatch, invalid input) |
| STEP/IGES imports as a shell or face set, not a solid | `cad-file-interop` → `brep-topology-review` (run sew/heal; check boundary edges) |
| `==` on a float geometry value producing wrong pass/fail | `cad-code-review` → `cad-validator-designer` (tolerance-based comparison) |
| Position tolerance evaluated as a square box instead of a Ø cylinder | `tolerance-gdt-review` (cylindrical tolerance zone, not box) |
| Interference check is O(n²) and too slow on large assemblies | `cad-performance-optimizer` (BVH broad phase → narrow phase) |
| Mesh volume is wrong or negative on a "closed" mesh | `mesh-quality-review` (watertight + consistent winding precondition check) |
| STL loaded but injection-molding wall-thickness check fails strangely | `mesh-quality-review` (tessellation error) → `dfm-manufacturing-checks` |
| "It looks fine in the viewer" but validation says fail | `cad-3d-ui-review` + `cad-debugging-assistant` (visual state ≠ geometric validity) |
| Normals are flipped or inconsistent after import | `mesh-quality-review` → `cad-debugging-assistant` |
| Transforms look wrong in assembly (wrong position/orientation) | `geometry-math` (transform-chain debugging, handedness, pre/post-multiply) |
| Need tests for edge cases in a new geometry check | `cad-test-generator` |

## Suggested pairings
- **Import → validate:** `cad-file-interop` → `mesh-quality-review` or `brep-topology-review`.
- **Design a check → test it → document it:** `cad-validator-designer` → `cad-test-generator` → `cad-documentation-writer`.
- **Slow check:** `cad-code-review` → `cad-performance-optimizer`.
- **Manufacturing review:** `dfm-manufacturing-checks` + `tolerance-gdt-review` (thresholds) + `cad-validator-designer` (geometry).
- **Anything geometric:** start with `cad-domain-context`.
