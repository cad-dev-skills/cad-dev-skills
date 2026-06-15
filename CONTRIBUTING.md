# Contributing to cad-dev-skills

Thanks for considering a contribution. This repo lives or dies on **credibility**:
every check must be mathematically correct, every tolerance and unit explicit, and
every limitation stated honestly. A polished-but-wrong contribution is worse than no
contribution. Optimize for "a kernel developer would trust this."

## The one principle
> AI can plan, explain, and generate code, but deterministic geometry engines must
> verify engineering truth.

Anything that implies an AI can *replace* deterministic validation will be rejected.

## Ground rules for any change
1. **Correctness over coverage.** If you describe an algorithm, it must be accurate. If
   a check has failure cases, name them.
2. **No bare float comparisons.** Every numeric comparison carries a unit and a named,
   scale-aware tolerance.
3. **Units always explicit.** Every example states its units (mm/in/m/deg/rad).
4. **Real, runnable code.** Snippets should run or near-run against real libraries
   (OpenCascade/pythonOCC, CGAL, Trimesh, Open3D, three.js) with accurate API shapes.
5. **Honest limitations.** Validator content must state false positives/negatives and
   degenerate-input behavior.
6. **Concrete, not generic.** "Reject triangles with any edge < geometric tolerance
   before computing normals," not "handle edge cases."

## SKILL.md structure (required order)
Every skill's `SKILL.md` must contain, in order:
1. YAML frontmatter (`name`, `description` — the description must make the skill
   auto-trigger correctly and tell a human exactly when to use it)
2. Practical title
3. When to use this skill
4. Step-by-step workflow
5. Common mistakes to catch
6. Output format
7. Examples (before/after where applicable)
8. CAD-specific rules
9. Limitations / what this skill does NOT do

Keep `SKILL.md` tight (ideally < ~100 lines of body); push long tables/recipes into a
supporting `.md` in the same folder and point to it. Large reference files (>300 lines)
get a table of contents.

## Multi-agent compatibility

Skills in this repo are designed to work across Claude Code, GitHub Copilot Chat,
Cursor, and OpenAI Codex. When adding or editing a skill, follow these rules:

1. **Universal minimum:** every `SKILL.md` must have `name` and `description` frontmatter.
   These two fields are what every host uses to discover and load the skill.
2. **Description as semantic keywords:** the `description` field is read by all hosts as a
   relevance signal. Write it to convey *when* the skill applies — not when to trigger a
   slash command. Avoid host-specific terms like "auto-trigger"; use "Use this skill when…"
3. **Invocation syntax differs per host:** slash-command syntax (`/skill-name`) works in
   Claude Code and Cursor; GitHub Copilot Chat uses `@workspace /skill-name`; Codex uses
   natural-language prefixes. Write SKILL.md body content in host-neutral language.
4. **Verify skill discovery before submitting:** run
   `node bin/cad-dev-skills.js install --agent all --dry-run` to confirm your skill
   appears in the discovery list for every supported host.

## Adding a new skill
1. Create `skills/<skill-name>/SKILL.md` following the structure above.
2. Add supporting reference file(s) for depth.
3. Add a row to `docs/skill-index.md` and a few prompts to `docs/prompt-examples.md`.
4. If it introduces a check, add it to `docs/validation-checks-reference.md`.
5. Add a before/after example under `examples/` if it benefits from one.
6. Update the README skill table and the CHANGELOG.
7. Run `node bin/cad-dev-skills.js install --agent all --dry-run` to confirm your skill
   is discovered across all supported hosts before submitting.

## Adding runnable validation assets
1. Put deterministic generated fixtures under `fixtures/`.
2. Put runnable examples under `examples/runnable/<language>/<topic>/`.
3. Use the validator result contract in `schemas/validator-result.schema.json`.
4. Add tests that can be run from the repository root.
5. Update `ROADMAP.md`, README, and CHANGELOG with the command and scope.

## High-value contribution ideas
- **Kernel-specific reference files:** deeper OpenCascade / Parasolid / ACIS / CGAL notes.
- **Runnable examples:** OpenCascade/pythonOCC, CGAL, Trimesh, Open3D, three.js snippets
  that execute end-to-end.
- **Sample geometry fixtures:** small, documented valid/invalid parts (open shells,
  non-manifold, slivers, unit traps) — generated in-code where possible.
- **Benchmark workflows:** reproducible perf comparisons (brute force vs BVH/R-tree).
- **Additional validators:** with the full contract (deterministic, located, measured,
  honest limits).

## Style
Professional, engineer-to-engineer. No buzzwords. No marketing adjectives in technical
docs — specify behavior ("max chord deviation 0.01 mm"), don't praise it ("highly
accurate"). When in doubt, write the version a kernel developer would trust.

## Submitting
Open a PR with a clear description of what the change adds and why it's correct.
For new checks, include the failure modes and at least one before/after or fixture.
By contributing you agree your work is licensed under the repo's MIT License.

## Maintainer

[Siddhesh Parab](https://github.com/aiwithsiddhesh) · [LinkedIn](https://www.linkedin.com/in/parab-siddhesh/)

Questions about whether a contribution fits the credibility bar? Open an issue or reach out via GitHub before investing time in a large change.
