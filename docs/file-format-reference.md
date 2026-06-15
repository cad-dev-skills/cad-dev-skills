# File Format Reference

Quick reference for CAD format capabilities and conversion risk. Full detail in `skills/cad-file-interop/format-risks.md`.

## Grade at a glance
- **Engineering-grade (exact B-Rep):** STEP, IGES, Parasolid (x_t/x_b), ACIS (sat), JT (optional B-Rep), 3DM (Rhino/openNURBS — NURBS + meshes).
- **Visualization-grade (mesh):** STL, OBJ, PLY, glTF/GLB, 3MF.
- **Drafting (mostly 2D):** DXF, DWG.

## Capability summary
| Format | Exact B-Rep | Mesh | Units | Assembly | Materials | PMI/GD&T | History |
|---|---|---|---|---|---|---|---|
| STEP AP203 | ✅ | ➖ | ✅ | ✅ | partial | ❌ | ❌ |
| STEP AP214 | ✅ | ➖ | ✅ | ✅ | ✅ | partial | ❌ |
| STEP AP242 | ✅ | ➖ | ✅ | ✅ | ✅ | ✅ | partial |
| IGES | ✅* | ➖ | ✅† | weak | partial | ❌ | ❌ |
| Parasolid | ✅ | ➖ | ✅ | ✅ | partial | partial | ❌ |
| ACIS | ✅ | ➖ | ✅ | ✅ | partial | partial | ❌ |
| JT | ✅(opt) | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| 3DM (Rhino) | ✅(NURBS) | ✅ | ✅ | groups | ✅ | ❌ | partial‡ |
| STL | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| OBJ | ❌ | ✅ | ❌ | groups | ✅(mtl) | ❌ | ❌ |
| PLY | ❌ | ✅ | ❌ | ❌ | ✅(vtx) | ❌ | ❌ |
| glTF/GLB | ❌ | ✅ | ✅(m) | ✅ | ✅(PBR) | ❌ | ❌ |
| 3MF | ❌ | ✅ | ✅(mm) | ✅ | ✅ | ❌ | ❌ |
| DXF | ❌ | limited | ✅ | blocks | layers | ❌ | ❌ |
| DWG | limited | limited | ✅ | blocks | layers | ❌ | ❌ |

✅ supported ➖ not the format's purpose ❌ not carried · *IGES often fragmented †often ignored ‡Grasshopper parametric history is not in the 3DM geometry; only baked results export

## Top conversion traps
1. **STL/OBJ have no units** — assume + log; a part can land 25.4× or 1000× off. Sanity-check the bounding box.
2. **Mesh → exact is reconstruction**, not conversion — approximate, deviation must be reported.
3. **STEP/IGES import ≠ valid solid** — faces may be unsewn (open shell, zero volume). Sew/heal, then validate.
4. **glTF defaults to meters + Y-up** — a mm/Z-up pipeline needs an explicit scale + axis transform (wrong axis swap = reflection = winding flip).
5. **PMI/GD&T survives only in STEP AP242 / JT** — most paths drop it.
6. **Assembly structure flattens** when exporting to single-mesh formats (STL).
7. **Tessellation tolerance (chord + angle)** must be chosen and recorded on every B-Rep→mesh export.

## Post-import validation checklist
- [ ] Entity counts non-zero / plausible.
- [ ] Bounding-box size matches the real part (unit check).
- [ ] Solid vs open shell (B-Rep) / watertight (mesh) determined.
- [ ] Units confirmed or assumed-and-logged.
- [ ] Up-axis / coordinate system correct.
- [ ] Assembly hierarchy preserved (if expected).

## Library quick map
- **OpenCascade / pythonOCC:** STEP, IGES, STL, glTF read/write; `ShapeFix_*` healing; `BRepCheck_Analyzer`. See `skills/brep-topology-review/opencascade-pythonocc-reference.md`.
- **CadQuery / FreeCAD:** OpenCascade-based fixture generation, STEP export/import, and simple B-Rep validation workflows. See `skills/cad-file-interop/cadquery-freecad-workflows.md`.
- **CGAL:** exact predicates, triangle mesh processing, AABB trees, self-intersection checks, and Nef polyhedron booleans for mesh/polyhedral workflows. Not a STEP/NURBS B-Rep healer. See `skills/computational-geometry/cgal-reference.md`.
- **Trimesh:** STL/OBJ/PLY/glTF/3MF via `trimesh.load`; `.units`, `.convert_units()`.
- **Assimp:** broad mesh-format import (not exact B-Rep).
- **ODA / Teigha:** DWG/DXF (licensed).
- **rhino3dm / openNURBS:** 3DM read/write. `rhino3dm` is the pip-installable Python wrapper; `opennurbs` is the C++ library. No Rhino license required.
