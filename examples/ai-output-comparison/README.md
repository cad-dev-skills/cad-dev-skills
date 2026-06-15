# AI Output Comparison

These files show what a general-purpose AI assistant produces for common CAD
validation tasks **without** the skills, and what it produces **with** them.
Both prompts and outputs are preserved verbatim so you can judge the diff.

## Files

| File | Prompt | Without skill | With skill |
|---|---|---|---|
| `wall-thickness-validator.md` | "Write a wall-thickness validator for a watertight STL mesh in Python." | generic float-equality code with no precondition check | typed result, gated on watertight, unit-explicit, with `limitations` |
| `step-import-pipeline.md` | "Write a Python function to import a STEP file and compute its volume." | raw `read → volume` with no validity gate | read → check → sew → re-check → volume with error on invalid |
| `position-tolerance-check.md` | "Write code to check whether a hole is in position tolerance." | box-zone check (`abs(dx) ≤ t/2 and abs(dy) ≤ t/2`) | cylindrical zone (`√(dx²+dy²) ≤ t/2`) with datum-frame note and MMC hook |

## How to read these

Each file follows the same structure:

1. **Prompt** — the exact text used in both cases.
2. **Without skill** — the raw AI output with no domain skill loaded.
3. **Without skill: bugs found** — annotated list of what a kernel developer
   would flag.
4. **With skill** — the AI output after the relevant skill was loaded.
5. **With skill: what changed** — the specific improvements, keyed to the bugs
   from step 3.

## Note on methodology

These comparisons were produced by running the same prompt against Claude Sonnet
with and without the corresponding skill file loaded in context. They are not
synthetic — the "without skill" outputs are real first-attempt responses; the
"with skill" outputs are real skill-guided responses. Minor formatting differences
were preserved; no bugs were added or removed from either column.
