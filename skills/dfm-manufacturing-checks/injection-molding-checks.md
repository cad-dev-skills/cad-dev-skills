# Injection Molding DFM Checks

Reference for `dfm-manufacturing-checks/SKILL.md`. These checks are geometric
screening rules for molded thermoplastic parts, not tooling approval. Typical
values are starting points only; the real resin, mold design, surface finish,
press, toolmaker standard, and quality plan own the threshold.

## Required Inputs

An injection-molding DFM report must name these inputs before issuing rule
verdicts:

- Geometry representation and units, preferably a valid closed B-Rep solid in mm.
- Resin/material family and grade, including filler if it changes shrink or flow.
- Nominal wall, minimum wall, maximum wall, and allowed wall-variation threshold.
- Pull direction for the primary mold open direction; side-action or lifter
  directions if those mechanisms are allowed.
- Parting-line or parting-surface assumption, including which faces belong to
  the core/cavity side.
- Draft threshold by face class, surface texture, and feature depth.
- Rib, boss, shutoff, and sink-risk thresholds from the project/tooling spec.
- Known cosmetic, sealing, or critical datum surfaces where parting lines,
  gates, ejector marks, or sink are not acceptable.

If any of these are missing, report `not_applicable` or `warning` for the affected
rules instead of inventing the missing process assumption.

## Rule Map

| Rule | Required process input | Deterministic geometric check | Output to report | Important limits |
|---|---|---|---|---|
| Draft | Pull direction, face side, draft threshold in deg, excluded shutoff/parting/side-action faces | Compute signed draft angle per face/region against the applicable pull direction; curved faces need sampled or analytically subdivided regions | Worst draft angle, failing faces/regions, threshold, face side, pull direction | Wrong parting side flips sign; mesh normals make this approximate |
| Wall thickness | Nominal/min/max wall in mm, wall-variation threshold, sampling/tolerance | Thickness map from opposite-face distance, inward rays, or medial/inscribed-sphere method on a valid closed solid | Min wall, max wall, variation %, thick/thin locations | Sampled methods can miss local spots; thin ribs and holes need feature-aware checks |
| Ribs | Nominal wall, rib thickness ratio, max height, minimum spacing, rib draft, root radius | Classify thin web features; measure rib thickness, height from parent wall, sidewall draft, root fillet, spacing, and local thickness at the base | Rib IDs with measured ratios and worst locations | Feature recognition can confuse ribs with walls or gussets; report ambiguous features |
| Bosses | Nominal wall, boss wall ratio, cored-hole requirement, max height, support/gusset rules | Detect cylindrical stand-offs; measure OD/ID, wall thickness, height, root fillet, local base thickness, and support rib/gusset geometry | Boss IDs with wall ratio, core status, height, base sink-risk locations | Thread inserts, screws, and loads need mechanical design input beyond geometry |
| Shutoffs | Shutoff face IDs or candidate features, pull/parting directions, minimum shutoff angle, minimum land/steel condition | Identify mold-half closing faces for side holes/snaps/windows; measure shutoff angle to pull/parting, land width, knife-edge risk, and accessibility by mold half | Shutoff faces with angle, land width, and failing edges | Tool steel strength and wear require toolmaker review; geometry only screens obvious risk |
| Undercuts | Primary pull direction, side-action/lifter allowances, parting-line assumption | Find faces/regions inaccessible along primary pull: normal opposes pull beyond tolerance and exit ray is occluded by material; then classify exemptions | Undercut face IDs, direction, depth/occlusion, required mechanism or exemption | Parting-line and side-action assumptions determine whether an undercut is acceptable |
| Sink risk | Nominal wall, max thick-section ratio, local-mass threshold, cosmetic face list | Use wall-thickness heat map and feature intersections to flag thick clusters, rib/boss bases, and abrupt thick-to-thin transitions | Risk regions, max local thickness ratio, linked ribs/bosses, cosmetic-face proximity | This predicts geometric risk, not actual cooling/packing; it is not mold-flow simulation |
| Parting-line consistency | Proposed parting line/surface, core/cavity side assignment, primary pull | Check every primary-pull face has a side assignment and consistent draft sign; flag zero-draft/tangent regions, ambiguous split faces, and unclassified undercuts | Parting regions, ambiguous faces, side assignments, assumptions used | A validator can verify an assumption or propose candidates; it cannot choose tooling intent alone |

## Check Details

### Draft

Use one sign convention and print it in `params_used`. A common convention is
"positive draft opens along the assigned mold-half pull direction." For a planar
face, compute the angle from the face normal to the pull direction and convert it
to signed draft under that convention. For curved faces, evaluate per analytic
patch or on a deterministic UV grid and report the worst region.

