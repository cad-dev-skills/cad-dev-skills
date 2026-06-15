from __future__ import annotations

from dataclasses import dataclass, replace
from math import sqrt

Point3 = tuple[float, float, float]


@dataclass(frozen=True)
class Vertex:
    id: str
    point: Point3
    tolerance_mm: float = 0.001


@dataclass(frozen=True)
class Edge:
    id: str
    start: str
    end: str
    curve: str = "line"
    tolerance_mm: float = 0.001


@dataclass(frozen=True)
class OrientedEdge:
    edge_id: str
    direction: int = 1

    def __post_init__(self) -> None:
        if self.direction not in (-1, 1):
            raise ValueError("direction must be -1 or 1")


@dataclass(frozen=True)
class Face:
    id: str
    outer_loop: tuple[OrientedEdge, ...]
    surface: str = "plane"
    inner_loops: tuple[tuple[OrientedEdge, ...], ...] = ()
    geometry_gap_mm: float = 0.0


@dataclass(frozen=True)
class Shell:
    id: str
    face_ids: tuple[str, ...]


@dataclass(frozen=True)
class BRepFixture:
    name: str
    units: str
    kernel_tolerance_mm: float
    vertices: dict[str, Vertex]
    edges: dict[str, Edge]
    faces: dict[str, Face]
    shells: tuple[Shell, ...]
    expected_state: str
    failure_mode: str = ""


def box_solid(size_mm: float = 10.0, kernel_tolerance_mm: float = 0.001) -> BRepFixture:
    vertices, edges, faces = _box_entities(size_mm, kernel_tolerance_mm)
    return BRepFixture(
        name="box_solid_10mm",
        units="mm",
        kernel_tolerance_mm=kernel_tolerance_mm,
        vertices=vertices,
        edges=edges,
        faces=faces,
        shells=(Shell("shell_outer", tuple(faces.keys())),),
        expected_state="closed manifold solid with consistent oriented edge uses",
    )


def open_box_missing_face(size_mm: float = 10.0, kernel_tolerance_mm: float = 0.001) -> BRepFixture:
    vertices, edges, faces = _box_entities(size_mm, kernel_tolerance_mm)
    faces.pop("top")
    return BRepFixture(
        name="open_box_missing_top_face",
        units="mm",
        kernel_tolerance_mm=kernel_tolerance_mm,
        vertices=vertices,
        edges=edges,
        faces=faces,
        shells=(Shell("shell_open", tuple(faces.keys())),),
        expected_state="open shell with boundary edges",
        failure_mode="volume, mass, point-in-solid, and boolean readiness must fail",
    )


def nonmanifold_box_duplicate_face(
    size_mm: float = 10.0,
    kernel_tolerance_mm: float = 0.001,
) -> BRepFixture:
    vertices, edges, faces = _box_entities(size_mm, kernel_tolerance_mm)
    faces["front_duplicate"] = replace(faces["front"], id="front_duplicate")
    return BRepFixture(
        name="nonmanifold_box_duplicate_face",
        units="mm",
        kernel_tolerance_mm=kernel_tolerance_mm,
        vertices=vertices,
        edges=edges,
        faces=faces,
        shells=(Shell("shell_nonmanifold", tuple(faces.keys())),),
        expected_state="closed-looking shell with duplicated face",
        failure_mode="edges on the duplicated face are incident to 3 faces",
    )


def micro_edge_box(size_mm: float = 10.0, kernel_tolerance_mm: float = 0.001) -> BRepFixture:
    vertices, edges, faces = _box_entities(size_mm, kernel_tolerance_mm)
    vertices["v_micro"] = Vertex("v_micro", (kernel_tolerance_mm * 0.1, 0.0, 0.0), kernel_tolerance_mm)
    edges["e_micro"] = Edge("e_micro", "v0", "v_micro", tolerance_mm=kernel_tolerance_mm)
    return BRepFixture(
        name="micro_edge_box",
        units="mm",
        kernel_tolerance_mm=kernel_tolerance_mm,
        vertices=vertices,
        edges=edges,
        faces=faces,
        shells=(Shell("shell_outer", tuple(faces.keys())),),
        expected_state="valid box plus unused micro-edge below kernel tolerance",
        failure_mode="micro-edge and unused-edge defects must be reported before booleans",
    )


