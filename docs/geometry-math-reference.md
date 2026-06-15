# Geometry Math Reference

Concise formulas used across the skills. Right-handed, column-vector convention unless noted. This is the shared reference; the `geometry-math` skill applies it to debugging.

## Vectors
- a = (ax, ay, az); |a| = √(ax²+ay²+az²); unit â = a/|a| (guard |a| > eps).

## Dot product
- a · b = ax·bx + ay·by + az·bz = |a||b|cosθ.
- Angle: θ = acos( clamp((a·b)/(|a||b|), −1, 1) ) — clamp prevents NaN from float drift.
- Projection of a onto unit b̂: (a·b̂) b̂.
- Sign of (n · p − d) tells which side of plane {x : n·x = d} point p is on.

## Cross product
- a × b = (ay bz − az by, az bx − ax bz, ax by − ay bx).
- |a × b| = |a||b|sinθ = parallelogram area. Direction by right-hand rule.
- Triangle (p0,p1,p2) normal: n = (p1−p0) × (p2−p0); area = ½|n|. Degenerate if |n| < eps.

## Plane equation
- Point-normal: n·(x − p0) = 0 ⇔ n·x = d, d = n·p0.
- Signed distance of q (unit n): s = n·q − d.

## Matrix transforms (column vectors)
- Rotation R: orthonormal, RᵀR = I, det(R) = +1. Apply: v′ = R v.
- Compose (R1 then R2): v′ = (R2 R1) v — right-to-left.
- det(R) = −1 ⇒ reflection (mirror): winding/normals flip.

## Homogeneous coordinates (4×4)
- Point (x,y,z,1); direction (x,y,z,0) (translation-immune).
- Affine M = [[R, t],[0,1]]. p_world = M_world←part · p_part.
- Chain: M_world←part = M_world←asm · M_asm←part (right-to-left).
- Rigid inverse: M⁻¹ = [[Rᵀ, −Rᵀt],[0,1]].

## Normals under transforms
- General linear part A: n′ = (A⁻¹)ᵀ n, then renormalize.
- Pure rotation: (R⁻¹)ᵀ = R, so normals use R directly. Inverse-transpose only matters under non-uniform scale/shear.

## Quaternions
- Unit q = (w,x,y,z), w = cos(θ/2), (x,y,z) = sin(θ/2)·axis; normalize before use.
- Compose: q2 * q1 (applies q1 then q2). Interpolate with slerp. To matrix: standard quaternion→R formula (see geometry-math/vector-matrix-reference.md).

## Tolerance comparison
```
almost_equal(a,b): |a−b| ≤ max(eps_abs, eps_rel·max(|a|,|b|))
points: dist² ≤ eps²   (avoid sqrt; compare squared)
directions: parallel if |â·b̂| > 1 − eps_ang; perpendicular if |â·b̂| < eps_ang
```
Tie eps to scale: `eps = max(floor, 1e-9 · bbox_diag)`.

For predicates that decide topology (orientation, coplanarity, side-of-plane,
inside/outside, boolean classification), prefer robust/exact predicates instead
of tolerance bands. See `skills/computational-geometry/cgal-reference.md` for
CGAL kernel choices and when to keep measurements approximate.

## Bounding boxes
- AABB: per-axis [min,max]. Overlap test: intervals overlap on all 3 axes. Cheap broad-phase; loose for rotated parts.
- OBB: box in a rotated frame (e.g., from covariance/PCA); tighter; overlap via Separating Axis Theorem (15 axes in 3D).

## Coordinate systems
- Right-handed: x × y = z (most CAD kernels, OpenGL, Three.js). Left-handed: DirectX. Converting flips one axis (a reflection → winding flip).
- Active transform moves the object; passive re-expresses the same point in a new frame. They are inverses — pick one, stay consistent.
- Up-axis: CAD often Z-up; glTF/Three.js Y-up — apply a consistent root transform.

## Unit conversion (length)
| in→mm | mm→in | m→mm | mm→m | ft→mm | mil→mm |
|---|---|---|---|---|---|
| ×25.4 | ×0.03937 | ×1000 | ×0.001 | ×304.8 | ×0.0254 |
Area scales by factor²; volume by factor³ (25.4³ ≈ 16387).

## Parametric curves & curvature (brief)
- C(u), tangent C′(u), unit tangent T = C′/|C′|.
- Plane-curve curvature κ = |C′ × C″| / |C′|³; radius = 1/κ.
- Surface: principal κ1,κ2; mean H = (κ1+κ2)/2; Gaussian K = κ1κ2. Needs exact derivatives — use the surface's analytic form / a kernel.
