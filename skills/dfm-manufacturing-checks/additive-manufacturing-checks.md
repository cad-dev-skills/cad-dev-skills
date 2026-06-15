# Additive Manufacturing DFM Checks

Reference for `dfm-manufacturing-checks/SKILL.md`. These checks are geometric
screening rules for additive manufacturing (AM) processes: FDM (fused deposition
modelling), SLA/DLP (stereolithography / digital light processing), SLS/MJF
(powder bed fusion), and DMLS/SLM (direct metal laser sintering/melting).
Typical values are starting points only; the real printer, material, layer
height, and post-processing plan own the threshold.

## Required Inputs

An AM DFM report must name these inputs before issuing rule verdicts:

- Process: FDM / SLA / SLS / MJF / DMLS / SLM.
- Material and grade (e.g., PLA, ABS, PETG; Nylon 12; 316L stainless powder;
  Ti-6Al-4V).
- Build direction (required for overhang, support, and anisotropy checks).
- Layer height and minimum feature resolution (from printer spec sheet).
- Support-removal method (break-away, soluble, water-wash) — affects trapped
  volume and access rules.
- Surface finish requirements — determines whether support-contact faces are
  acceptable.
- Part criticality (structural load path, cosmetic, functional fit) — governs
  how conservatively to apply overhang thresholds.

If the process and build direction are missing, overhang, support, and trapped-
volume verdicts cannot be issued — report `not_applicable`.

## Rule Map

| Rule | Required process input | Deterministic geometric check | Output to report | Important limits |
|---|---|---|---|---|
| Min wall thickness | Process, material, layer height | Min material thickness across the geometry; compare to process minimum | Min wall location, thickness, threshold | Walls thinner than 2× layer height may not form; structural walls need more |
| Min feature size | Printer resolution (laser spot / nozzle dia) | Min dimension of protruding or recessed features (ribs, text, pins) | Feature IDs, dimension, threshold | Fine features may be partially printed or fused; depends on geometry and orientation |
| Overhang angle | Build direction, support threshold angle | Angle between face outward normal and build direction; flag faces exceeding the overhang threshold (typically > 45° from vertical for FDM, process-specific for others) | Overhang face IDs, angles, threshold | SLS/MJF: powder is self-supporting to steeper angles; DMLS: most faces > 45° need support |
| Unsupported horizontal span (bridging) | Process, build direction | Horizontal span of unsupported material above a gap; flag spans > process bridging limit | Bridge IDs, span length, threshold | FDM can bridge ~50–60 mm with tuned settings; beyond that sagging is likely |
| Support volume and removability | Support removal method, build direction | Estimate support regions (overhanging volume below threshold); check that support-contact faces are accessible for removal tool | Support-contact face IDs, access analysis | Enclosed supports (cavities behind a face) may be irremovable — flag as critical |
| Trapped volume | Process (SLA/DLP/SLS/MJF), build direction | Detect enclosed internal voids with no drain/escape path; for SLS/MJF also flag partially-enclosed volumes that trap powder | Trapped void IDs, escape-path analysis | Irrelevant for FDM/DMLS (no fluid/powder that drains); critical for SLA, SLS, MJF |
| Wall uniformity / anisotropy | Process, build direction | Flag walls whose principal loading direction is perpendicular to the build direction (inter-layer bond is the weakest axis) | Thin wall IDs, build-direction angle, load context (if supplied) | AM parts are anisotropic; this is a risk flag, not a geometry failure |
| Support contact on critical surfaces | Build direction, cosmetic/functional face list | Check whether overhang support contacts cosmetic or sealing faces | Support-contact face IDs, face classification | Support marks on sealing or bearing surfaces need post-machining |
| Tolerance class | Process (±XY, ±Z accuracy), feature type | Compare tight-tolerance features (holes, mating faces, threads) to process accuracy; flag features where spec tolerance < 2× process accuracy | Feature IDs, spec tolerance, process accuracy | AM parts often require post-machining for H7 fits, O-ring grooves, press-fit bores |

## Check Details

### Overhang Angle

An overhang occurs when a face of the part has no material below it within the
layer directly underneath, requiring either support structures or printer self-
bridging capability.

The overhang angle is the angle between the face outward normal and the build
direction. A face pointing straight up (normal parallel to build direction) is
perfectly supported. A face pointing sideways or downward becomes an overhang.

Common thresholds:

- **FDM:** > 45° from vertical (normal angle to build > 45°) typically needs
  support; some materials/printers tolerate 60° with tuned settings.
- **SLA/DLP:** typically similar to FDM; resin pressure and peel force create
  additional print-quality risks near the build plate.
- **SLS/MJF:** powder self-supports to steep angles (often 80°+ from vertical);
  support is rare but flat downward-facing features may still require orientation
  adjustment for surface quality.
- **DMLS/SLM:** near-horizontal downward faces (> ~45°) accumulate heat and
  produce rough surfaces; support is usually required above 40–45°.

Always parameterize the threshold from the process input — do not hardcode 45°
as a universal answer.

For curved faces, sample the normal across a UV grid and report the worst-case
angle per face region.

### Trapped Volumes

