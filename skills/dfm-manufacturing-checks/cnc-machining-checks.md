# CNC Machining DFM Checks

Reference for `dfm-manufacturing-checks/SKILL.md`. These checks are geometric
screening rules for CNC-machined parts. Typical values are starting points only;
the real material, tooling spec, machine capability, and shop standard own the
threshold.

## Required Inputs

A CNC DFM report must name these inputs before issuing rule verdicts:

- Geometry representation and units; a valid closed B-Rep solid preferred.
- Material (e.g., 6061-T6 aluminium, 304 stainless, Delrin) — drives min feature
  and surface-speed assumptions.
- Candidate machine axes and number of setups; 3-axis, 4-axis, or 5-axis.
- Tool library or at least: maximum tool diameter, minimum tool diameter, maximum
  tool reach (flute length), and minimum corner radius available.
- Surface finish requirements per face/region (Ra, Rz, or process callout).
- Tight-tolerance features (bores, mating faces, H7/g6 fits) requiring separate
  finishing passes.

If any of these are missing, report `not_applicable` or `warning` for the
affected rules instead of inventing a process assumption.

## Rule Map

| Rule | Required process input | Deterministic geometric check | Output to report | Important limits |
|---|---|---|---|---|
| Internal corner radius | Min tool radius available | Min concave edge radius vs tool radius; report every internal corner below threshold | Corner IDs, measured radius, tool constraint | Applies per setup axis; what's impossible at 3-axis may be reachable at 5-axis |
| Pocket depth (L/D) | Tool diameter, max reach (flute length) | Pocket depth / effective tool dia; flag L/D > 3–4 (material- and tool-dependent) | Pocket ID, depth, accessible dia, L/D ratio | Deeper pockets possible with extended-reach tooling; flag, don't hard-fail |
| Tool access / reachability | Machine axes, number of setups, tool envelope | For each face/region: is there a tool axis direction within the machine's DOF that can reach it without collision? Report faces requiring special setups or access | Faces per required setup, collision volumes | 3-axis check is a conservative bound; 5-axis increases reachability |
| Undercuts | Side-action allowances, T-slot/lollipop tool list | Identify faces inaccessible along any candidate axis without special tooling; classify by required tool type | Undercut face IDs, required tool class, depth | Dovetail slides and T-slot cutters can machine some undercuts; flag the mechanism required |
| Thin walls / floor | Min wall target (from material/load spec) | Min material thickness at walls and floors; thin walls flex and chatter | Thin wall locations, measured thickness, threshold | Thicker stock may survive roughing but thin walls are a finish-pass risk |
| Hole size and depth | Standard drill library, depth-to-dia limit | Hole radius vs nearest standard drill; depth vs dia (flag > ~10× dia for through, ~5× for blind without peck) | Hole IDs, radius, depth, nearest standard drill, L/D | Non-standard diameters require end-mill interpolation or custom tooling |
| Feature size vs tool | Min tool diameter | Min concave feature dimension vs smallest available tool | Feature IDs, dimension, required tool | Fine text or logo features may be unmachinable at any reasonable cost |
| Sharp external corners | Tool radius or chamfer requirement | External corners with no fillet or chamfer; flag if design intent requires sharp | Corner IDs, current radius | External sharp corners are machinable but fragile; ask if intentional |
| Text / engraving | Engraving tool spec | Text stroke width vs tool diameter; depth vs tip angle | Character IDs, stroke width, depth | Surface engraving is accessible; recessed text needs smaller tools and more passes |

## Check Details

### Internal Corner Radius

An end mill cannot cut a perfectly sharp internal corner. The minimum achievable
internal radius equals the radius of the smallest available tool. Check every
concave edge or pocket corner and report those below the threshold.

Use the sign of face-normal curvature or edge concavity to distinguish internal
from external corners — external corners can be left sharp, internal corners cannot.

Report each failing corner with its entity ID, measured radius, and the minimum
tool radius required to cut it. If the design tolerates a small fillet, state the
recommended minimum fillet (commonly 1.5–2× tool radius to allow reasonable tool
engagement, not just the theoretical minimum).

### Pocket Depth and L/D Ratio

Tool deflection, vibration, and chip evacuation degrade as depth-to-diameter (L/D)
increases. Common guideline: standard end mills rated to ~3–4× diameter depth for
aluminium; carbide stub mills operate conservatively; extended-reach tooling is
available but increases cost and cycle time.

Compute pocket depth as the distance from the entrance plane to the deepest
reachable floor. Divide by the largest tool diameter that can enter the pocket
(constrained by pocket width and corner radius). Report the L/D ratio. Flag
pockets above the threshold and note whether extended-reach tooling or redesign
is the likely response.

