# Example Workflows

End-to-end sequences chaining multiple skills on realistic tasks. Each shows the order, what each skill contributes, and where the deterministic engine owns the verdict.

## Workflow 1 — "Validate an incoming STEP part for molding"
1. **cad-domain-context** — confirm representation (B-Rep), units (from STEP header), tolerances in play.
2. **cad-file-interop** — import, then sew/heal; check bbox size for unit sanity; confirm it's a closed solid, not an open shell.
3. **brep-topology-review** — validate topology + geometry-on-topology; flag micro-edges/sliver faces that would break booleans or meshing.
4. **dfm-manufacturing-checks** — with material, nominal wall, pull direction, and parting-line assumptions supplied by the user, map molding rules (draft, wall thickness/uniformity, ribs, bosses, shutoffs, undercuts, sink risk, parting-line consistency) to checks.
5. **cad-validator-designer** — design/run the deterministic draft, wall, rib/boss proportion, shutoff, undercut, and sink-risk validators; emit measured values + locations.
6. **cad-3d-ui-review** (optional) — surface failures in a viewer, each clickable to its face.
Outcome: a structured report of measured vs threshold per rule. No prose ever says "manufacturable" — the checks do, against the user's real thresholds.

## Workflow 2 — "Our STL volume is wrong"
1. **cad-debugging-assistant** — metadata probe: bbox size (unit check), watertight flag, winding consistency, signed volume.
2. If bbox is 25.4× off → **cad-file-interop** + **geometry-math** — it's a unit bug (STL has no units); convert once at import, log the factor.
3. If not watertight → **mesh-quality-review** — merge duplicate vertices first, then re-check manifold/watertight; volume is only valid once watertight.
4. **cad-code-review** — ensure the volume function gates on `is_watertight` and doesn't use float `==`.
5. **cad-test-generator** — add a regression test: `inch_cube` (unit trap) and `open_cube` (precondition) fixtures.
Outcome: root cause identified (units or watertightness), fixed at the cause, locked with a test.

## Workflow 3 — "Design and ship an undercut detector"
1. **cad-validator-designer** — define the question (faces inaccessible along pull dir d), algorithm (n·d < −sin(θ_tol) + occlusion), output schema, failure modes.
2. **computational-geometry** — make the occlusion ray test robust (watertight ray–triangle / B-Rep face classification), handle tangency degeneracy.
3. **cad-performance-optimizer** — BVH for the occlusion queries so it's not O(n²) on big parts.
4. **cad-test-generator** — boundary trio around θ_tol; fixtures with a known undercut and a known draft-positive face; an invalid-geometry case.
5. **cad-documentation-writer** — document units, the required pull direction, false-positive modes near parting-line tangency.
Outcome: a deterministic, tested, documented validator with honest limits.

## Workflow 4 — "Interference check times out on a 5,000-part assembly"
1. **cad-performance-optimizer** — profile; confirm O(n²) all-pairs; add R-tree broad-phase over part AABBs, BVH narrow-phase per candidate pair.
2. **computational-geometry** — ensure narrow-phase distinguishes touching vs penetrating (don't report mounting contact as a clash).
3. **cad-code-review** — verify the index is built once and rebuilt on transform, float64 kept for decisive distance math.
4. **cad-test-generator** — perf test with a time budget; correctness test that accelerated results match brute force on a small assembly.
Outcome: near-linear runtime, verdicts unchanged and cross-checked.

## Workflow 5 — "Build a validation viewer for the QA team"
1. **cad-3d-ui-review** — design issue→geometry traceability, verdict-driven coloring, section/measurement tools, report export.
2. **cad-validator-designer** — ensure every validator emits entity IDs/coordinates so the UI can link to them.
3. **cad-performance-optimizer** — LOD/instancing/culling for large assemblies; highlight via material/selection, not re-render.
4. **cad-documentation-writer** — document the report schema the export produces.
Outcome: a viewer where every reported issue is one click from its geometry, and color reflects only the deterministic verdict.

## Workflow 6 — "Generate a STEP fixture and validate it independently"
1. **cad-test-generator** — define the fixture contract: units, expected solids, topology counts, and invalid/dirty variants.
2. **cad-file-interop** — use CadQuery to generate the valid fixture, export STEP with explicit units, and validate the round-trip in FreeCAD.
3. **brep-topology-review** — classify validation failures: open shell, invalid solid, too many solids, or boolean/tolerance issue.
4. **cad-documentation-writer** — document source tool, validation tool, units, tolerance, counts, and known limitations.
Outcome: a fixture pipeline where generation and validation are separated, so downstream validators are not trusting their own exporter.
