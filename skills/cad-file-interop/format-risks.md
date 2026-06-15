# CAD Format Risk Matrix

Reference for `cad-file-interop/SKILL.md`. "Carries" = the format can represent it; real-world support varies by exporter/importer.

## Capability matrix
| Format | Grade | Exact B-Rep | Mesh | Units | Assembly | Materials/Color | PMI/GD&T | Feature history |
|---|---|---|---|---|---|---|---|---|
| STEP (AP203) | engineering | ✅ | ➖ | ✅ | ✅ | partial | ❌ | ❌ |
| STEP (AP214) | engineering | ✅ | ➖ | ✅ | ✅ | ✅ | ❌ (use AP242) | ❌ |
| STEP (AP242) | engineering | ✅ | ➖ | ✅ | ✅ | ✅ | ✅ | partial |
| IGES | engineering | ✅ (often fragmented) | ➖ | ✅ (often ignored) | weak | partial | ❌ | ❌ |
| Parasolid (x_t/x_b) | engineering | ✅ | ➖ | ✅ | ✅ | partial | partial | ❌ |
| ACIS (sat/sab) | engineering | ✅ | ➖ | ✅ | ✅ | partial | partial | ❌ |
| JT | hybrid | ✅ (optional B-Rep) | ✅ | ✅ | ✅ | ✅ | ✅ (PMI) | ❌ |
| 3DM (Rhino) | engineering | ✅ (NURBS + meshes) | ✅ | ✅ | groups | ✅ | ❌ | partial (Grasshopper) |
| STL | visualization | ❌ | ✅ | ❌ | ❌ | ❌ (binary: per-tri color hack) | ❌ | ❌ |
| OBJ | visualization | ❌ | ✅ | ❌ | groups only | ✅ (mtl) | ❌ | ❌ |
| PLY | visualization | ❌ | ✅ | ❌ | ❌ | ✅ (vertex color) | ❌ | ❌ |
| glTF/GLB | visualization | ❌ | ✅ | ✅ (meters) | ✅ (scene graph) | ✅ (PBR) | ❌ | ❌ |
| 3MF | visualization+ | ❌ | ✅ | ✅ (mm) | ✅ | ✅ | ❌ (some print metadata) | ❌ |
| DXF | drafting | ❌ (mostly 2D) | limited | ✅ | blocks | layers | ❌ | ❌ |
| DWG | drafting | limited/proprietary | limited | ✅ | blocks | layers | ❌ | ❌ |

✅ = supported  ➖ = not the format's purpose  ❌ = not carried  partial = exporter-dependent

## Per-format gotchas
- **STEP:** faces may import unsewn → open shell. Always sew/heal + validate. Check header `LENGTH_UNIT`.
- **IGES:** the most fragmented; expect free surfaces, duplicates, curve-only entities. Healing is mandatory.
- **STL:** no units; stored facet normals often wrong/zero (recompute from winding); binary vs ASCII; huge for curved parts at fine tolerance.
- **OBJ:** units undefined; can store quads/ngons (triangulate carefully); .mtl is separate — easy to lose.
- **glTF/GLB:** Y-up by default and meters by default — a CAD pipeline that's Z-up/mm needs an axis+scale convert (axis swap is a reflection if done wrong → winding flip).
- **3MF:** modern STL replacement; mm by default, carries color/materials and a proper manifold spec — prefer over STL for printing when possible.
- **DXF/DWG:** treat as 2D drafting unless you've confirmed 3D content; DWG is proprietary (Autodesk) — use a licensed library (e.g., ODA) for reliable read.
- **JT:** can hold lightweight tessellation AND exact B-Rep AND PMI — check which LOD/representation you actually received.
- **3DM (Rhino/openNURBS):** open-source `openNURBS` SDK (McNeel) reads/writes NURBS B-Reps, meshes, and Rhino object attributes. Units and layers are stored per file; always read `ON_3dmUnitsAndTolerances` before computing. Grasshopper definitions are not embedded in 3DM geometry export — only the baked result is present.

## Tessellation tolerance on export (B-Rep → mesh)
Two knobs:
- **Chord (sag) deviation:** max distance between facet and true surface.
- **Angular deviation:** max angle between adjacent facet normals (controls smoothness on high-curvature areas).
Set both; record both. Typical mechanical display: chord ≈ 0.01–0.1 mm. Printing: tie chord to printer resolution. Too coarse → faceted holes/threads; too fine → giant files.

## Post-import validation checklist
- [ ] Entity counts non-zero and plausible.
- [ ] Bounding box size sane for the expected real part (catches unit bugs).
- [ ] Solid vs open shell determined (B-Rep) / watertight determined (mesh).
- [ ] Units confirmed/assumed-and-logged.
- [ ] Assembly structure preserved (if expected).
- [ ] Coordinate system / up-axis correct.

## Library notes
- **OpenCascade:** `STEPControl_Reader`, `IGESControl_Reader`, `StlAPI`, `RWGltf`. Healing via `ShapeFix_*`.
- **CadQuery / FreeCAD:** practical OpenCascade-based workflows for fixture generation, STEP export/import, and simple B-Rep validation. See `cadquery-freecad-workflows.md`.
- **Trimesh:** STL/OBJ/PLY/glTF/3MF load with `trimesh.load`; `.units`, `.convert_units()`.
- **Assimp:** broad mesh-format import (glTF/OBJ/FBX/…), not exact B-Rep.
- **pythonOCC:** Python bindings to OpenCascade for STEP/IGES + healing.
- **openNURBS / rhino3dm:** McNeel's open-source SDK for reading and writing 3DM files. `rhino3dm` is the Python wrapper; `opennurbs` is the C++ library. Neither requires a Rhino license.
