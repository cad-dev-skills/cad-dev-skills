# GD&T & Tolerance Reference

Reference for `tolerance-gdt-review/SKILL.md`. Covers zone math, modifiers, and stack-up. Based on common ASME Y14.5 / ISO GPS concepts; consult the standard for authoritative detail.

## The three tolerances (never conflate)
| Name | What it bounds | Typical magnitude | Owner |
|---|---|---|---|
| Manufacturing/spec tolerance | the physical part vs design intent | ±0.05–0.5 mm, GD&T zones | the drawing/spec |
| Numerical/geometric eps (code) | "same point" in your algorithm | 1e-6 mm-ish | your software |
| Tessellation tolerance | facet vs exact surface | chord 0.001–0.1 mm | your mesher |
Rule: a verdict against the spec must use as-built/measured (or exact CAD) geometry, with code eps and tessellation error each at least ~10× smaller than the spec, or the result is untrustworthy.

## Tolerance-zone geometry
- **Flatness t:** all surface points lie between two parallel planes spaced t. Evaluate: min over plane orientations of (max signed dist − min signed dist) ≤ t. No datum.
- **Straightness t:** line elements within a 2-plane (or cylindrical Ø t for axes) zone.
- **Perpendicularity/Parallelism/Angularity t:** zone is two parallel planes (or Ø t cylinder for an axis) oriented relative to the datum; the controlled feature must fit inside. Datum required.
- **Position Ø t:** the feature axis/center must lie within a **cylinder of diameter t** centered on true position (defined by basic dims from datums). NOT a square — a ±(t/2) box wrongly accepts corners up to t/√2 ≈ 0.707·t from center.
- **Circular runout t:** for each cross-section, Full Indicator Movement about the datum axis ≤ t (controls roundness + coaxiality per slice).
- **Total runout t:** FIM over the entire surface ≤ t (adds cylindricity/taper control).
- **Profile of a surface t:** as-built surface within a band (bilateral t/2 each side, or unilateral) about the true profile; can reference datums.

## Material condition modifiers
- **RFS (Regardless of Feature Size):** tolerance is fixed; default for many controls.
- **MMC (Maximum Material Condition Ⓜ):** when the feature is at MMC (largest pin / smallest hole), the stated tolerance applies; as the feature departs toward LMC, a **bonus tolerance** = |actual size − MMC size| is added.
  - Example: hole Ø10.0–10.2, position Ø0.1 Ⓜ at MMC (Ø10.0). If actual hole = Ø10.2 (LMC), bonus = 0.2, so position tolerance = Ø0.3.
- **LMC (Ⓛ):** mirror logic at least material condition.
Code that ignores the modifier under-reports allowable tolerance (false fails) — implement the bonus when Ⓜ/Ⓛ is present.

## Datum reference frame (precedence)
- **Primary** (e.g., a plane): constrains 3 DOF (1 translation + 2 rotations) — established by 3 high points.
- **Secondary** (a line): constrains 2 more DOF — 2 points.
- **Tertiary** (a point): constrains the last DOF — 1 point.
Order A|B|C is not interchangeable; the frame is built in sequence. Evaluating a position/orientation tolerance without the correct frame gives wrong results.

## Tolerance stack-up
- **Worst-case (arithmetic):** total = Σ|individual tolerances|. Guarantees fit but is conservative/expensive.
- **Statistical (RSS):** total = √(Σ tolᵢ²), assuming independent, centered, normal distributions. Less conservative; risk of some out-of-spec assemblies. State assumptions.
- **Don't mix** methods in one stack. Track direction/sign of each contributor along the measurement axis.

```
Worst-case gap = nominal_gap − Σ (worst deviation toward closing the gap)
RSS gap variation = sqrt( Σ (tol_i/ k_i)^2 )   # choose k per assumed distribution
```

## Measurement uncertainty
- A measured value passes cleanly only if it is inside the spec limit by more than the expanded measurement uncertainty U. Within ±U of the limit → indeterminate (guard-banding). Report it; don't binary-classify.

## ASME Y14.5 vs ISO GPS — key divergences
Software that processes GD&T must know which standard applies; the two are **not equivalent**.

| Topic | ASME Y14.5 | ISO GPS |
|---|---|---|
| Datum model | Mating surface (RMB / CMB / BSC modifiers) | Actual datum feature contacted at minimum zone |
| Material condition | MMC ⓜ / LMC ⓛ / RFS (default) | Maximum material requirement ⓜ / least material requirement ⓛ — defined differently |
| Profile tolerance | Bilateral unless marked | Bilateral unless marked; ISO allows unequal distribution with UZ or OZ |
| Independency | Features associated by default | Independency principle (ISO 8015) — features are independent unless explicitly constrained |
| Straightness of surface | Same symbol, applies to surface elements | ISO distinguishes line straightness from axis straightness more explicitly |

For software validating tolerance callouts: identify the governing standard before implementing zone logic. Mixing ASME and ISO rules on the same callout gives wrong zone shapes or wrong bonus tolerances. When the drawing doesn't specify, ask — "GD&T" without a standard reference is underspecified.
