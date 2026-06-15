from __future__ import annotations

from collections import defaultdict
from math import sqrt
from typing import Iterable

from fixtures.mesh import Mesh, weld_vertices
from mesh_contract import Issue, Location, ValidatorResult

Point3 = tuple[float, ...]
Edge = tuple[int, int]


class PreconditionError(ValueError):
    """Raised when a dependent measurement is requested on invalid geometry."""


def validate_mesh(mesh: Mesh, *, eps_mm: float = 1e-7) -> ValidatorResult:
    if eps_mm <= 0:
        raise ValueError("eps_mm must be positive")

    bbox_min, bbox_max = _bbox(mesh.vertices)
    bbox_size = tuple(bbox_max[i] - bbox_min[i] for i in range(3))
    bbox_diag = sqrt(sum(length * length for length in bbox_size))
    duplicate_groups = _duplicate_vertex_groups(mesh.vertices, eps_mm)
    degenerate_faces = _degenerate_faces(mesh, eps_mm)
    edge_counts = _edge_counts(mesh.faces)
    inconsistent_edges = _inconsistent_orientation_edges(mesh.faces)
    boundary_edges = tuple(edge for edge, count in edge_counts.items() if count == 1)
    nonmanifold_edges = tuple(edge for edge, count in edge_counts.items() if count > 2)
    signed_volume = _signed_volume(mesh)

    issues: list[Issue] = []
    locations: list[Location] = []

    if duplicate_groups:
        duplicate_locations = tuple(
            Location("vertex", group[1], mesh.vertices[group[1]], f"duplicates vertex {group[0]}")
            for group in duplicate_groups
        )
        issues.append(
            Issue(
                "critical",
                "duplicate_vertices",
                "Coincident vertices must be welded before topology checks.",
                duplicate_locations[:10],
            )
        )
        locations.extend(duplicate_locations[:10])

    if degenerate_faces:
        degenerate_locations = tuple(Location("face", index) for index in degenerate_faces)
        issues.append(
            Issue(
                "critical",
                "degenerate_faces",
                "Zero-area or near-zero-area triangles make normals and topology fragile.",
                degenerate_locations[:10],
            )
        )
        locations.extend(degenerate_locations[:10])

    if boundary_edges:
        boundary_locations = tuple(Location("edge", edge) for edge in boundary_edges)
        issues.append(
            Issue(
                "critical",
                "boundary_edges",
                "Boundary edges mean the mesh is open and volume is undefined.",
                boundary_locations[:10],
            )
        )
        locations.extend(boundary_locations[:10])

    if nonmanifold_edges:
        nonmanifold_locations = tuple(Location("edge", edge) for edge in nonmanifold_edges)
        issues.append(
            Issue(
                "critical",
                "nonmanifold_edges",
                "Edges incident to more than two faces are non-manifold.",
                nonmanifold_locations[:10],
            )
        )
        locations.extend(nonmanifold_locations[:10])

    if inconsistent_edges:
        inconsistent_locations = tuple(Location("edge", edge) for edge in inconsistent_edges)
        issues.append(
            Issue(
                "critical",
                "inconsistent_winding",
                "Adjacent faces use inconsistent edge orientation; recompute/fix normals before measurement.",
                inconsistent_locations[:10],
            )
        )
        locations.extend(inconsistent_locations[:10])

    measured = {
        "duplicate_vertex_groups": len(duplicate_groups),
        "degenerate_faces": len(degenerate_faces),
        "boundary_edges": len(boundary_edges),
        "nonmanifold_edges": len(nonmanifold_edges),
        "inconsistent_winding_edges": len(inconsistent_edges),
    }
    threshold = {
        "duplicate_vertex_groups": 0,
        "degenerate_faces": 0,
        "boundary_edges": 0,
        "nonmanifold_edges": 0,
        "inconsistent_winding_edges": 0,
    }
    metadata = {
        "mesh_name": mesh.name,
        "representation": "triangle_mesh",
        "vertex_count": len(mesh.vertices),
        "face_count": len(mesh.faces),
        "bbox_min": bbox_min,
        "bbox_max": bbox_max,
        "bbox_size": bbox_size,
        "bbox_diag": bbox_diag,
        "units": mesh.units,
        "signed_volume": signed_volume,
        "absolute_volume": abs(signed_volume),
    }

    return ValidatorResult(
        verdict="fail" if issues else "pass",
        measured_value=measured,
        threshold=threshold,
        units="mixed",
        locations=tuple(locations),
        params_used={"eps_mm": eps_mm},
        geometry_metadata=metadata,
        limitations=(
            "Self-intersection is not checked in this minimal example; "
            "mesh measurements carry source tessellation error."
        ),
        issues=tuple(issues),
    )


