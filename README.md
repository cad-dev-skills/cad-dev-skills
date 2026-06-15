# cad-dev-skills

**AI plans. Kernels verify.**

> For engineers building geometry kernels, CAD validators, CAM pipelines, and DFM automation tools — not for CAD operators.

Agent skills that make AI assistants stop guessing about CAD and instead scaffold unit/tolerance-aware validators whose verdicts come from deterministic geometry engines.

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Skills](https://img.shields.io/badge/skills-15-blue)
![Version](https://img.shields.io/badge/version-v0.1.1-orange)
[![CI](https://github.com/cad-dev-skills/cad-dev-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/cad-dev-skills/cad-dev-skills/actions/workflows/ci.yml)
![Agents](https://img.shields.io/badge/agents-Claude%20%7C%20Copilot%20%7C%20Cursor%20%7C%20Codex-blue)

<!-- Add docs/assets/demo.gif once available: a dirty STEP diagnosed in one command -->
<!-- ![demo](docs/assets/demo.gif) -->

---

## Why this repo exists

Generic AI assistants are confidently wrong about CAD. They compare floats with `==`,
assume an STL has units, compute volume on a mesh that isn't watertight, treat a
tessellation as if it were an exact solid, invent a "minimum wall thickness" with no
material or tolerance, and declare a part "manufacturable" from a render. In CAD that
isn't a typo — it's a scrapped mold, a crashed assembly, a part that doesn't fit.

These skills encode the opposite discipline. They make Claude reason like someone who
has shipped a geometry kernel: representation-aware, unit-explicit, tolerance-explicit,
robust to degenerate input, and honest about what a check can't catch.

## Design principle

> **AI can plan, explain, and generate code, but deterministic geometry engines must
> verify engineering truth.**

The AI's job is to design checks, explain failures, scaffold validators, and reason about
edge cases. The verdict — watertight? in tolerance? interfering? — comes from
deterministic code that is reproducible, located, and testable. Every skill in this pack
holds that line.

## Try it on your code (Claude Code)

```bash
# 1. Install the skills into your project
npx github:cad-dev-skills/cad-dev-skills install --agent claude --scope project

# 2. Open your geometry code file in Claude Code

# 3. Run the review skill on it
/cad-code-review Review this function for float-equality and unit bugs

# 4. Get structured, CAD-aware findings:
# [CRITICAL] validator.py:12 — float == on geometry value
#   Why (CAD): float distances are never bit-exact; a 1.0000000001 mm wall silently fails
#   Fix: min_t >= min_mm - tol_mm  (explicit tolerance, inclusive boundary, mm)
```

See [`docs/prompt-examples.md`](docs/prompt-examples.md) for copy-paste prompts for every skill.

## Try it now (zero external dependencies)

Clone and run — no OpenCASCADE, no CGAL, no pip installs beyond pytest:

```bash
git clone https://github.com/cad-dev-skills/cad-dev-skills.git
cd cad-dev-skills
pip install pytest
python -B -m pytest -v
```

Or run the unit-trap demo that shows the 16387× volume bug and its fix:

```bash
python examples/runnable/python/unit_trap/unit_trap_demo.py
```

```
Unit-trap demo: 1-inch cube, volume measured without conversion
  Wrong volume (no conversion):   1.000000 mm^3
  Expected volume (1 in^3):       16387.064000 mm^3
  Ratio expected/wrong:           16387.06x  (= 25.4^3)

After applying the 25.4x conversion at import:
  Correct volume:   16387.064000 mm^3
  Matches expected: True
```

## What a skill actually changes — three real AI outputs

| Task | Without skill | With skill |
|---|---|---|
| Wall-thickness validator | `min_t == min_thickness` — float equality, no units, no precondition, bare bool | Typed result, gated on watertight, unit-explicit, worst-point located, limitations stated |
| STEP import + volume | `ReadFile → VolumeProperties` with no validity gate — returns 0 silently on open shells | read → check → sew → re-check → volume; errors on invalid; units logged |
| Position tolerance check | `abs(dx) <= t/2 and abs(dy) <= t/2` — square zone, wrong by up to 41% at diagonal corners | `√(dx²+dy²) ≤ t/2` — cylindrical zone, datum-frame note, MMC bonus hook |

Full before/after with annotated bug lists: [`examples/ai-output-comparison/`](examples/ai-output-comparison/)

---

## Before / after — what a skill changes

**A float-equality wall-thickness check:**

```python
# BEFORE — wrong in four ways
def check_wall_thickness(mesh, min_thickness=1.0):
    ...
    return min_t == min_thickness          # float ==, no units, no precondition, bare bool
```
```python
# AFTER — deterministic, unit-explicit, gated, traceable
def check_wall_thickness(mesh, *, min_mm, tol_mm=0.01):
    if not (mesh.is_watertight and mesh.is_winding_consistent):
        raise PreconditionError("mesh must be watertight and consistently wound")
    ...
    ok = min_t >= min_mm - tol_mm          # tolerance + explicit inclusivity, mm
    return ValidationResult(verdict="pass" if ok else "fail",
                            measured_value=min_t, threshold=min_mm, units="mm",
                            locations=[worst_point],
                            limitations="sampled; thin spots between samples may be missed")
```

**A STEP that imports with zero volume** turns out to be an unsewn face set, not a solid —
the fix is *sew → heal → validate → then measure*, not faking a number. See
[`examples/file-format-debug-example.md`](examples/file-format-debug-example.md).

## What these skills prevent

- **Wrong geometry assumptions** — mesh treated as B-Rep and vice versa.
- **Float bugs** — `==` on geometry, tolerances with no units or scale.
- **Unit mismatch** — the 25.4× / 1000× class that cubes into volume (×16387).
- **STL-vs-STEP confusion** — visualization-grade data used where exact geometry is required.
- **Missing tolerance rules** — position checked as a square box instead of a Ø cylinder; spec confused with tessellation error.
- **Invalid-mesh gaps** — volume/inside-outside on non-watertight or non-manifold meshes.
- **Overtrusting visuals** — "it looks closed/thick/fine" mistaken for validation.
- **Hallucinated validation** — prose asserting pass/fail instead of a deterministic check.

## Install

These are Agent Skills: folders with a `SKILL.md` plus optional references/scripts.
They can be installed for Claude Code, OpenAI Codex, GitHub Copilot, Cursor, or
the shared `.agents/skills` convention.

### npx install

Install directly from GitHub:

```bash
npx github:cad-dev-skills/cad-dev-skills install --agent all --scope user
```

After the package is published to npm:

```bash
# install for all supported local agents at user scope
npx cad-dev-skills install --agent all --scope user

# install into the current project
npx cad-dev-skills install --agent all --scope project

# install only one host
npx cad-dev-skills install --agent claude --scope project
npx cad-dev-skills install --agent copilot --scope project
npx cad-dev-skills install --agent cursor --scope project
npx cad-dev-skills install --agent codex --scope user
```

Installer targets:

| Agent | Project scope | User scope |
|---|---|---|
| Claude Code | `.claude/skills` | `~/.claude/skills` |
| OpenAI Codex | `.agents/skills` | `${CODEX_HOME}/skills` or `~/.codex/skills` |
| GitHub Copilot | `.github/skills` | `~/.copilot/skills` |
| Cursor | `.cursor/skills` | `~/.cursor/skills` |
| Shared Agent Skills | `.agents/skills` | `~/.agents/skills` |

Cursor also loads compatible skills from `.agents/skills`, `.claude/skills`,
`.codex/skills`, `~/.agents/skills`, `~/.claude/skills`, and `~/.codex/skills`;
the installer uses `.cursor/skills` when you request `--agent cursor`.

Useful options:

```bash
npx cad-dev-skills list
npx cad-dev-skills install --dry-run
npx cad-dev-skills install --agent claude,cursor,copilot --scope project --force
```

### GitHub Copilot CLI

GitHub Copilot supports agent skills through GitHub CLI. Note: `gh skill` is a public-preview feature — verify it is available in your version of `gh` before relying on it (`gh skill --help`). As of GitHub CLI 2.89.0 this command is not yet generally available.

```bash
gh skill install cad-dev-skills/cad-dev-skills cad-code-review --scope user
gh skill install cad-dev-skills/cad-dev-skills cad-code-review --agent claude-code --scope user
```

Run `gh skill install cad-dev-skills/cad-dev-skills` for an interactive picker when the command becomes available.

### Manual install

```bash
git clone https://github.com/cad-dev-skills/cad-dev-skills.git

# Claude Code
cp -r cad-dev-skills/skills/* your-project/.claude/skills/
# GitHub Copilot
cp -r cad-dev-skills/skills/* your-project/.github/skills/
# Cursor
cp -r cad-dev-skills/skills/* your-project/.cursor/skills/
# Codex / shared
cp -r cad-dev-skills/skills/* your-project/.agents/skills/
```

Note: `.claude/skills/` (and the other host paths) do not exist in the cloned repo — `skills/` is the source. The copy step creates the host-specific directory.

Skills work two ways: loaded from context (mention a mesh, STEP file, tolerance, etc.) and as explicit invocations — `/skill-name …` in Claude Code and Cursor; `@workspace /skill-name …` in GitHub Copilot Chat; natural-language prompt in Codex.

## The 15 skills

| Skill | What it does | Example command |
|---|---|---|
| `cad-domain-context` | Grounds the model in mesh vs B-Rep, units, tolerance, the validation mindset | `/cad-domain-context Set up context for this STEP pipeline.` |
| `computational-geometry` | Robust algorithms + degeneracy handling (rays, intersections, hulls, booleans, distance, collision) | `/computational-geometry Design a robust ray-casting point-in-solid check.` |
| `geometry-math` | Transforms, quaternions, normals, units; transform-chain debugging | `/geometry-math Explain the transform-chain bug in this assembly placement code.` |
| `mesh-quality-review` | Watertight/manifold/normals/degeneracy/self-intersection checks | `/mesh-quality-review Review this STL import pipeline.` |
| `brep-topology-review` | B-Rep validity, open shells, boolean-failure causes | `/brep-topology-review Why did this boolean subtract fail?` |
| `cad-file-interop` | Format capability + loss; unit-metadata traps | `/cad-file-interop My STEP imports with zero volume.` |
| `cad-code-review` | CAD-aware review (float `==`, units, mesh/B-Rep, perf) | `/cad-code-review Review this wall thickness validator.` |
| `cad-test-generator` | Boundary-tolerance, invalid-geometry, golden-file, perf tests + fixtures | `/cad-test-generator Generate regression tests for non-manifold mesh cases.` |
| `cad-validator-designer` | Deterministic validators (wall, draft, undercut, interference, clearance, …) | `/cad-validator-designer Design an undercut detection validator.` |
| `dfm-manufacturing-checks` | Molding / CNC / sheet-metal / 3D-print rules as geometric checks. Deep-dive files for all four processes. | `/dfm-manufacturing-checks Review this injection-molding feasibility rule set.` |
| `tolerance-gdt-review` | GD&T zones, datums, stack-up, measurement uncertainty | `/tolerance-gdt-review Check this position-tolerance evaluation.` |
| `cad-performance-optimizer` | Kill O(n²); BVH/KD-tree/R-tree; streaming; large assemblies | `/cad-performance-optimizer This interference check is O(n²).` |
| `cad-3d-ui-review` | Viewer issue→geometry traceability, section cuts, report export | `/cad-3d-ui-review Review this Three.js validation overlay.` |
| `cad-debugging-assistant` | Systematic geometry debugging (units/normals/transforms/interop) | `/cad-debugging-assistant My volume is 16387× too big.` |
| `cad-documentation-writer` | Engineering docs: assumptions, failure modes, schemas | `/cad-documentation-writer Document this wall-thickness validator.` |

Full index with "best for" notes: [`docs/skill-index.md`](docs/skill-index.md).

<details>
<summary><strong>Symptom → skill router</strong> — start here if you have an error and aren't sure which skill to use</summary>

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

</details>

**A generated STEP fixture** should still be validated by an independent tool:
CadQuery can create the fixture, FreeCAD can re-import/check it, and only then
should tests measure volume or topology. See
[`examples/cadquery-freecad-workflow-example.md`](examples/cadquery-freecad-workflow-example.md).

## Who it's for

- Engineers building **CAD/CAM/CAE tools, validators, or geometry pipelines**.
- Teams shipping **DFM / inspection / QA** automation who need checks they can defend.
- Anyone using an AI coding assistant (Claude Code, GitHub Copilot, Cursor, Codex) on **geometry code** who's tired of float-equality and unit bugs.

## Use cases

- Review geometry/validator code for the bugs generic review misses.
- Design deterministic validators (wall thickness, draft, undercut, interference, clearance).
- Validate STL/STEP imports before trusting volume, booleans, or measurements.
- Generate invalid-geometry and boundary-tolerance test suites.
- Kill O(n²) interference/distance checks on large assemblies.
- Build a validation viewer where every issue is one click from its geometry.

## Demo workflows

End-to-end skill chains in [`docs/example-workflows.md`](docs/example-workflows.md):
validate an incoming STEP for molding; debug a wrong STL volume; design+test+document an
undercut detector; fix an O(n²) interference check; build a QA validation viewer.

- [`examples/cadquery-freecad-workflow-example.md`](examples/cadquery-freecad-workflow-example.md) — generate STEP fixtures with CadQuery, re-import and independently validate with FreeCAD, then run volume/topology assertions against the result.

## Runnable Proof

```bash
python -B -m pytest -v
```

Current runnable suites (pure Python, no external C libraries):

- [`examples/runnable/python/mesh_validation`](examples/runnable/python/mesh_validation) — watertightness, manifoldness, winding, duplicate vertices, degenerate faces, volume preconditions. Uses [`fixtures/mesh`](fixtures/mesh).
- [`examples/runnable/python/brep_topology`](examples/runnable/python/brep_topology) — open shells, non-manifold edges, micro-edges, geometry gaps, orientation. Uses [`fixtures/brep`](fixtures/brep).
- [`examples/runnable/python/test_generation`](examples/runnable/python/test_generation) — runnable proof for the `cad-test-generator` skill: boundary-trio tests (at-threshold, just-above, just-below), invalid-geometry gate tests, and structured-result assertions.

Both suites return the typed `ValidatorResult` contract documented in
[`docs/validator-result-schema.md`](docs/validator-result-schema.md) and validated by
[`schemas/validator-result.schema.json`](schemas/validator-result.schema.json).

The unit-trap demo shows the 16387× volume bug end-to-end with no dependencies:

```bash
python examples/runnable/python/unit_trap/unit_trap_demo.py
```

## Examples

- [`examples/ai-output-comparison/`](examples/ai-output-comparison/) — side-by-side before/after showing what AI produces without these skills vs. with them, for wall-thickness validation, STEP import, and GD&T position check.

## Documentation

- [`docs/skill-index.md`](docs/skill-index.md) — all skills, best-for, example commands, and **symptom→skill router** (start here if you have an error and aren't sure which skill to use)
- [`docs/validation-checks-reference.md`](docs/validation-checks-reference.md) — full check catalog with algorithms, failure modes, and precondition gates
- [`docs/cad-glossary.md`](docs/cad-glossary.md) — domain terms
- [`docs/geometry-math-reference.md`](docs/geometry-math-reference.md) — formulas
- [`docs/file-format-reference.md`](docs/file-format-reference.md) — format capability + loss
- [`docs/validator-result-schema.md`](docs/validator-result-schema.md) — structured validator output contract
- [`schemas/validator-result.schema.json`](schemas/validator-result.schema.json) — machine-readable JSON Schema (draft-2020-12)
- [`docs/example-workflows.md`](docs/example-workflows.md) — multi-skill workflows
- [`docs/prompt-examples.md`](docs/prompt-examples.md) — copy-paste prompts

## Roadmap

**v0.2 (planned)**
- Kernel-specific reference files (OpenCascade, CGAL, CadQuery, and FreeCAD added; Parasolid / ACIS still planned).
- Real dirty STEP fixture and unit-trap STL committed to `fixtures/` for testing against real-world import failures.
- Benchmark workflows (brute force vs BVH/R-tree, reproducible wall-clock numbers).
- CadQuery programmatic B-Rep skill and Open3D / point-cloud skill.
- More worked examples per skill, with executable snippets.
- Optional packaged `.skill` bundles for one-step install.

Full detail: [ROADMAP.md](ROADMAP.md)

See [CHANGELOG.md](CHANGELOG.md) for released changes.

## Contributing

Contributions welcome — but credibility is the bar. Correct math, explicit units and
tolerances, real library APIs, honest limitations. Start with
[CONTRIBUTING.md](CONTRIBUTING.md). High-value adds: kernel-specific support,
OpenCascade/CGAL/Trimesh/Open3D/three.js examples, sample geometry fixtures, and
benchmark workflows.

## Maintainer

Built and maintained by [Siddhesh Parab](https://github.com/aiwithsiddhesh) · [LinkedIn](https://www.linkedin.com/in/parab-siddhesh/)

Issues, PRs, and domain-correctness fixes welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE).