def geometry_gap_box(size_mm: float = 10.0, kernel_tolerance_mm: float = 0.001) -> BRepFixture:
    vertices, edges, faces = _box_entities(size_mm, kernel_tolerance_mm)
    faces["front"] = replace(
        faces["front"],
        geometry_gap_mm=kernel_tolerance_mm * 20.0,
    )
    return BRepFixture(
        name="geometry_gap_box",
        units="mm",
        kernel_tolerance_mm=kernel_tolerance_mm,
        vertices=vertices,
        edges=edges,
        faces=faces,
        shells=(Shell("shell_outer", tuple(faces.keys())),),
        expected_state="closed topology with geometry gap above kernel tolerance",
        failure_mode="topology says faces meet but geometry mismatch exceeds tolerance",
    )


def edge_length(fixture: BRepFixture, edge: Edge) -> float:
    start = fixture.vertices[edge.start].point
    end = fixture.vertices[edge.end].point
    return sqrt(sum((end[i] - start[i]) ** 2 for i in range(3)))


def _box_entities(
    size_mm: float,
    kernel_tolerance_mm: float,
) -> tuple[dict[str, Vertex], dict[str, Edge], dict[str, Face]]:
    s = float(size_mm)
    vertices = {
        "v0": Vertex("v0", (0.0, 0.0, 0.0), kernel_tolerance_mm),
        "v1": Vertex("v1", (s, 0.0, 0.0), kernel_tolerance_mm),
        "v2": Vertex("v2", (s, s, 0.0), kernel_tolerance_mm),
        "v3": Vertex("v3", (0.0, s, 0.0), kernel_tolerance_mm),
        "v4": Vertex("v4", (0.0, 0.0, s), kernel_tolerance_mm),
        "v5": Vertex("v5", (s, 0.0, s), kernel_tolerance_mm),
        "v6": Vertex("v6", (s, s, s), kernel_tolerance_mm),
        "v7": Vertex("v7", (0.0, s, s), kernel_tolerance_mm),
    }
    edges = {
        "e01": Edge("e01", "v0", "v1", tolerance_mm=kernel_tolerance_mm),
        "e12": Edge("e12", "v1", "v2", tolerance_mm=kernel_tolerance_mm),
        "e23": Edge("e23", "v2", "v3", tolerance_mm=kernel_tolerance_mm),
        "e30": Edge("e30", "v3", "v0", tolerance_mm=kernel_tolerance_mm),
        "e45": Edge("e45", "v4", "v5", tolerance_mm=kernel_tolerance_mm),
        "e56": Edge("e56", "v5", "v6", tolerance_mm=kernel_tolerance_mm),
        "e67": Edge("e67", "v6", "v7", tolerance_mm=kernel_tolerance_mm),
        "e74": Edge("e74", "v7", "v4", tolerance_mm=kernel_tolerance_mm),
        "e04": Edge("e04", "v0", "v4", tolerance_mm=kernel_tolerance_mm),
        "e15": Edge("e15", "v1", "v5", tolerance_mm=kernel_tolerance_mm),
        "e26": Edge("e26", "v2", "v6", tolerance_mm=kernel_tolerance_mm),
        "e37": Edge("e37", "v3", "v7", tolerance_mm=kernel_tolerance_mm),
    }
    faces = {
        "bottom": Face("bottom", _loop(("e01", 1), ("e12", 1), ("e23", 1), ("e30", 1))),
        "top": Face("top", _loop(("e45", -1), ("e74", -1), ("e67", -1), ("e56", -1))),
        "front": Face("front", _loop(("e04", 1), ("e45", 1), ("e15", -1), ("e01", -1))),
        "right": Face("right", _loop(("e15", 1), ("e56", 1), ("e26", -1), ("e12", -1))),
        "back": Face("back", _loop(("e26", 1), ("e67", 1), ("e37", -1), ("e23", -1))),
        "left": Face("left", _loop(("e37", 1), ("e74", 1), ("e04", -1), ("e30", -1))),
    }
    return vertices, edges, faces


def _loop(*items: tuple[str, int]) -> tuple[OrientedEdge, ...]:
    return tuple(OrientedEdge(edge_id, direction) for edge_id, direction in items)