def volume_result_strict(mesh: Mesh, *, eps_mm: float = 1e-7, weld: bool = True) -> ValidatorResult:
    checked_mesh = weld_vertices(mesh, eps_mm=eps_mm) if weld else mesh
    topology = validate_mesh(checked_mesh, eps_mm=eps_mm)
    if topology.verdict != "pass":
        issue_codes = ", ".join(issue.code for issue in topology.issues)
        raise PreconditionError(f"volume requires watertight manifold mesh; blocking issues: {issue_codes}")

    volume = abs(_signed_volume(checked_mesh))
    metadata = dict(topology.geometry_metadata)
    metadata["welded_before_volume"] = weld

    return ValidatorResult(
        verdict="pass",
        measured_value=volume,
        threshold=None,
        units=f"{checked_mesh.units}^3",
        locations=(),
        params_used={"eps_mm": eps_mm, "weld": weld},
        geometry_metadata=metadata,
        limitations=(
            "Volume is valid only after watertight/manifold preconditions pass; "
            "value carries the source mesh tessellation error."
        ),
    )


def _bbox(vertices: Iterable[Point3]) -> tuple[Point3, Point3]:
    verts = tuple(vertices)
    if not verts:
        raise ValueError("mesh has no vertices")
    return (
        tuple(min(vertex[i] for vertex in verts) for i in range(3)),
        tuple(max(vertex[i] for vertex in verts) for i in range(3)),
    )


def _duplicate_vertex_groups(vertices: tuple[Point3, ...], eps_mm: float) -> tuple[tuple[int, int], ...]:
    buckets: dict[tuple[int, int, int], int] = {}
    duplicates: list[tuple[int, int]] = []
    for index, vertex in enumerate(vertices):
        key = tuple(round(coord / eps_mm) for coord in vertex)
        if key in buckets:
            duplicates.append((buckets[key], index))
        else:
            buckets[key] = index
    return tuple(duplicates)


def _degenerate_faces(mesh: Mesh, eps_mm: float) -> tuple[int, ...]:
    eps_area = eps_mm * eps_mm
    degenerate: list[int] = []
    for index, face in enumerate(mesh.faces):
        a, b, c = (mesh.vertices[face[0]], mesh.vertices[face[1]], mesh.vertices[face[2]])
        # cross product magnitude = 2 × triangle area (parallelogram area);
        # threshold is 2 × eps_area so the comparison stays in the same units.
        parallelogram_area = _norm(_cross(_sub(b, a), _sub(c, a)))
        if parallelogram_area <= 2.0 * eps_area:
            degenerate.append(index)
    return tuple(degenerate)


def _edge_counts(faces: tuple[tuple[int, int, int], ...]) -> dict[Edge, int]:
    counts: dict[Edge, int] = defaultdict(int)
    for a, b, c in faces:
        for edge in ((a, b), (b, c), (c, a)):
            counts[tuple(sorted(edge))] += 1
    return dict(counts)


def _inconsistent_orientation_edges(faces: tuple[tuple[int, int, int], ...]) -> tuple[Edge, ...]:
    directions: dict[Edge, list[int]] = defaultdict(list)
    for a, b, c in faces:
        for edge in ((a, b), (b, c), (c, a)):
            key = tuple(sorted(edge))
            directions[key].append(1 if edge == key else -1)

    return tuple(
        edge
        for edge, signs in directions.items()
        if len(signs) == 2 and sum(signs) != 0
    )


def _signed_volume(mesh: Mesh) -> float:
    total = 0.0
    for a_index, b_index, c_index in mesh.faces:
        a = mesh.vertices[a_index]
        b = mesh.vertices[b_index]
        c = mesh.vertices[c_index]
        total += _dot(a, _cross(b, c)) / 6.0
    return total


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


def _norm(a: Point3) -> float:
    return sqrt(_dot(a, a))