A trapped volume is an enclosed void that cannot drain or be accessed after
printing. The consequence depends on the process:

- **SLA/DLP:** liquid resin is trapped inside cavities. During post-cure it
  expands and can crack the part. A drain/escape hole of at least 3–5 mm
  diameter (process-dependent) is required.
- **SLS/MJF:** unfused powder is trapped inside hollow structures. Powder
  removal holes allow evacuation; without them the part cannot be cleaned and
  the trapped powder mass adds weight and may crack the shell under thermal stress.
- **FDM/DMLS:** internal voids are not filled during printing; enclosed voids
  may be an intentional design feature (weight reduction). Flag unexpected closed
  internal volumes for confirmation; they are not inherently a defect but should
  be intentional.

To detect trapped volumes:

1. Identify all enclosed interior voids (regions of zero material bounded by
   the shell on all sides).
2. For each void, attempt ray-tracing to the exterior through candidate drain
   paths; if no clear path exists, the volume is trapped.
3. Report trapped void centroid, approximate volume, and the minimum sphere
   that fits through the largest opening (if any).

### Support Removability

Support structures are generated by the slicer, not designed into the part.
However, the part geometry determines whether support can be removed after
printing.

Checks:

1. **Access to support-contact faces:** the support-removal tool (pick, solvent,
   water jet) must reach the support-contact area. Check whether the contact face
   is visible from outside the part or is enclosed behind other geometry.
2. **Support on critical surfaces:** identify any overhang face classified as
   cosmetic, sealing, or tight-tolerance. Flag these — support marks on sealing
   faces require post-machining.
3. **Soluble support access (FDM):** soluble support requires the solvent fluid
   to reach all support material; check whether trapped support volumes exist in
   enclosed channels.

### Bridging

Bridging is horizontal printing across a gap with no support beneath. Most
processes can bridge short spans with some accuracy loss:

- FDM: typically 30–60 mm depending on material, cooling, and speed.
- SLA/DLP: shorter spans possible; limited by resin viscosity and cure shrinkage.
- SLS/MJF: powder self-supports; bridging is less of an issue than surface quality.

Flag spans that exceed the process bridging limit. Report the span length, the
gap below it, and the faces forming the bridge.

### Tolerance Class and Post-Machining Flags

AM processes achieve typical dimensional accuracy of ±0.1–0.3 mm (FDM, SLA) or
±0.05–0.1 mm (DMLS/SLM). Features requiring tighter tolerance (H7 bores, O-ring
grooves, thread inserts, press-fit pins) cannot be reliably produced as-printed.

Check each tight-tolerance feature:

1. Compare the required tolerance to the process accuracy.
2. Flag features where required tolerance < 2× process accuracy as needing
   post-machining, EDM, or inserts.
3. Report the feature ID, required tolerance, process accuracy, and recommended
   post-processing step.

## Example Result Shape

```json
{
  "verdict": "warning",
  "measured_value": {
    "min_wall_mm": 0.9,
    "max_overhang_angle_deg": 61.3,
    "trapped_void_count": 1,
    "unsupported_bridge_span_mm": 48.2
  },
  "threshold": {
    "min_wall_mm": 1.2,
    "max_overhang_angle_deg": 45.0,
    "trapped_void_count": 0,
    "unsupported_bridge_span_mm": 40.0
  },
  "units": "mixed",
  "locations": [
    { "kind": "face", "id": "f_bottom_cavity", "note": "overhang 61.3° — needs support; contacts cosmetic face" },
    { "kind": "region", "id": "void_1", "note": "enclosed resin trap ~240 mm³; no drain hole detected" },
    { "kind": "face", "id": "f_bridge_top", "note": "bridge span 48.2 mm exceeds FDM typical limit of 40 mm" }
  ],
  "params_used": {
    "process": "FDM",
    "material": "PETG",
    "build_direction": [0, 0, 1],
    "layer_height_mm": 0.2,
    "min_wall_mm": 1.2,
    "overhang_threshold_deg": 45.0,
    "bridge_limit_mm": 40.0,
    "support_removal": "break-away",
    "source": "printer spec + material datasheet"
  },
  "geometry_metadata": {
    "representation": "triangle_mesh",
    "units": "mm",
    "preconditions": ["watertight", "manifold"]
  },
  "limitations": "Geometric DFM screen; actual support volume, print time, and surface quality depend on slicer settings. Structural anisotropy (inter-layer bond strength) not assessed without load-path data."
}
```

## Review Checklist

- [ ] Process, material, and build direction are explicit.
- [ ] Overhang threshold is process- and material-specific (not hardcoded 45°).
- [ ] Overhang faces reported with angle, face ID, and whether they contact
      critical surfaces.
- [ ] Trapped volumes checked for SLA/SLS/MJF; drain-hole requirement reported.
- [ ] Bridging spans reported with span length and process limit.
- [ ] Support-contact faces checked against cosmetic/sealing face list.
- [ ] Tight-tolerance features flagged for post-machining assessment.
- [ ] Min wall and min feature compared to layer height and printer resolution.
- [ ] All thresholds labeled as from printer spec, material datasheet, or
      typical starting range.
