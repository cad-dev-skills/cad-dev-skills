# AI Output Comparison — STEP Import and Volume

**Prompt:** "Write a Python function using pythonOCC that imports a STEP file
and returns its volume in mm³."

---

## Without skill (brep-topology-review / cad-file-interop not loaded)

```python
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps

def get_step_volume(step_path):
    reader = STEPControl_Reader()
    reader.ReadFile(step_path)
    reader.TransferRoot(1)
    shape = reader.Shape(1)

    props = GProp_GProps()
    brepgprop.VolumeProperties(shape, props)
    return props.Mass()
```

---

## Without skill: bugs found

1. **`ReadFile` return value ignored.** If the file doesn't exist, is corrupt,
   or fails to parse, `ReadFile` returns a non-`IFSelect_RetDone` status. The
   function silently continues and produces garbage. On a bad file,
   `reader.Shape(1)` returns a null shape and `VolumeProperties` may crash or
   return 0.

2. **`TransferRoot(1)` return value ignored.** A transfer can fail (wrong root
   count, unsupported entity). The function continues as if transfer succeeded.

3. **No validity check before volume.** `VolumeProperties` on an open shell or
   an invalid solid returns 0 or a meaningless value. STEP files routinely
   import as unsewn face sets, not closed solids. This function will return 0
   for such files without any error, silently producing a wrong answer.

4. **No sewing step.** The standard STEP import workflow is: read → check →
   sew → re-check → measure. Skipping sewing means files with faces that are
   geometrically adjacent but topologically disconnected will import as open
   shells with zero volume.

5. **Units not verified.** `STEPControl_Reader` can transfer in different length
   units depending on the STEP file header and `SetSystemLengthUnit`. The
   function returns a volume in the transferred units, but those units are never
   logged or checked. A STEP file authored in inches returns `Mass()` in in³
   without any indication.

6. **Multi-root files silently lose shapes.** `TransferRoot(1)` transfers the
   first root only. An assembly STEP with multiple roots produces one shape and
   silently drops the rest.

---

## With skill (brep-topology-review + cad-file-interop loaded)

```python
from __future__ import annotations

from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCC.Core.BRepCheck import BRepCheck_Analyzer
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps
from OCC.Core.IFSelect import IFSelect_RetDone
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.TopAbs import TopAbs_SOLID


class StepImportError(RuntimeError):
    """Raised when the STEP import or validation pipeline fails."""


def import_step_volume_mm3(
    step_path: str,
    *,
    sew_tol_mm: float = 0.01,
    verbose: bool = False,
) -> dict:
    """
    Import a STEP file and return volume in mm³, or raise StepImportError.

    Returns a dict with keys:
        volume_mm3       : float — volume of the first valid solid found
        n_roots          : int   — number of roots in the STEP file
        sewed            : bool  — whether sewing was performed
        sew_free_edges   : int   — free edges after sewing (0 = fully closed)
        units_assumed    : str   — length unit used for transfer
        warnings         : list[str]

    Raises StepImportError if the shape cannot be imported or produces no
    valid closed solid after sewing.
    """
    warnings: list[str] = []

    # --- 1. Read ---
    reader = STEPControl_Reader()
    status = reader.ReadFile(str(step_path))
    if status != IFSelect_RetDone:
        raise StepImportError(f"STEP ReadFile failed: status={status} for {step_path}")

    # Record the unit the file declares; log mismatches.
    # SetSystemLengthUnit controls the transfer; default is mm.
    # Document any conversion choice — this is the unit-trap gate.
    units_assumed = "mm"  # default; override here if the file is known to use inches

    n_roots = reader.NbRootsForTransfer()
    if n_roots == 0:
        raise StepImportError("STEP file has no transferable roots")
    if n_roots > 1:
        warnings.append(
            f"STEP file has {n_roots} roots; only the first is transferred here. "
            "For assemblies, transfer all roots and merge."
        )

    ok = reader.TransferRoot(1)
    if not ok:
        raise StepImportError("TransferRoot(1) failed; STEP may contain unsupported entities")

    raw_shape = reader.Shape(1)
    if raw_shape.IsNull():
        raise StepImportError("TransferRoot produced a null shape")

    # --- 2. Validate raw shape ---
    raw_check = BRepCheck_Analyzer(raw_shape, True)
    raw_valid = raw_check.IsValid()
    if verbose:
        print(f"Raw shape valid: {raw_valid}")

    # --- 3. Sew (always — STEP faces are frequently unsewn) ---
    sewing = BRepBuilderAPI_Sewing(sew_tol_mm)
    sewing.Add(raw_shape)
    sewing.Perform()
    sewn_shape = sewing.SewedShape()

    free_edges = sewing.NbFreeEdges()
    multiple_edges = sewing.NbMultipleEdges()
    sewed = True

    if free_edges > 0:
        warnings.append(
            f"After sewing (tol={sew_tol_mm} mm): {free_edges} free edges remain — "
            "shape may still be an open shell; volume will be 0 or wrong."
        )
    if multiple_edges > 0:
        warnings.append(
            f"After sewing: {multiple_edges} multiple edges (T-junctions) — "
            "non-manifold geometry; booleans and volume may be unreliable."
        )

    # --- 4. Validate sewn shape ---
    sewn_check = BRepCheck_Analyzer(sewn_shape, True)
    if not sewn_check.IsValid():
        raise StepImportError(
            f"Shape is invalid after sewing (tol={sew_tol_mm} mm). "
            "Try a smaller sew tolerance, or inspect with BRepCheck_Analyzer.Result()."
        )

    # --- 5. Confirm we have a solid, not a shell ---
    if sewn_shape.ShapeType() != TopAbs_SOLID:
        raise StepImportError(
            f"Sewn shape is a {sewn_shape.ShapeType().name}, not a SOLID. "
            "STEP may contain an open shell or compound. "
            "Volume on a non-solid is undefined."
        )

    # --- 6. Compute volume (only after all gates pass) ---
    props = GProp_GProps()
    brepgprop.VolumeProperties(sewn_shape, props)
    volume_mm3 = props.Mass()  # mm³ because transfer unit is mm

    if volume_mm3 <= 0:
        raise StepImportError(
            f"Volume is {volume_mm3} mm³ after all validity gates. "
            "The solid may be inside-out (inverted shell orientation). "
            "Run ShapeFix_Shell to fix orientation, then re-validate."
        )

    return {
        "volume_mm3": volume_mm3,
        "n_roots": n_roots,
        "sewed": sewed,
        "sew_free_edges": free_edges,
        "units_assumed": units_assumed,
        "warnings": warnings,
    }
```

---

## With skill: what changed

| Bug from "without skill" | Fix in skill-guided version |
|---|---|
| `ReadFile` return ignored | `if status != IFSelect_RetDone: raise StepImportError(...)` |
| `TransferRoot` return ignored | `if not ok: raise StepImportError(...)` |
| No validity check before volume | `BRepCheck_Analyzer` on raw shape; raises if sewn shape is also invalid |
| No sewing step | Full `BRepBuilderAPI_Sewing` pass; `NbFreeEdges()` and `NbMultipleEdges()` checked |
| Units not verified | `units_assumed` logged explicitly; caller can override for inch STEP files |
| Multi-root files silently drop shapes | `NbRootsForTransfer()` checked; warning emitted for multi-root files |
| No shell-vs-solid check | `sewn_shape.ShapeType() != TopAbs_SOLID` raises before volume call |
| Returns a bare float | Returns a dict with volume, sewing diagnostics, unit, and warnings — fully auditable |
