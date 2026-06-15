# Sheet Metal DFM Checks

Reference for `dfm-manufacturing-checks/SKILL.md`. These checks are geometric
screening rules for formed sheet-metal parts (bending, punching, laser/plasma
cutting). Typical values are starting points only; the real material spec,
gauge, brake press capability, and tooling die set own the threshold.

## Required Inputs

A sheet-metal DFM report must name these inputs before issuing rule verdicts:

- Material family and grade (e.g., 1.5 mm 304 stainless, 2 mm 5052-H32 aluminium,
  1.2 mm mild steel).
- Material thickness (`t`) — the single most important parameter; most rules
  scale with it.
- K-factor (or bend allowance table) for the material/tooling combination; if
  absent, flag all flat-pattern calculations as provisional.
- Bend tool (punch radius, die width), or minimum inside bend radius available.
- Press capacity and maximum bend length.
- Hole / slot / notch punch library, or minimum punched feature size.
- Intended flat-pattern unfolding direction (affects K-factor application for
  non-uniform flanges).

If K-factor or bend radius are missing, the flat-pattern and hole-to-bend
calculations cannot be trusted — report `not_applicable` for those rules.

## Rule Map

| Rule | Required process input | Deterministic geometric check | Output to report | Important limits |
|---|---|---|---|---|
| Bend radius | Material thickness `t`, min inside radius (from die/tooling) | Min inside bend radius per bend feature; flag radius < `t` (or process min) | Bend IDs, inside radius, threshold | Tighter radii cause cracking; fiber direction matters for anisotropic alloys |
| Min flange length | `t`, die width | Flange length (from bend line to edge) ≥ min; commonly ≥ 4`t` or die-set-specific | Flange IDs, length, threshold | Too-short flanges won't seat in the brake die; verify against die-width spec |
| Hole/slot to bend distance | `t`, bend radius | Distance from nearest edge of hole/slot to bend line ≥ threshold; commonly ≥ 2.5`t` + `r` | Hole IDs, distance, threshold | Closer holes distort during bending |
| Hole/slot to edge distance | `t` | Distance from hole/slot edge to sheet edge ≥ 2`t` | Hole IDs, distance, threshold | Less material tears under punch load |
| Hole minimum size | Min punch diameter in tool library | Hole diameter ≥ `t` (minimum) or ≥ punch library minimum | Hole IDs, diameter, threshold | Punching holes smaller than `t` risks punch breakage |
| Uniform thickness | Single gauge requirement | Detect multi-thickness or step-thickness geometry | Thickness variation report | Sheet metal is single-gauge by definition; compound thickness is a design error |
| Bend relief | Partial bends extending to an interior edge | Detect bend lines that terminate at a non-edge feature without a relief slot/notch | Bend IDs with missing reliefs | Missing relief causes tearing or deformation at the bend terminus |
| K-factor / bend allowance | K-factor value, material, gauge | Flat-pattern unfolded length = flange lengths + bend allowances; verify closed-loop flat geometry | Flat-pattern perimeter, area, nominal vs computed | K-factor is empirical; always verify against material certification or sample bend |
| Max bend length | Press stroke length | Bend length ≤ press capacity | Bend IDs, length, press capacity | Exceeds press capacity → multiple hits or tooling change |
| Countersink / counterbore | Tooling availability | Detect countersinks; verify angle matches standard punch (82°, 90°, 100°) | Countersink IDs, angle, nearest standard | Non-standard countersink angles require custom punch |

## Check Details

### Bend Radius

The inside bend radius is the critical manufacturability parameter for formed
parts. Rules that apply:

- **Minimum radius:** below `1×t` for most materials will cause outer-surface
  cracking. The practical minimum for a given material is die/tooling dependent;
  air-bending allows variation, bottom-bending locks to the die radius.
- **Fiber direction:** for aluminium and some stainless grades, bending
  perpendicular to the rolling direction allows tighter radii; parallel bending
  requires larger radii to avoid cracking. If fiber direction is available from
  the blank spec, flag bends that violate the directional limit.
- **Measurement:** measure the inside radius of each bend feature, not the
  centerline radius. Compare against the process minimum, not just a generic `1×t`.

Report: bend feature ID, inside radius, threshold (with source), and direction
relative to grain if available.

### Flange Length

A flange that is too short will not seat correctly in the brake die, causing
geometry errors and potential tooling damage. Minimum flange length depends on
the die width: for a standard V-die, minimum flange is approximately 3–4× `t`
or as specified by the die set.

Check every flange (from bend line to free edge or next bend line). Report flanges
below the threshold with their entity IDs and measured lengths. Distinguish between
a flange to a free edge (usually needs to seat fully in the die) and a flange to
another bend line (the next bend constrains this geometry differently).

