# Example: DFM Check (injection-molding rule set)

A `/dfm-manufacturing-checks` review of an injection-molding feasibility rule
set. The point is to turn hardcoded "moldable" judgments into deterministic,
located checks with explicit process assumptions.

## The prompt

> `/dfm-manufacturing-checks Review this injection-molding feasibility rule set.`

## Before (submitted code)

```python
def is_moldable(part):
    if min_wall(part) < 1.0:
        return False
    if max_draft_needed(part) > 0:        # any vertical-ish face
        return False
    return True                           # otherwise: moldable
```

## Findings

```
DFM Report - is_moldable  (Process: injection molding)
[CRITICAL] Returns a hard "moldable" boolean. Manufacturability depends on resin,
  wall targets, draft requirements, pull direction, parting-line assumptions, and
  side-action/shutoff allowances. Output measured-vs-threshold per rule instead.
[CRITICAL] min_wall < 1.0 has no units or threshold source. 1.0 mm may be plausible
  for some resins and wrong for others.
[CRITICAL] No pull direction or core/cavity side assignment. Draft, shutoff, and
  undercut checks are direction-relative and parting-line-relative.
[WARN] No wall-uniformity or thick-section check, so sink/warp risk is invisible.
[WARN] No rib checks: rib thickness ratio, height, draft, spacing, and base
  thickening are not measured.
[WARN] No boss checks: cored-hole state, wall ratio, base thickening, and support
  ribs/gussets are not measured.
[WARN] No shutoff check. Side holes/clips may be feasible with shutoffs, but only
  if shutoff angle, land width, knife-edge risk, and mold-half access pass.
[WARN] No undercut classification against the actual parting line, side actions,
  lifters, or accepted shutoffs.
[WARN] No locations reported; failures are not traceable in a viewer.
Note: thresholds are manufacturing inputs; geometry must be verified deterministically.
```

## After (corrected structure)

