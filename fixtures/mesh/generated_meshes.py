from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from pathlib import Path
from typing import Iterable

Point3 = tuple[float, float, float]
Face = tuple[int, int, int]


@dataclass(frozen=True)
class Mesh:
    name: str
    vertices: tuple[Point3, ...]
    faces: tuple[Face, ...]
    units: str = "mm"
    expected_volume: float | None = None
    expected_state: str = ""
    failure_mode: str = ""


def unit_cube(size_mm: float = 10.0) -> Mesh:
    """Return a watertight, manifold cube with outward winding."""
    s = float(size_mm)
    vertices: tuple[Point3, ...] = (
        (0.0, 0.0, 0.0),
        (s, 0.0, 0.0),
        (s, s, 0.0),
        (0.0, s, 0.0),
        (0.0, 0.0, s),
        (s, 0.0, s),
        (s, s, s),
        (0.0, s, s),
    )
    faces: tuple[Face, ...] = (
        (0, 2, 1),
        (0, 3, 2),
        (4, 5, 6),
        (4, 6, 7),
        (0, 1, 5),
        (0, 5, 4),
        (3, 7, 6),
        (3, 6, 2),
        (0, 4, 7),
        (0, 7, 3),
        (1, 2, 6),
        (1, 6, 5),
    )
    return Mesh(
        name="unit_cube_10mm",
        vertices=vertices,
        faces=faces,
        expected_volume=s**3,
        expected_state="watertight manifold cube",
    )


def open_cube(size_mm: float = 10.0) -> Mesh:
    """Return a cube with the top quad removed."""
    cube = unit_cube(size_mm)
    faces = cube.faces[:2] + cube.faces[4:]
    return Mesh(
        name="open_cube_missing_top",
        vertices=cube.vertices,
        faces=faces,
        expected_volume=None,
        expected_state="open shell with boundary edges",
        failure_mode="volume and point-in-solid checks must refuse this mesh",
    )


def duplicate_face_nonmanifold_cube(size_mm: float = 10.0) -> Mesh:
    """Return a cube with one duplicate face, creating non-manifold edges."""
    cube = unit_cube(size_mm)
    return Mesh(
        name="nonmanifold_cube_duplicate_face",
        vertices=cube.vertices,
        faces=cube.faces + (cube.faces[0],),
        expected_volume=None,
        expected_state="closed geometry with non-manifold duplicate face",
        failure_mode="edges of the duplicated triangle have incidence count 3",
    )


def flipped_face_cube(size_mm: float = 10.0) -> Mesh:
    """Return a watertight cube with one triangle wound inward."""
    cube = unit_cube(size_mm)
    first = cube.faces[0]
    faces = ((first[0], first[2], first[1]),) + cube.faces[1:]
    return Mesh(
        name="flipped_face_cube",
        vertices=cube.vertices,
        faces=faces,
        expected_volume=None,
        expected_state="watertight cube with inconsistent face winding",
        failure_mode="adjacent face orientations disagree, so normals are inconsistent",
    )


def add_degenerate_triangle(mesh: Mesh) -> Mesh:
    """Append one collinear zero-area triangle."""
    v0 = len(mesh.vertices)
    vertices = mesh.vertices + ((20.0, 0.0, 0.0), (21.0, 0.0, 0.0), (22.0, 0.0, 0.0))
    faces = mesh.faces + ((v0, v0 + 1, v0 + 2),)
    return Mesh(
        name=f"{mesh.name}_with_degenerate_triangle",
        vertices=vertices,
        faces=faces,
        expected_volume=None,
        expected_state="mesh with one zero-area triangle",
        failure_mode="normal and area code must skip or report the degenerate face",
    )


def unwelded_cube(size_mm: float = 10.0) -> Mesh:
    """Return a cube whose triangles use coincident but distinct vertices."""
    cube = unit_cube(size_mm)
    vertices: list[Point3] = []
    faces: list[Face] = []

    for face in cube.faces:
        start = len(vertices)
        vertices.extend(cube.vertices[index] for index in face)
        faces.append((start, start + 1, start + 2))

    return Mesh(
        name="unwelded_cube_per_triangle_vertices",
        vertices=tuple(vertices),
        faces=tuple(faces),
        expected_volume=cube.expected_volume,
        expected_state="geometrically closed cube with duplicated vertices",
        failure_mode="raw topology appears open until coincident vertices are welded",
    )


def weld_vertices(mesh: Mesh, eps_mm: float = 1e-7) -> Mesh:
    """Merge vertices whose coordinates are equal within eps_mm."""
    if eps_mm <= 0:
        raise ValueError("eps_mm must be positive")

    new_vertices: list[Point3] = []
    remap: dict[int, int] = {}
    buckets: dict[tuple[int, int, int], int] = {}

    for old_index, vertex in enumerate(mesh.vertices):
        key = _quantize(vertex, eps_mm)
        if key in buckets:
            remap[old_index] = buckets[key]
            continue
        remap[old_index] = len(new_vertices)
        buckets[key] = len(new_vertices)
        new_vertices.append(vertex)

    new_faces = tuple((remap[a], remap[b], remap[c]) for a, b, c in mesh.faces)
    return Mesh(
        name=f"{mesh.name}_welded",
        vertices=tuple(new_vertices),
        faces=new_faces,
        units=mesh.units,
        expected_volume=mesh.expected_volume,
        expected_state=f"welded {mesh.expected_state}",
        failure_mode=mesh.failure_mode,
    )


def write_ascii_stl(mesh: Mesh, path: str | Path, *, skip_degenerate: bool = False) -> None:
    """Write an inspectable ASCII STL. STL has no unit metadata.

    Degenerate triangles (zero-area faces whose normal would be (0,0,0)) are
    written with a zero-normal by default, which is technically invalid per the
    STL spec. Pass skip_degenerate=True to omit them entirely, or pre-filter with
    fixtures.mesh.generated_meshes (degenerate triangles are flagged by validate_mesh).
    Either way the caller should run validate_mesh before trusting any STL output.
    """
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)

    lines = [f"solid {mesh.name}"]
    for face in mesh.faces:
        normal = _face_normal(mesh.vertices[face[0]], mesh.vertices[face[1]], mesh.vertices[face[2]])
        if normal == (0.0, 0.0, 0.0):
            if skip_degenerate:
                continue
            # Zero normal signals a degenerate triangle; consumers that trust STL
            # normals will produce wrong shading or NaN-polluted results on this face.
        lines.append(f"  facet normal {normal[0]:.12g} {normal[1]:.12g} {normal[2]:.12g}")
        lines.append("    outer loop")
        for index in face:
            vertex = mesh.vertices[index]
            lines.append(f"      vertex {vertex[0]:.12g} {vertex[1]:.12g} {vertex[2]:.12g}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append(f"endsolid {mesh.name}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _quantize(vertex: Point3, eps: float) -> tuple[int, int, int]:
    return tuple(round(coord / eps) for coord in vertex)  # type: ignore[return-value]


def _face_normal(a: Point3, b: Point3, c: Point3) -> Point3:
    ab = _sub(b, a)
    ac = _sub(c, a)
    cross = _cross(ab, ac)
    length = sqrt(_dot(cross, cross))
    if length == 0.0:
        return (0.0, 0.0, 0.0)
    return (cross[0] / length, cross[1] / length, cross[2] / length)


def _sub(a: Point3, b: Point3) -> Point3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a: Point3, b: Point3) -> Point3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a: Point3, b: Point3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
