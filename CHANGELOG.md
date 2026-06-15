# Changelog

All notable changes to this project are documented here. Format based on
[Keep a Changelog](https://keepachangelog.com/); this project aims to follow
[Semantic Versioning](https://semver.org/).

## [0.1.0] — 2026-06-14

Initial release. 15 CAD-domain Agent Skills built on one principle:
**AI can plan, explain, and generate code, but deterministic geometry engines
must verify engineering truth.**

### Added
- **Skills (15):** `cad-domain-context`, `computational-geometry`, `geometry-math`,
  `mesh-quality-review`, `brep-topology-review`, `cad-file-interop`, `cad-code-review`,
  `cad-test-generator`, `cad-validator-designer`, `dfm-manufacturing-checks`,
  `tolerance-gdt-review`, `cad-performance-optimizer`, `cad-3d-ui-review`,
  `cad-debugging-assistant`, `cad-documentation-writer`. Each includes a SKILL.md
  and one or more supporting reference files.
- **Docs:** skill index, CAD glossary, geometry-math reference, file-format reference,
  validation-checks reference, example workflows, prompt examples.
- **Examples:** before/after walkthroughs for code review, mesh validation, DFM,
  geometry test generation, and file-format debugging.
- Project files: README, LICENSE (MIT), CONTRIBUTING, this changelog.

### Conventions established
- Every SKILL.md: When to use → Step-by-step workflow → Common mistakes →
  Output format → Examples → CAD-specific rules → Limitations.
- No bare float comparisons; units and tolerances explicit everywhere.
- Validators must return structured, located, measured results and state their
  failure modes.

## [0.1.1] — 2026-06-15

### Added
- npm package metadata and a dependency-free `cad-dev-skills` CLI for `npx`
  installation into Claude Code, Codex, GitHub Copilot, Cursor, and shared Agent
  Skills directories.
- Canonical `skills/` source layout for multi-agent packaging.
- Phase 1 runnable mesh validation baseline: generated mesh fixtures, validator
  result schema, pure-Python mesh topology/volume example, and pytest coverage.
- B-Rep topology fixture baseline: generated valid and intentionally broken B-Rep
  fixtures plus runnable topology-contract tests.
- OpenCascade/pythonOCC reference material for STEP import validation, sewing,
  healing, `BRepCheck`, booleans, tolerances, and volume gates.
- CGAL reference material for exact predicates, Polygon Mesh Processing,
  AABB trees, self-intersection checks, Nef polyhedron booleans, and the
  exact-kernel vs float-measurement split.
- CadQuery / FreeCAD practical workflow material for fixture generation, STEP
  export/import, simple B-Rep validation, independent round-trip checking, and
  common OpenCascade workflow failure modes.
- Deeper injection-molding DFM guidance covering draft, wall thickness, ribs,
  bosses, shutoffs, undercuts, sink risk, and parting-line assumptions, with
  validation-catalog and example updates.
- Multi-agent compatibility: skills install into Claude Code, GitHub Copilot,
  Cursor, Codex, and shared `.agents/skills` paths via the `cad-dev-skills` CLI.

## [Unreleased]

### Added
- **DFM deep-dive files for CNC, sheet metal, and additive manufacturing:**
  `skills/dfm-manufacturing-checks/cnc-machining-checks.md`,
  `sheet-metal-checks.md`, and `additive-manufacturing-checks.md`. Each covers
  required inputs, a rule map with deterministic geometric checks, per-rule
  check details, an example result schema, and a review checklist. Matches
  the depth of the existing injection-molding deep-dive file.
- **AI output comparison examples** (`examples/ai-output-comparison/`): three
  side-by-side before/after files showing what AI produces without skills vs.
  with skills for wall-thickness validation, STEP import pipeline, and GD&T
  position tolerance check.
- **Release workflow** (`.github/workflows/release.yml`): tag-triggered npm
  publish with pre-publish version consistency, full test matrix, schema lint,
  and GitHub Release creation.
- **npm pack dry-run job** added to `ci.yml`: verifies that every discovered
  skill's `SKILL.md` is included in the npm package `files` list.
- **`SUPPORT.md`**: where to get help, issue label guide, and scope disclosure.
- **Symptom → skill router** embedded in README as a `<details>` block directly
  below the skills table — no file hop required for engineers with a production
  error.

### Fixed
- **CGAL reference AABB kernel annotation** (`cgal-reference.md`): added inline
  comment in the AABB tree code block clarifying that `Simple_cartesian<double>`
  is appropriate for broad-phase queries only; added a top-of-file note directing
  readers to use EPICK/EPECK for narrow-phase topology-changing decisions.
- **pythonOCC version pinning language** (`opencascade-pythonocc-reference.md`):
  replaced `"grounded in OCCT 8.0.0 and pythonOCC 7.4.0"` with a stable-since
  statement that does not imply a specific version to install against.
- **Aspect ratio formula disambiguation** (`mesh-quality-review/mesh-checks.md`):
  committed to `circumradius/inradius` (Shewchuk quality measure) as the primary
  definition with explicit thresholds; listed `longest_edge/shortest_edge` as a
  distinct alternative, with a note that they are not interchangeable.
- **DFM SKILL.md limitations section**: removed the statement that CNC/sheet-
  metal/additive "have rule tables only" — replaced with a pointer to the three
  new deep-dive files.
- **cad-test-generator SKILL.md**: added a "Runnable examples note" section
  explaining the intentional difference between the CI-verified pure-Python
  fixtures (`examples/runnable/`) and the Trimesh-based patterns in
  `test-patterns.md`.

### Changed
- **Validator schema v1.0** (`schemas/validator-result.schema.json`): added `schema_version` (const `"1.0"`),
  `validator_id`, `error` to the verdict enum (with required `error_detail` when used), `preconditions_ok`,
  `comparison` operator enum, `coordinate_frame`, `input_hash`, `units_by_field`. Tightened `location` to
  `additionalProperties: false` with a typed `kind` enum; added stable `code` field guidance to `issue`.
  `additionalProperties: false` on the root object. **This is a breaking change vs the v0.0 schema.**
- **B-Rep loop orientation** (`brep-topology-review/SKILL.md`, `brep-reference.md`): replaced imprecise
  global CCW/CW wording with a kernel- and surface-parameterization-relative statement.
- **AP242 description** (`brep-reference.md`): clarified that AP242 enables PMI/semantic exchange; native
  parametric feature-tree transfer is not reliably available — importers produce NURBS/tessellated geometry.
- **`validator-template.md`**: aligned `ValidationResult` dataclass and canonical JSON example with schema v1.0
  (`schema_version`, `validator_id`, `comparison`, `coordinate_frame`, `error_detail`). `"error"` is now
  the canonical precondition-failure verdict.
- **`doc-template.md`**: verdict enum now lists all five values with `error` explained.
- **README**: sharper brand line ("AI plans. Kernels verify."), one-sentence pitch in hero,
  version badge updated to v0.1.1, `gh skill` availability caveat added, install section restructured
  (GitHub-first, npm second), demo gif placeholder updated.
- **`package.json`**: description rewritten to the engineering pitch; version bumped to 0.1.1.

### Added
- **CI** (`.github/workflows/ci.yml`): five jobs — Python pytest matrix (3.10/3.11/3.12), Node CLI
  smoke tests (list + install dry-run), JSON Schema lint via ajv-cli, version consistency check
  (package.json ↔ CHANGELOG.md), and markdown link check on docs/.
- **Issue templates** (`.github/ISSUE_TEMPLATE/`): wrong-domain-knowledge, api-mismatch,
  new-skill-proposal, fixture-request, validator-schema-change.
- **PR template** (`.github/PULL_REQUEST_TEMPLATE.md`): domain-correctness, schema, runnable-proof,
  and docs/discovery checklists.
- **`SECURITY.md`**: install-scope disclosure, responsible-disclosure contact, 30-day patch SLA.
- **Symptom → skill router** (`docs/skill-index.md`): 13-row table mapping visible error symptoms
  (zero volume, 16 387× scale, failed boolean, unit trap, O(n²), etc.) to the correct first skill.

See the Roadmap section of the README for planned v0.2 work (kernel-specific
reference files, runnable fixture library, benchmark workflows).