```python
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RuleResult:
    rule: str
    verdict: str                         # "pass" | "fail" | "warning" | "not_applicable"
    measured_value: Any
    threshold: Any
    units: str
    locations: list[dict] = field(default_factory=list)
    params_used: dict[str, Any] = field(default_factory=dict)
    limitations: str = ""


def molding_dfm_report(
    part,
    *,
    material: str,
    nominal_wall_mm: float,
    min_wall_mm: float,
    max_wall_mm: float,
    wall_variation_pct: float,
    draft_min_deg: float,
    pull_dir: tuple[float, float, float],
    parting_assumption: dict,
    side_actions: list[dict] | None = None,
    rib_thickness_ratio_max: float = 0.60,
    boss_wall_ratio_max: float = 0.60,
    thick_section_ratio_max: float = 2.0,
    shutoff_min_angle_deg: float = 3.0,
    tol_mm: float = 0.01,
    tol_deg: float = 0.1,
) -> dict:
    """Thresholds are inputs from the material/tooling spec or labeled defaults.
    Each measurement routes to a deterministic validator; this function only
    assembles per-rule results."""
    common = {
        "process": "injection_molding",
        "material": material,
        "pull_dir": pull_dir,
        "parting_assumption": parting_assumption,
        "side_actions": side_actions or [],
        "tol_mm": tol_mm,
        "tol_deg": tol_deg,
    }
    results: list[RuleResult] = []

    # 1) Wall thickness and uniformity.
    wall = measure_wall_thickness_map(part, tolerance_mm=tol_mm)
    results.append(RuleResult(
        "min_wall",
        "pass" if wall.min_mm >= min_wall_mm - tol_mm else "fail",
        wall.min_mm,
        min_wall_mm,
        "mm",
        [{"kind": "point", "id": "min_wall", "point": wall.min_point_mm}],
        {**common, "nominal_wall_mm": nominal_wall_mm},
        "Sampled thickness map; local thin spots between samples may be missed.",
    ))
    results.append(RuleResult(
        "max_wall",
        "pass" if wall.max_mm <= max_wall_mm + tol_mm else "fail",
        wall.max_mm,
        max_wall_mm,
        "mm",
        wall.max_locations,
        common,
        "Use B-Rep or state mesh tessellation error for tight wall limits.",
    ))
    results.append(RuleResult(
        "wall_uniformity",
        "pass" if wall.variation_pct <= wall_variation_pct else "fail",
        wall.variation_pct,
        wall_variation_pct,
        "%",
        wall.high_variation_locations,
        {**common, "formula": "(max - nominal) / nominal * 100"},
    ))

    # 2) Sink-risk screen from thick clusters and feature bases.
    sink = find_sink_risk_regions(
        part,
        nominal_wall_mm=nominal_wall_mm,
        max_ratio=thick_section_ratio_max,
    )
    results.append(RuleResult(
        "sink_risk",
        "warning" if sink.regions else "pass",
        {"max_thick_section_ratio": sink.max_ratio},
        {"max_thick_section_ratio": thick_section_ratio_max},
        "mixed",
        sink.regions,
        common,
        "Geometry-only risk screen; not mold-flow, packing, or cooling simulation.",
    ))

    # 3) Draft against pull direction and assigned core/cavity side.
    draft = measure_signed_draft(
        part,
        pull_dir=pull_dir,
        parting_assumption=parting_assumption,
        excluded_face_classes=["shutoff", "parting", "side_action"],
    )
    results.append(RuleResult(
        "draft",
        "pass" if draft.min_deg >= draft_min_deg - tol_deg else "fail",
        draft.min_deg,
        draft_min_deg,
        "deg",
        draft.failing_faces,
        common,
        "Curved faces evaluated per region; draft sign depends on side assignment.",
    ))

    # 4) Ribs: wall ratio, height/spacing, sidewall draft, root/base mass.
    ribs = inspect_ribs(part, nominal_wall_mm=nominal_wall_mm, pull_dir=pull_dir)
    results.append(RuleResult(
        "ribs",
        "pass" if ribs.max_thickness_ratio <= rib_thickness_ratio_max and not ribs.sink_risk_locations else "fail",
        {
            "max_thickness_ratio": ribs.max_thickness_ratio,
            "max_height_mm": ribs.max_height_mm,
            "min_draft_deg": ribs.min_draft_deg,
        },
        {"max_thickness_ratio": rib_thickness_ratio_max},
        "mixed",
        ribs.failing_locations + ribs.sink_risk_locations,
        common,
        "Feature recognition may confuse ribs, gussets, and walls; ambiguous features are reported.",
    ))

    # 5) Bosses: cored state, boss wall ratio, support, and base sink risk.
    bosses = inspect_bosses(part, nominal_wall_mm=nominal_wall_mm)
    results.append(RuleResult(
        "bosses",
        "pass" if bosses.max_wall_ratio <= boss_wall_ratio_max and not bosses.solid_bosses else "fail",
        {
            "max_wall_ratio": bosses.max_wall_ratio,
            "solid_boss_count": len(bosses.solid_bosses),
            "unsupported_boss_count": len(bosses.unsupported_bosses),
        },
        {"max_wall_ratio": boss_wall_ratio_max, "solid_boss_count": 0},
        "mixed",
        bosses.failing_locations,
        common,
        "Screw, insert, and load adequacy require mechanical requirements beyond geometry DFM.",
    ))

    # 6) Shutoffs: angle, land width, knife-edge risk, and mold-half reachability.
    shutoffs = inspect_shutoffs(
        part,
        pull_dir=pull_dir,
        parting_assumption=parting_assumption,
    )
    results.append(RuleResult(
        "shutoffs",
        "pass" if shutoffs.min_angle_deg >= shutoff_min_angle_deg - tol_deg and not shutoffs.knife_edges else "fail",
        {
            "min_angle_deg": shutoffs.min_angle_deg,
            "knife_edge_count": len(shutoffs.knife_edges),
        },
        {"min_angle_deg": shutoff_min_angle_deg, "knife_edge_count": 0},
        "mixed",
        shutoffs.failing_locations,
        common,
        "Tool steel strength and wear are screened geometrically, not certified.",
    ))

    # 7) Undercuts classified by primary pull, side actions, lifters, and shutoffs.
    undercuts = classify_undercuts(
        part,
        pull_dir=pull_dir,
        parting_assumption=parting_assumption,
        side_actions=side_actions or [],
        accepted_shutoffs=shutoffs.accepted,
    )
    results.append(RuleResult(
        "undercuts",
        "pass" if not undercuts.primary_pull_failures else "fail",
        {
            "primary_pull_failure_count": len(undercuts.primary_pull_failures),
            "side_action_count": len(undercuts.side_action_regions),
            "shutoff_count": len(undercuts.shutoff_regions),
            "ambiguous_count": len(undercuts.ambiguous_regions),
        },
        {"primary_pull_failure_count": 0},
        "count",
        undercuts.primary_pull_failures + undercuts.ambiguous_regions,
        common,
        "Undercut acceptability depends on the supplied tooling assumptions.",
    ))

    return {
        "process": "injection_molding",
        "material": material,
        "geometry_metadata": {
            "units": "mm",
            "representation": "B-Rep preferred",
            "preconditions": ["valid_closed_solid"],
        },
        "rules": results,
        "limitations": (
            "Per-rule DFM screen only; no overall moldable verdict; "
            "thresholds must come from the material/tooling spec."
        ),
    }
```

## What changed (and why)

- **No boolean "moldable."** The report lists each rule's measured value against
  its threshold; the process engineer decides.
- **Thresholds are parameters**, sourced from the material/tooling spec or clearly
  labeled defaults.
- **Pull direction and parting-line assumptions are required** for draft, shutoff,
  and undercut checks.
- **Wall thickness and sink risk are separate.** Passing minimum wall does not
  mean thick rib/boss bases are low risk.
- **Ribs and bosses are measured features**, not labels: wall ratio, height,
  draft, spacing/support, and base thickening are reported with locations.
- **Shutoffs are checked separately from undercuts** because a good shutoff can
  remove a side action, while a bad one is a tool-steel and wear risk.
- **Locations are reported**, so each failure can be traced in a viewer.

## Typical starting ranges (label as non-authoritative)

From `dfm-checklist.md` and `injection-molding-checks.md`: draft often starts
around 0.5-2 deg per side, textured/deep faces often need more, nominal wall is
resin-specific, rib and boss walls are often reviewed around 0.5-0.6x nominal
wall, and shutoff angles are commonly discussed around 3-5 deg. Always confirm
against the real resin, mold, finish, and toolmaker standard.