### Hole and Slot Placement

Three independent checks:

1. **Hole/slot to bend line:** the bend zone (approximately `1×r` to `2×t` on each
   side of the bend neutral axis) deforms during bending. Holes within this zone
   elongate or tear. Safe distance from the hole edge to the bend line:
   ≥ `r + 2t` is a common rule-of-thumb; confirm with the material/tooling spec.

2. **Hole/slot to sheet edge:** punch forces concentrate at thin material bridges.
   Flag hole edges closer than `2t` to any sheet edge.

3. **Hole minimum size:** a punch smaller than the material thickness is under high
   compressive stress and breaks frequently. Minimum punched diameter ≥ `t`, with
   the practical minimum dictated by the punch library.

### Bend Relief

When a bend line does not extend to the sheet edge, the material between the
bend terminus and the adjacent edge must be relieved (a notch or slot at the
bend terminus). Without relief, the material tears or wrinkles at the transition.

Detect each bend line: if both ends of the bend line terminate at the sheet edge,
no relief is needed. If a bend line terminates at an interior edge (a cutout,
another bend line, or a step), check whether a relief notch or slot is present.
Minimum relief dimensions: width ≥ `t`, depth ≥ `r + t` (common guidelines).

Report missing reliefs with the bend terminus location and the recommended
minimum relief geometry.

### K-Factor and Flat-Pattern Validation

The flat-pattern length for a bend is:

```
bend_allowance = angle_rad × (r_inside + K × t)
flat_pattern_length = Σ flange_lengths + Σ bend_allowances
```

Where `K` is the K-factor (typically 0.3–0.5, material/gauge/tooling dependent).

A geometric DFM check can:
- Detect whether the CAD flat pattern (if present) matches the computed
  bend-allowance flat length within a tolerance band.
- Flag cases where K-factor was not specified (report as provisional).
- Report the computed flat-pattern perimeter and area for nesting estimation.

Do not invent a K-factor value. If the engineer has not supplied one, use
K = 0.44 as a widely-used starting point for air-bending mild steel, label it
clearly as a default, and note the flat-pattern result is non-authoritative until
the K-factor is confirmed from a sample bend.

## Example Result Shape

```json
{
  "verdict": "fail",
  "measured_value": {
    "min_bend_radius_mm": 0.8,
    "min_flange_length_mm": 4.2,
    "min_hole_to_bend_mm": 1.9,
    "missing_bend_relief_count": 2
  },
  "threshold": {
    "min_bend_radius_mm": 1.5,
    "min_flange_length_mm": 6.0,
    "min_hole_to_bend_mm": 5.0,
    "missing_bend_relief_count": 0
  },
  "units": "mm",
  "locations": [
    { "kind": "edge", "id": "bend_3", "note": "inside radius 0.8 mm; min for 1.5 mm 304 SS is 1.5 mm" },
    { "kind": "face", "id": "flange_2", "note": "flange 4.2 mm; min flange for 50 mm V-die is 6 mm" },
    { "kind": "edge", "id": "bend_1_terminus_left", "note": "bend terminates at cutout edge — no relief slot detected" }
  ],
  "params_used": {
    "process": "sheet_metal_bending",
    "material": "1.5 mm 304 stainless",
    "thickness_mm": 1.5,
    "k_factor": 0.44,
    "k_factor_source": "default air-bend estimate — confirm with sample bend",
    "min_inside_radius_mm": 1.5,
    "min_inside_radius_source": "tooling spec"
  },
  "geometry_metadata": {
    "representation": "B-Rep",
    "units": "mm",
    "preconditions": ["valid_closed_solid", "single_gauge_thickness"]
  },
  "limitations": "Geometric DFM screen; K-factor and bend-allowance accuracy require material certification and sample-bend confirmation. Fiber-direction cracking risk not assessed without grain-direction metadata."
}
```

## Review Checklist

- [ ] Material, gauge, and thickness `t` are explicit.
- [ ] K-factor (or bend allowance table) is stated and sourced; flagged as
      provisional if not supplied.
- [ ] Minimum inside bend radius reported per bend with threshold source.
- [ ] Flange lengths checked against die-width requirement.
- [ ] Hole/slot-to-bend and hole/slot-to-edge distances checked per feature.
- [ ] Minimum hole/slot size checked against punch library.
- [ ] Bend reliefs verified at all bend termini that don't reach the sheet edge.
- [ ] Flat-pattern computation labeled with K-factor and its confidence level.
- [ ] All thresholds labeled as from user spec or typical starting range.
