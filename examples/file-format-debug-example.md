# Example: File-Format Debug (STEP imports with zero volume)

A `/cad-file-interop` + `/brep-topology-review` + `/cad-debugging-assistant` session diagnosing a STEP import that yields zero volume. Uses pythonOCC (OpenCascade).

## The prompt
> `/cad-file-interop My STEP file imports but reports zero volume. Diagnose.`

## Before (submitted code)
```python
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.GProp import GProp_GProps
from OCC.Core.BRepGProp import brepgprop_VolumeProperties

def step_volume(path):
    reader = STEPControl_Reader()
    reader.ReadFile(path)
    reader.TransferRoots()
    shape = reader.OneShape()
    props = GProp_GProps()
    brepgprop_VolumeProperties(shape, props)
    return props.Mass()      # volume for unit density
```

## Diagnosis (metadata-first)
```
Bug Debug Report
Symptom: volume == 0 for a part that clearly has volume.
Repro: the STEP file; pythonOCC version pinned. Deterministic.
Metadata at failure:
  - shape type: COMPOUND of FACES (not a SOLID!) -> no enclosed volume
  - BRepCheck_Analyzer: faces valid individually; shape is not a closed shell
  - boundary edges: many (faces imported unsewn)
  - units: STEP header LENGTH_UNIT = millimetre (ok)
First bad stage: import/transfer — faces transferred but never sewn into a solid.
Root cause: interop loss — STEP gave a face set; volume on an open shell is 0/undefined.
```

## After (corrected: sew, heal, validate, then measure)
```python
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.IFSelect import IFSelect_RetDone
from OCC.Core.TopAbs import TopAbs_SOLID, TopAbs_SHELL
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCC.Core.BRepCheck import BRepCheck_Analyzer
from OCC.Core.ShapeFix import ShapeFix_Shell, ShapeFix_Solid
from OCC.Core.GProp import GProp_GProps
from OCC.Core.BRepGProp import brepgprop_VolumeProperties

class PreconditionError(Exception): pass

def step_volume(path, *, sew_tol_mm=1e-3):
    reader = STEPControl_Reader()
    if reader.ReadFile(path) != IFSelect_RetDone:
        raise PreconditionError("STEP read failed")
    reader.TransferRoots()
    shape = reader.OneShape()

    # 1) bbox sanity (catch a unit surprise before trusting anything)
    #    ... compute Bnd_Box, compare to expected size ...

    # 2) sew faces into shell(s) with an explicit tolerance (mm)
    sew = BRepBuilderAPI_Sewing(sew_tol_mm)
    sew.Add(shape); sew.Perform()
    sewn = sew.SewedShape()

    # 3) heal + try to build a solid
    fix = ShapeFix_Shell(); fix.Init(_first_shell(sewn)); fix.Perform()
    solid = ShapeFix_Solid().SolidFromShell(fix.Shell())

    # 4) validate BEFORE measuring
    if not BRepCheck_Analyzer(solid).IsValid():
        raise PreconditionError("healed shape is still not a valid solid")
    if not _has_subshape(solid, TopAbs_SOLID):
        raise PreconditionError("no closed solid after sewing; open shell remains")

    # 5) now volume is meaningful
    props = GProp_GProps()
    brepgprop_VolumeProperties(solid, props)
    return {"volume_mm3": props.Mass(),
            "limitations": "exact within kernel tolerance; sewn at "
                           f"{sew_tol_mm} mm"}

def _has_subshape(shape, kind):
    return TopExp_Explorer(shape, kind).More()
def _first_shell(shape):
    exp = TopExp_Explorer(shape, TopAbs_SHELL); return exp.Current()
```

## The general lesson
A successful STEP *read* is not a valid *solid*. The interop reality: faces frequently arrive unsewn, so you must **sew → heal → validate → then measure**. The zero volume wasn't a `brepgprop` bug — it was correctly reporting that an open shell encloses no volume.

## Debugging checklist that found it (from debugging-playbook.md)
1. Probe metadata first: shape type (COMPOUND/FACES vs SOLID), boundary edges, validity, units.
2. Recognize the fingerprint: volume = 0 → open shell / not a closed solid.
3. Fix the cause (sewing/healing), not the symptom (don't fake a number).
4. Gate the measurement on validity; raise on invalid input.

## Related
- `cad-file-interop/format-risks.md` — STEP import always needs sew/heal + validate.
- `brep-topology-review/brep-reference.md` — open shell vs closed solid; STEP risk table.
- `cad-debugging-assistant/debugging-playbook.md` — metadata probe + symptom→cause table.
