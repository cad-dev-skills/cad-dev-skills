# AI Output Comparison — Position Tolerance Check

**Prompt:** "Write a Python function that checks whether a hole center is within
its GD&T position tolerance. The nominal position is given as (x_nom, y_nom),
the measured position is (x_meas, y_meas), and the position tolerance is
diameter t."

---

## Without skill (tolerance-gdt-review not loaded)

```python
def check_position_tolerance(x_meas, y_meas, x_nom, y_nom, t):
    dx = x_meas - x_nom
    dy = y_meas - y_nom
    return abs(dx) <= t / 2 and abs(dy) <= t / 2
```

---

## Without skill: bugs found

1. **Wrong tolerance zone shape.** GD&T position tolerance `⌀t` defines a
   **cylindrical zone of diameter t**, not a square box. The function checks
   `|dx| ≤ t/2 and |dy| ≤ t/2`, which is a square zone of side `t`. The square
   zone's corners are `t/√2 ≈ 0.707·t` from the centre — so a hole displaced
   0.70·t diagonally **wrongly passes** this function but fails the actual spec.

2. **No units.** All four coordinates and `t` are dimensionless numbers. There
   is no way to tell whether they are in mm or inches. The threshold is not
   documented.

3. **No datum reference frame.** The function checks deviation in XY, but GD&T
   position requires the measurement to be made relative to the datum reference
   frame established in the drawing (primary/secondary/tertiary datums constrain
   DOF in sequence). Without establishing the datum frame, the axes `x` and `y`
   here are undefined.

4. **No MMC/LMC modifier handling.** If the drawing callout includes `Ⓜ` (maximum
   material condition), the allowed zone diameter increases by the bonus
   `|actual_size - MMC_size|`. The function ignores this, under-reporting
   allowable tolerance and producing false fails.

5. **Bare `bool` return.** No measured deviation reported, no threshold recorded,
   no information about what zone was checked. The result cannot be audited.

6. **No measurement uncertainty handling.** A measured value that falls within
   the zone by less than the measurement uncertainty is *indeterminate* — it
   should be reported as such, not hard-classified as pass.

---

## With skill (tolerance-gdt-review loaded)

