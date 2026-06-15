---
name: cad-validator-designer
description: Design deterministic, reproducible geometry validators for engineering checks — wall thickness, draft angle, undercut, interference, clearance, collision, hole detection, assembly fit, mesh quality, section analysis, and measurement validation. Use whenever the user wants to build a check that returns a trustworthy pass/fail with measured values, not an AI opinion. Use this skill when designing or building a validator for a geometry check, or when asking how to deterministically verify something in a CAD context.
---

# CAD Validator Designer

A validator is the deterministic engine that owns engineering truth. The AI designs it; the validator decides. This skill provides the design template and per-check algorithm sketches so every validator is reproducible, located, and honest about its failure modes. See `validator-template.md` for the canonical structure and per-check recipes.

## When to use this skill

- Building a new geometric check (wall thickness, draft, undercut, clearance, interference, fit, etc.).
- Converting an ad-hoc "looks OK" heuristic into a reproducible validator.
- Reviewing a validator's design for soundness and honesty about limits.

## The validator contract (every validator must satisfy)

1. **Deterministic:** same input + same parameters (tolerance, units, direction) → same verdict, every run, every platform.
2. **Parameterized:** thresholds, tolerance, units, and any direction/datum are explicit inputs — never buried constants.
3. **Located:** failures report *where* (entity IDs, coordinates, the worst-case sample) so they're traceable in a viewer.
4. **Measured:** report the measured value next to the threshold, not just pass/fail.
5. **Precondition-gated:** state and enforce representation preconditions (watertight, manifold, valid solid) before running.
6. **Honest:** document what it can miss (false negatives) and where it over-reports (false positives).

## Step-by-step workflow

1. **Define the engineering question precisely**, with units and the threshold's inclusivity ("wall ≥ 1.0 mm" — is exactly 1.0 a pass?).
2. **Pick the representation** the check needs (mesh vs B-Rep) and enforce its preconditions.
3. **Choose a deterministic algorithm** (see per-check recipes). Prefer methods with bounded, explainable error.
4. **Specify tolerance and sampling.** If the method samples (rays, points), state density and how it bounds error — sampling can miss thin/local features; say so.
5. **Define the output schema** (verdict, measured, threshold, locations, units, params used).
6. **Enumerate failure modes** — both false positives and false negatives — and document them.
7. **Hand fixtures to cad-test-generator**, including the boundary trio and an invalid-geometry case.

## Per-check algorithm sketches (see template for detail)

| Check | Deterministic idea | Key failure mode |
|---|---|---|
| Wall thickness | ray casting inward / shrinking-sphere (medial) / pairs of opposite faces | sampling misses local thin spots; cavities |
| Draft angle | angle between face normal and pull direction | curved faces vary across the face; per-region needed |
| Undercut | faces whose normal opposes pull direction beyond threshold (occluded from tooling) | depends on correct pull direction & normals |
| Interference | broad-phase BVH + narrow-phase intersection; shared interior volume | AABB false positives; touching vs penetrating |
| Clearance | min distance between two bodies vs required gap | closest-point must cover edge/vertex regions |
| Collision (motion) | swept-volume or discrete-step interference along a path | step too coarse tunnels through thin parts |
| Hole detection | cylindrical-face recognition (B-Rep) / boundary loops (mesh) | blind vs through; chamfers confuse radius |
| Assembly fit | mating-feature distance + tolerance stack vs spec | needs GD&T (route to tolerance-gdt-review) |
| Mesh quality | route to mesh-quality-review checks | see that skill |
| Section analysis | plane–solid intersection → 2D profile metrics | plane exactly through a face/edge (degenerate) |
| Measurement | exact distance/angle/radius on B-Rep entities | mesh measurement carries tessellation error |

## Common mistakes to catch

- Validator returns bare `True/False` (no measured value, no location).
- Sampling-based check presented as exhaustive (it can miss features between samples).
- Pull direction / datum hardcoded or undocumented.
- Threshold inclusivity undefined at the boundary.
- Precondition (watertight/valid solid) not enforced → garbage verdict on dirty input.
- Mesh-based measurement reported as exact.
- Touching reported as interference.

## Output format

```
Validator: <name>
Question: <engineering question + threshold + inclusivity + units>
Representation/preconditions: <mesh|B-Rep ; watertight/valid required?>
Algorithm: <deterministic method> ; tolerance: __ ; sampling: __
Result schema:
  { verdict, measured_value, threshold, units, locations[], params_used, preconditions_ok }
Failure modes: false_negatives=<…>, false_positives=<…>
Validation: <fixtures incl. boundary trio + invalid-geometry case>
```

## Examples

**Example 1 — wall-thickness validator (mesh)**
Question: every wall ≥ 1.0 mm (exactly 1.0 = pass). Representation: watertight manifold mesh (enforce). Algorithm: for sampled surface points, cast a ray along the inward normal, measure distance to the next opposite surface; report the minimum. State sampling density and that local thin spots between samples can be missed → recommend a complementary shrinking-sphere/medial-axis pass for safety-critical parts. Output the worst point's coordinates so it's visible in the viewer. The AI built it; the run decides.

**Example 2 — undercut validator (B-Rep)**
Question: faces inaccessible for a given pull direction d. Algorithm: a face is a potential undercut if its outward normal n satisfies n·d < −sin(θ_tol) (faces pointing "back" relative to pull) AND it's occluded along d. Document dependence on correct d and face normals; curved faces evaluated per-region. False positives near parting-line tangency — flag.

## CAD-specific rules

- Validators decide engineering truth; AI prose never does.
- Always emit measured value + threshold + location + units + params.
- Enforce representation preconditions before computing.
- Declare sampling limits; never imply a sampled check is exhaustive.
- Make direction/datum/tolerance explicit parameters.

## Limitations / what this skill does NOT do

- It designs the validator; it doesn't certify the *threshold* is the right engineering requirement.
- Sampling-based validators have inherent miss risk between samples — documented, not eliminated.
- Exact checks need exact geometry; on meshes, results inherit tessellation error.

See `validator-template.md` for the full template, result schema, and detailed per-check recipes.
