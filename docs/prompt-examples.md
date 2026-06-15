# Prompt Examples

Copy-paste prompts that reliably trigger the right skill. Skills are also picked up from context automatically, but explicit invocation is clearest. Each prompt assumes you'll paste or reference your code/model.

## Host invocation syntax

| Host | Format | Example |
|---|---|---|
| Claude Code | `/skill-name prompt` | `/cad-code-review Review this validator.` |
| GitHub Copilot Chat | `@workspace /skill-name prompt` | `@workspace /cad-code-review Review this validator.` |
| Cursor | `/skill-name prompt` | `/cad-code-review Review this validator.` |
| Codex | Natural language | `Use cad-code-review to review this validator.` |

## Domain context
- `/cad-domain-context Set up context for this STEP import pipeline.`
- `/cad-domain-context What representation does this .obj file give me?`
- `/cad-domain-context Clarify units and tolerances before we validate this geometry.`

## Code review
- `/cad-code-review Review this wall thickness validator.`
- `/cad-code-review Audit this mesh loader for float-equality and unit bugs.`
- `/cad-code-review Is this point-in-solid test robust to degenerate input?`

## Computational geometry
- `/computational-geometry Design a robust ray-casting point-in-solid check.`
- `/computational-geometry My convex hull flips on near-collinear points — fix it.`
- `/computational-geometry Closest-point-on-triangle gives wrong distances near edges.`

## Geometry math
- `/geometry-math Explain the transform-chain bug in this assembly placement code.`
- `/geometry-math Normals invert after non-uniform scaling — why?`
- `/geometry-math My quaternion-to-matrix conversion adds shear.`

## Mesh
- `/mesh-quality-review Review this STL import pipeline.`
- `/mesh-quality-review Is this mesh watertight and printable?`
- `/mesh-quality-review Why is my computed volume negative?`

## B-Rep
- `/brep-topology-review Why did this boolean subtract fail?`
- `/brep-topology-review My STEP imports with zero volume.`
- `/brep-topology-review Validate this solid before I mesh it.`

## File interop
- `/cad-file-interop We got an STL but need to CAM it — what are my options?`
- `/cad-file-interop My glTF imports 1000× too small.`
- `/cad-file-interop What's lost converting STEP AP242 to STL?`

## Tests
- `/cad-test-generator Generate regression tests for non-manifold mesh cases.`
- `/cad-test-generator Boundary-tolerance tests for a 1.0 mm min-wall check.`
- `/cad-test-generator Make fixtures for open shells and degenerate triangles.`

## Validators
- `/cad-validator-designer Design an undercut detection validator.`
- `/cad-validator-designer Build a deterministic clearance check between two parts.`
- `/cad-validator-designer Wall-thickness validator for a watertight mesh.`

## DFM
- `/dfm-manufacturing-checks Review this injection-molding feasibility rule set.`
- `/dfm-manufacturing-checks Audit injection-molding checks for ribs, bosses, shutoffs, sink risk, and parting-line assumptions.`
- `/dfm-manufacturing-checks Check CNC tool access, pocket L/D, and internal corner radii for this aluminium part.`
- `/dfm-manufacturing-checks Audit this sheet-metal design for bend radius, flange length, hole-to-bend distance, and missing bend reliefs.`
- `/dfm-manufacturing-checks Flag FDM overhangs above 45°, unsupported bridge spans, and trapped resin voids.`
- `/dfm-manufacturing-checks SLS powder-trap check — find enclosed voids with no drain path.`

## GD&T
- `/tolerance-gdt-review Check this position-tolerance evaluation.`
- `/tolerance-gdt-review Is my flatness check conflating tessellation error with the spec?`
- `/tolerance-gdt-review Worst-case vs RSS for this 4-part stack-up.`

## Performance
- `/cad-performance-optimizer This interference check is O(n²) — fix it.`
- `/cad-performance-optimizer We OOM loading a large assembly.`
- `/cad-performance-optimizer Speed up nearest-surface queries on a big mesh.`

## 3D UI
- `/cad-3d-ui-review Review this Three.js validation overlay.`
- `/cad-3d-ui-review Design issue→geometry traceability for our viewer.`
- `/cad-3d-ui-review Add a section-analysis view with measurements.`

## Debugging
- `/cad-debugging-assistant My volume is 16387× too big.`
- `/cad-debugging-assistant Boolean returns the original body unchanged.`
- `/cad-debugging-assistant Parts misplaced after assembly transform.`

## Documentation
- `/cad-documentation-writer Document this wall-thickness validator.`
- `/cad-documentation-writer Write the report-schema docs for our validation output.`
- `/cad-documentation-writer Explain our geometry fixtures and what each proves.`

## Tips
- Lead with the symptom and paste the code/model — the skills are built to start from real artifacts.
- State units and tolerances if you know them; if you don't, the skill will ask or flag the gap.
- Chain skills (see `example-workflows.md`) for end-to-end tasks.
