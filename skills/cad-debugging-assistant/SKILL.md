---
name: cad-debugging-assistant
description: Systematically debug geometry, mesh, B-Rep, and CAD pipeline failures. Use whenever a geometry operation gives wrong results, crashes, or behaves inconsistently — wrong volume, failed boolean, flipped normals, misplaced parts, import/export loss, or a validator disagreeing with reality. Covers reproducing failing cases, minimizing fixtures, logging geometry metadata, and checking units/normals/transforms/interop loss. Use this skill when a geometry operation gives wrong results or behaves inconsistently, when debugging a CAD bug, or when tracing inconsistent-result reports.
---

# CAD Debugging Assistant

CAD bugs are hard because the symptom (wrong number, failed op) is far from the cause (a unit mismatch three stages back, a non-watertight import, a flipped transform). This skill is a disciplined debugging method that checks the usual suspects in the order they most often bite. See `debugging-playbook.md` for the symptom→cause tables and probes.

## When to use this skill

- A geometry result is wrong, inconsistent, or crashing and the cause isn't obvious.
- A boolean/validation/measurement disagrees with what you expect.
- An import/export pipeline produces subtly wrong geometry.

## Step-by-step workflow

1. **Reproduce deterministically.** Pin the exact input, parameters (tolerance, units, direction), and library versions. Intermittent? Suspect non-determinism (float order, hash iteration, threading) — see performance/validator determinism rules.
2. **Capture geometry metadata first.** Before diving into the algorithm, log: bounding box + size (unit sanity!), entity counts, watertight/manifold status, units, transform/placement, normal consistency. Most bugs are visible here.
3. **Bisect the pipeline.** Insert checkpoints between stages (import → heal → transform → operate → export). Find the first stage where metadata goes wrong.
4. **Check the usual suspects, in order:** units (25.4×/1000×), transforms (order/handedness/normals), representation preconditions (watertight/valid), degeneracy (slivers/duplicates), interop loss (open shell after import).
5. **Minimize the fixture.** Shrink to the smallest geometry that still fails (one face, two triangles). A minimal repro usually reveals the cause and becomes a regression test.
6. **Visualize the suspect.** Render the offending entity, its normals, the section, or the two bodies of a failed boolean. Eyes catch flipped normals and gaps fast.
7. **Confirm the fix with a test.** Turn the minimal repro into a regression test (route to cad-test-generator) so it can't silently return.

## The usual suspects (priority order)

1. **Units** — a 25.4× or 1000× anomaly is almost always inch/mm or m/mm. Check bbox size against the real part.
2. **Transforms** — wrong composition order, row/column mismatch, handedness flip, normals not inverse-transposed. Map a known point and check.
3. **Representation preconditions** — computing volume/inside-outside on a non-watertight/non-manifold mesh, or boolean on an invalid solid.
4. **Degeneracy** — zero-area triangles, duplicate vertices, micro-edges, coplanar faces causing NaNs or boolean failure.
5. **Interop loss** — STEP/IGES imported as an open shell; STL with no units; glTF meters vs mm; lost assembly structure.
6. **Tolerance mismatch** — code eps wrong for the model scale, or two bodies at different tolerances in a boolean.
7. **Non-determinism** — float summation order, set/hash iteration, parallel reduction changing the verdict.

## Common mistakes to catch (in the debugging process itself)

- Debugging the algorithm before checking units/metadata (wastes hours).
- Not pinning library versions / parameters → can't reproduce.
- Testing only on the full model instead of minimizing.
- Fixing the symptom (clamping a NaN) instead of the cause (degenerate triangle upstream).
- Not adding a regression test after the fix.

## Output format

```
Bug Debug Report
Symptom: <observed wrong result/crash>
Repro: input=__ params(units/tol/dir)=__ versions=__  deterministic? <Y/N>
Metadata at failure: bbox=__ (size sane?) counts=__ watertight=__ units=__ det(transform)=__ normals=__
Pipeline bisect: first bad stage = <…>
Root cause: <units | transform | precondition | degeneracy | interop | tolerance | nondeterminism>
Minimal fixture: <description>
Fix: <change> ; Regression test: <added?>
```

## Examples

**Example 1 — volume is ~16387× too big**
16387 ≈ 25.4³. Cube of an inch/mm factor → a length unit mismatch (inches treated as mm) cubed in a volume. Fix: convert units at import (×25.4 for in→mm), log the factor, add a bbox sanity check. The algorithm was fine.

**Example 2 — boolean subtract returns the original body unchanged**
Probe: are both bodies valid solids? Is one actually an open shell (so it has no interior to subtract)? Do their bounding boxes even overlap (a transform bug could place the tool elsewhere)? Bisect: log placements; map the tool's origin to world — if it's not where expected, it's a transform-chain bug, not a boolean bug.

## CAD-specific rules

- Check units and geometry metadata before touching algorithm internals.
- A 25.4× / 1000× / 16387× anomaly means units until proven otherwise.
- Bisect the pipeline to the first stage where metadata goes wrong.
- Minimize to the smallest failing fixture; make it a regression test.
- Fix the cause, not the NaN symptom.

## Limitations / what this skill does NOT do

- It diagnoses; it doesn't auto-repair geometry (route fixes to the relevant skill/kernel).
- For closed kernels, it debugs your calling code and the data, not the kernel internals.
- Intermittent platform-FP bugs may need exact-arithmetic isolation to fully pin down.

See `debugging-playbook.md` for symptom→cause tables, metadata probes, and visualization recipes.