```python
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class PositionResult:
    verdict: str              # "pass" | "fail" | "indeterminate" | "error"
    deviation_mm: float | None
    zone_diameter_mm: float   # actual zone used (includes MMC bonus if applicable)
    stated_tolerance_mm: float
    mmc_bonus_mm: float       # 0.0 if RFS or no modifier
    units: str                # always "mm" here
    zone_shape: str           # always "cylindrical_diameter"
    measurement_uncertainty_mm: float
    params_used: dict
    note: str = ""


def check_position_tolerance(
    *,
    x_meas_mm: float,
    y_meas_mm: float,
    x_nom_mm: float,
    y_nom_mm: float,
    tolerance_diameter_mm: float,
    modifier: str = "RFS",              # "RFS" | "MMC" | "LMC"
    actual_feature_size_mm: float | None = None,
    mmc_size_mm: float | None = None,
    lmc_size_mm: float | None = None,
    measurement_uncertainty_mm: float = 0.0,
    datum_frame_established: bool = True,
) -> PositionResult:
    """
    Check GD&T position tolerance per ASME Y14.5 — cylindrical zone.

    Parameters
    ----------
    x_meas_mm, y_meas_mm    : measured feature axis location in datum frame, mm.
    x_nom_mm,  y_nom_mm     : true position (from basic dims) in datum frame, mm.
    tolerance_diameter_mm   : the ⌀ value from the feature control frame, mm.
    modifier                : "RFS" (default), "MMC" Ⓜ, or "LMC" Ⓛ.
    actual_feature_size_mm  : required when modifier is MMC or LMC.
    mmc_size_mm             : MMC size of the feature (largest pin / smallest hole).
    lmc_size_mm             : LMC size of the feature (smallest pin / largest hole).
    measurement_uncertainty_mm : expanded uncertainty U; triggers indeterminate near limit.
    datum_frame_established : caller must confirm the datum reference frame was
                              established in the correct primary/secondary/tertiary
                              order before calling this function.
    """
    if tolerance_diameter_mm <= 0:
        raise ValueError(f"tolerance_diameter_mm must be positive, got {tolerance_diameter_mm}")

    if not datum_frame_established:
        return PositionResult(
            verdict="error",
            deviation_mm=None,
            zone_diameter_mm=tolerance_diameter_mm,
            stated_tolerance_mm=tolerance_diameter_mm,
            mmc_bonus_mm=0.0,
            units="mm",
            zone_shape="cylindrical_diameter",
            measurement_uncertainty_mm=measurement_uncertainty_mm,
            params_used={},
            note="Datum reference frame must be established before evaluating position.",
        )

    # --- Compute MMC/LMC bonus if applicable ---
    mmc_bonus_mm = 0.0
    if modifier == "MMC":
        if actual_feature_size_mm is None or mmc_size_mm is None:
            return PositionResult(
                verdict="error",
                deviation_mm=None,
                zone_diameter_mm=tolerance_diameter_mm,
                stated_tolerance_mm=tolerance_diameter_mm,
                mmc_bonus_mm=0.0,
                units="mm",
                zone_shape="cylindrical_diameter",
                measurement_uncertainty_mm=measurement_uncertainty_mm,
                params_used={"modifier": modifier},
                note="actual_feature_size_mm and mmc_size_mm required for MMC evaluation.",
            )
        # Bonus = departure from MMC toward LMC
        mmc_bonus_mm = max(0.0, abs(actual_feature_size_mm - mmc_size_mm))
    elif modifier == "LMC":
        if actual_feature_size_mm is None or lmc_size_mm is None:
            return PositionResult(
                verdict="error",
                deviation_mm=None,
                zone_diameter_mm=tolerance_diameter_mm,
                stated_tolerance_mm=tolerance_diameter_mm,
                mmc_bonus_mm=0.0,
                units="mm",
                zone_shape="cylindrical_diameter",
                measurement_uncertainty_mm=measurement_uncertainty_mm,
                params_used={"modifier": modifier},
                note="actual_feature_size_mm and lmc_size_mm required for LMC evaluation.",
            )
        mmc_bonus_mm = max(0.0, abs(actual_feature_size_mm - lmc_size_mm))

    effective_diameter_mm = tolerance_diameter_mm + mmc_bonus_mm
    effective_radius_mm = effective_diameter_mm / 2.0

    # --- Cylindrical zone check: √(dx² + dy²) ≤ effective_diameter / 2 ---
    dx = x_meas_mm - x_nom_mm
    dy = y_meas_mm - y_nom_mm
    deviation_mm = math.sqrt(dx * dx + dy * dy)

    margin_mm = effective_radius_mm - deviation_mm

    # --- Verdict with measurement uncertainty guard-banding ---
    if margin_mm >= measurement_uncertainty_mm:
        verdict = "pass"
    elif margin_mm <= -measurement_uncertainty_mm:
        verdict = "fail"
    else:
        # Within ±U of the zone boundary — indeterminate
        verdict = "indeterminate"

    return PositionResult(
        verdict=verdict,
        deviation_mm=deviation_mm,
        zone_diameter_mm=effective_diameter_mm,
        stated_tolerance_mm=tolerance_diameter_mm,
        mmc_bonus_mm=mmc_bonus_mm,
        units="mm",
        zone_shape="cylindrical_diameter",
        measurement_uncertainty_mm=measurement_uncertainty_mm,
        params_used={
            "modifier": modifier,
            "actual_feature_size_mm": actual_feature_size_mm,
            "mmc_size_mm": mmc_size_mm,
            "lmc_size_mm": lmc_size_mm,
            "datum_frame_established": datum_frame_established,
        },
        note=(
            f"deviation={deviation_mm:.4f} mm vs zone_radius={effective_radius_mm:.4f} mm; "
            f"margin={margin_mm:.4f} mm"
            + (f"; MMC bonus={mmc_bonus_mm:.4f} mm" if mmc_bonus_mm > 0 else "")
        ),
    )
```

---

## With skill: what changed

| Bug from "without skill" | Fix in skill-guided version |
|---|---|
| Square tolerance zone (`abs(dx) ≤ t/2 and abs(dy) ≤ t/2`) | Cylindrical zone: `√(dx²+dy²) ≤ effective_diameter/2` — matches ASME Y14.5 |
| No units | All parameters explicitly `_mm`; units returned in result |
| No datum frame | `datum_frame_established` parameter required; returns error if False |
| No MMC/LMC bonus | Full `modifier` + `actual_feature_size_mm` + bonus calculation per ASME Y14.5 |
| Bare `bool` return | `PositionResult` with `deviation_mm`, `zone_diameter_mm`, `mmc_bonus_mm`, `verdict` |
| No measurement uncertainty | `measurement_uncertainty_mm` guard-bands the verdict; `indeterminate` near the limit |
