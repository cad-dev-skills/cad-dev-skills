# CAD Glossary

Terms used across the skill pack. Concise, engineer-facing.

## Representations
- **B-Rep (Boundary Representation):** a solid defined by exact surfaces bounded by trimmed edges plus topology (which faces/edges/vertices connect). Exact within kernel tolerance.
- **Mesh / tessellation:** a surface approximated by triangles (or polygons). Approximate; deviation set by tessellation tolerance.
- **Point cloud:** a set of 3D points, no connectivity.
- **CSG (Constructive Solid Geometry):** solids built from primitives via booleans; a modeling paradigm, often evaluated to B-Rep.
- **NURBS:** Non-Uniform Rational B-Spline; the general parametric curve/surface (control points, knots, weights).
- **Voxel:** a volumetric pixel; geometry sampled on a 3D grid.

## Topology
- **Vertex / Edge / Loop / Face / Shell / Solid:** the B-Rep hierarchy (0D point → 1D curve → ring of edges → bounded surface region → connected faces → enclosed volume).
- **Coedge / half-edge:** a directed use of an edge within one face's loop.
- **Manifold:** every edge shared by exactly two faces; no pathological junctions.
- **Non-manifold:** an edge shared by 1 (boundary) or ≥3 faces, or vertices joining otherwise-separate sheets.
- **Watertight:** closed, no gaps; encloses a volume (manifold + no boundary edges + closed components).
- **Open shell:** a face set with boundary edges; encloses no volume.

## Geometry quantities
- **Normal:** unit vector perpendicular to a surface; orientation matters (outward vs inward).
- **Winding order:** vertex ordering of a face (CW/CCW) that defines its normal direction.
- **Curvature:** rate of direction change; principal/mean/Gaussian for surfaces.
- **Centroid / center of mass:** average position (area- or volume-weighted).
- **Signed distance:** distance with sign indicating inside/outside.

## Tolerances
- **Geometric / modeling tolerance:** the kernel's "same point" threshold (e.g. 1e-6 mm).
- **Tessellation tolerance:** max chord/angle deviation of a mesh from the exact surface.
- **Manufacturing tolerance:** the dimensional/GD&T spec the physical part must meet.
- **eps (epsilon):** the numerical comparison tolerance in code; should be unit- and scale-aware.

## GD&T
- **Datum:** a reference (plane/axis/point) from which tolerances are measured.
- **Datum reference frame:** ordered datums (primary/secondary/tertiary) constraining degrees of freedom.
- **Tolerance zone:** the geometric region a feature must lie within (e.g., a Ø cylinder for position).
- **MMC / LMC / RFS:** Maximum / Least Material Condition / Regardless of Feature Size — modifiers affecting allowable tolerance.
- **FIM:** Full Indicator Movement (used to define runout).
- **Stack-up:** accumulation of tolerances across mating parts (worst-case or RSS).

## Manufacturing
- **Draft angle:** taper on faces so a molded/cast part releases from tooling.
- **Undercut:** a feature inaccessible along the tooling/pull direction.
- **Pull / parting / build direction:** the reference direction for molding (pull), the mold split (parting), or printing (build).
- **Sink mark:** surface depression over a thick section (molding).
- **Rib:** thin reinforcing web molded off a parent wall; its thickness and base mass affect sink risk.
- **Boss:** cylindrical stand-off or mounting feature; usually cored to avoid a heavy local mass.
- **Shutoff:** mold-steel closing face pair used to form holes or clips without a side action; checked separately from generic undercuts.
- **Wall thickness:** local material thickness; min/uniformity are manufacturability drivers.

## File formats
- **STEP / IGES:** neutral exact-geometry exchange formats.
- **Parasolid / ACIS:** commercial modeling kernels and their native formats.
- **STL / OBJ / PLY / 3MF / glTF:** mesh formats (3MF/glTF carry units; STL/OBJ do not).
- **JT:** lightweight format that can carry mesh, B-Rep, and PMI.
- **PMI:** Product Manufacturing Information (GD&T, annotations) embedded in a model.

## Algorithms / structures
- **AABB / OBB:** axis-aligned / oriented bounding box.
- **BVH / KD-tree / R-tree / octree:** spatial acceleration structures.
- **Broad phase / narrow phase:** cheap cull then exact test (collision/interference).
- **Robust predicate:** exact-sign geometric test (orient2d/3d, incircle) immune to float roundoff.