Do not run one global draft threshold over all faces. Texture, depth, shutoff
surfaces, parting faces, side-action faces, and core/cavity assignment can change
the applicable threshold or make the rule not applicable.

### Wall Thickness And Sink

Gate wall checks on a valid closed solid or a watertight manifold mesh with stated
tessellation error. Report both minimum wall and thick-section risk; a part can
pass minimum wall and still have sink/warp risk from a heavy boss base or abrupt
transition.

Recommended measurements:

- `min_wall_mm`: minimum local distance between opposite material boundaries.
- `max_wall_mm`: maximum local thickness in the sampled/evaluated region.
- `wall_variation_pct`: `(max - nominal) / nominal * 100` or project-specified
  definition; state the formula.
- `thick_section_ratio`: local thickness divided by nominal wall.
- `transition_ratio`: change in wall thickness across a short distance, with the
  distance/tolerance stated.

### Ribs

Rib checks should not stop at "rib present." Measure whether the rib creates a
thick mass at its root, because that is what drives sink on the opposite face.
Report rib thickness as a ratio of nominal wall, rib height, sidewall draft, root
radius, spacing to nearby ribs/bosses, and local base thickness.

Typical starting points often used for discussion: rib thickness near 0.5-0.6x
nominal wall, generous root radius, drafted sidewalls, and spacing several wall
thicknesses apart. Treat these as defaults for review prompts, not as verdict
thresholds unless the user approves them.

### Bosses

Bosses are sink-prone when modeled as solid posts or when their base blends into a
large local mass. Detect cylindrical or near-cylindrical stand-offs, measure wall
thickness after coring, base fillets, boss height, support ribs/gussets, and local
thickening where the boss meets the parent wall.

Report whether the boss is cored, but do not claim it is structurally acceptable
without screw/insert/load requirements. Geometry DFM and mechanical retention are
separate decisions.

### Shutoffs

Shutoffs are places where mold steel from opposing halves closes against itself to
form a side hole, clip, latch, or window without a side action. They need explicit
parting/pull assumptions. Check the shutoff angle, land/contact width, knife-edge
risk, and whether each shutoff face is reachable by the intended mold half.

Do not classify every shutoff-like feature as a generic undercut failure. A
properly designed shutoff can replace a side action; a shallow or knife-edge
shutoff is a tooling/wear risk that should be reported separately.

### Undercuts

An undercut screen needs both face orientation and occlusion. A face whose normal
points against pull may still be on a valid parting side, and a face with acceptable
draft may still be trapped by material above it. Use the supplied parting line and
side-action allowances to classify each undercut as:

- Primary-pull failure requiring design change.
- Formed by accepted side action/lifter.
- Formed by accepted shutoff.
- Ambiguous because the parting-line assumption is incomplete.

### Parting-Line Assumptions

Always separate "parting-line assumption verified" from "best parting line chosen."
If the user supplies a parting line, validate consistency: side assignment, draft
sign, unclassified undercuts, zero-draft/tangent regions near the split, and
critical faces crossed by the split. If no parting line is supplied, report that
draft, shutoff, and undercut verdicts are provisional.

## Example Result Shape

```json
{
  "verdict": "warning",
  "measured_value": { "max_thick_section_ratio": 2.3, "min_draft_deg": 0.4 },
  "threshold": { "max_thick_section_ratio": 2.0, "min_draft_deg": 1.0 },
  "units": "mixed",
  "locations": [
    { "kind": "face", "id": "boss_4_base", "note": "sink-risk thick cluster" },
    { "kind": "face", "id": "rib_2_side_a", "note": "draft below threshold" }
  ],
  "params_used": {
    "process": "injection_molding",
    "material": "user supplied",
    "pull_dir": [0, 0, 1],
    "parting_line_assumption": "user supplied",
    "source": "project tooling spec"
  },
  "geometry_metadata": {
    "representation": "B-Rep",
    "units": "mm",
    "preconditions": ["valid_closed_solid"]
  },
  "limitations": "Geometric DFM screen only; sink risk is not mold-flow or cooling simulation."
}
```

## Review Checklist

- [ ] Units and material are explicit.
- [ ] Pull direction and parting-line assumptions are explicit.
- [ ] Draft, wall thickness, ribs, bosses, shutoffs, undercuts, and sink risk are
      separate rule results with measured values and locations.
- [ ] Side-action/lifter/shutoff exemptions are parameters, not hardcoded passes.
- [ ] Sink risk is reported as geometric risk unless backed by process simulation.
- [ ] Mesh-derived checks state tessellation error; exact decisions prefer B-Rep.