### Tool Access and Reachability

For 3-axis machining, every feature must be reachable by a tool travelling along
one of the three principal directions or a small set of indexed orientations
(setups). Check each face:

1. Determine candidate access directions for the feature (normal to the face
   or entry directions for internal pockets).
2. Verify no material obstructs the tool's travel from the machine envelope to
   the feature along that direction.
3. Count required setups (fixture re-orientations). More than 2–3 setups
   significantly increases cost and tolerance risk.

Report: faces per required setup, features requiring special fixturing, and any
face that is geometrically inaccessible given the stated machine DOF.

5-axis machines can tilt the tool axis continuously; the check is then whether
any collision-free tool path exists, not just axis-aligned entry. For 5-axis
checks, use a full interference sweep between the tool envelope and the stock.

### Undercuts

An undercut is a feature that cannot be reached by a standard end mill from any
reasonable setup orientation. Common undercut types:

- **Groove / slot on a side wall:** reachable with a T-slot or woodruff cutter.
- **Interior cavity behind a wall:** may require re-fixturing or EDM.
- **Dovetail slide:** requires a dovetail cutter.

Do not simply flag every face with a concavity as an undercut. Classify each by
the tool type required and the cost/complexity implication. An undercut requiring
a standard T-slot cutter is categorically different from one requiring EDM.

### Thin Walls and Floors

Thin walls deflect during cutting, causing dimensional error, chatter, and tool
breakage. The threshold depends on material stiffness, tool diameter, and cut
depth. Common conservative guidance: avoid walls thinner than ~3–5× tool diameter
in aluminium at roughing depths; thinner is possible in finishing passes with
reduced depth-of-cut and feed.

Check minimum wall thickness (use the same measurement as the watertight-mesh
or B-Rep wall-thickness check) and flag walls below the process-input threshold.
Note that different thresholds apply to roughing vs finishing passes; report the
minimum wall in the geometry and ask the engineer to confirm process intent.

### Hole Size and Depth

Standard twist drills are available in discrete sizes (metric and imperial
standard series). A hole diameter that does not match a standard size requires
interpolation with an end mill (circular milling), which is slower and less
accurate for deep holes.

Check each cylindrical hole:

- Radius: report nearest standard drill diameter and the delta.
- Depth/diameter ratio: flag blind holes > ~5× dia and through-holes > ~10× dia
  for standard drills (peck drilling or gun drills extend this but add cost).
- Access: same tool-access check as for pockets.
- Toleranced holes (H7 fits, reamed): flag as requiring a separate finishing
  operation; boring or reaming; cannot be reported as standard drill.

## Example Result Shape

```json
{
  "verdict": "warning",
  "measured_value": {
    "min_internal_corner_radius_mm": 0.8,
    "max_pocket_ld_ratio": 5.2,
    "unreachable_face_count": 1
  },
  "threshold": {
    "min_internal_corner_radius_mm": 1.5,
    "max_pocket_ld_ratio": 4.0,
    "unreachable_face_count": 0
  },
  "units": "mixed",
  "locations": [
    { "kind": "edge", "id": "e_pocket_corner_3", "note": "internal radius 0.8 mm, needs tool ≤ 0.8 mm radius" },
    { "kind": "face", "id": "f_undercut_slot", "note": "requires T-slot cutter; inaccessible by standard end mill" }
  ],
  "params_used": {
    "process": "cnc_machining",
    "material": "6061-T6 aluminium",
    "machine_axes": 3,
    "min_tool_radius_mm": 1.5,
    "max_tool_reach_mm": 50.0,
    "source": "shop tool library"
  },
  "geometry_metadata": {
    "representation": "B-Rep",
    "units": "mm",
    "preconditions": ["valid_closed_solid"]
  },
  "limitations": "Geometric DFM screen only; tool-path interference, chatter, and surface-finish achievability require CAM simulation."
}
```

## Review Checklist

- [ ] Material and machine DOF are explicit.
- [ ] Tool library (min/max diameter, reach) is stated.
- [ ] Internal corner radii reported with failing edge IDs and required tool.
- [ ] Pocket L/D ratios reported per pocket.
- [ ] Tool access checked per setup axis; required setups counted.
- [ ] Undercuts classified by required tool type, not just flagged as failures.
- [ ] Thin walls and floors reported with measured thickness and threshold source.
- [ ] Holes checked for standard size, depth/dia, and tolerance class.
- [ ] All thresholds labeled as from user spec or typical starting range.
