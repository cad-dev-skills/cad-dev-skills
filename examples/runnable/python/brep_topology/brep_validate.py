from __future__ import annotations

from collections import defaultdict

from brep_contract import Issue, Location, ValidatorResult
from fixtures.brep import BRepFixture, OrientedEdge, edge_length


def validate_brep_topology(fixture: BRepFixture) -> ValidatorResult:
    edge_uses = _edge_uses(fixture)
    boundary_edges = tuple(edge_id for edge_id, uses in edge_uses.items() if len(uses) == 1)
    nonmanifold_edges = tuple(edge_id for edge_id, uses in edge_uses.items() if len(uses) > 2)
    inconsistent_edges = tuple(
        edge_id
        for edge_id, uses in edge_uses.items()
        if len(uses) == 2 and uses[0]["direction"] == uses[1]["direction"]
    )
    unused_edges = tuple(edge_id for edge_id in fixture.edges if edge_id not in edge_uses)
    micro_edges = tuple(
        edge_id
        for edge_id, edge in fixture.edges.items()
        if edge_length(fixture, edge) <= fixture.kernel_tolerance_mm
    )
    open_loops = tuple(
        face.id
        for face in fixture.faces.values()
        if not _loop_is_closed(fixture, face.outer_loop)
        or any(not _loop_is_closed(fixture, loop) for loop in face.inner_loops)
    )
    geometry_mismatches = tuple(
        face.id
        for face in fixture.faces.values()
        if face.geometry_gap_mm > fixture.kernel_tolerance_mm
    )

    issue_specs = (
        ("open_shell", boundary_edges, "critical", "Boundary edges mean the shell is open.", "edge"),
        ("nonmanifold_edges", nonmanifold_edges, "critical", "Edges incident to more than two faces are non-manifold.", "edge"),
        ("inconsistent_orientation", inconsistent_edges, "critical", "Shared edges must be used in opposite directions.", "edge"),
        ("unused_edges", unused_edges, "warning", "Edges not used by any face often indicate leftover wire geometry.", "edge"),
        ("micro_edges", micro_edges, "warning", "Edges shorter than kernel tolerance destabilize booleans and meshing.", "edge"),
        ("open_face_loops", open_loops, "critical", "Face loops must be contiguous and closed.", "face"),
        ("geometry_topology_mismatch", geometry_mismatches, "critical", "Geometry gap exceeds kernel tolerance even though topology is connected.", "face"),
    )

    issues: list[Issue] = []
    all_locations: list[Location] = []

    for code, ids, severity, message, kind in issue_specs:
        if not ids:
            continue
        locs = tuple(Location(kind=kind, id=item) for item in ids[:10])
        issues.append(Issue(severity=severity, code=code, message=message, locations=locs))
        all_locations.extend(locs)

    measured_value = {
        "boundary_edges": len(boundary_edges),
        "nonmanifold_edges": len(nonmanifold_edges),
        "inconsistent_orientation_edges": len(inconsistent_edges),
        "unused_edges": len(unused_edges),
        "micro_edges": len(micro_edges),
        "open_face_loops": len(open_loops),
        "geometry_topology_mismatches": len(geometry_mismatches),
    }
    threshold = {key: 0 for key in measured_value}

    return ValidatorResult(
        verdict="fail" if issues else "pass",
        measured_value=measured_value,
        threshold=threshold,
        units="mixed",
        locations=tuple(all_locations),
        params_used={"kernel_tolerance_mm": fixture.kernel_tolerance_mm},
        geometry_metadata={
            "fixture_name": fixture.name,
            "representation": "topological_brep_fixture",
            "units": fixture.units,
            "vertex_count": len(fixture.vertices),
            "edge_count": len(fixture.edges),
            "face_count": len(fixture.faces),
            "shell_count": len(fixture.shells),
            "expected_state": fixture.expected_state,
            "failure_mode": fixture.failure_mode,
        },
        limitations=(
            "Topology-level fixture check only; production B-Rep validity, healing, "
            "and boolean readiness require a real CAD kernel."
        ),
        issues=tuple(issues),
    )


def _edge_uses(fixture: BRepFixture) -> dict[str, list[dict]]:
    uses: dict[str, list[dict]] = defaultdict(list)
    shell_faces = {face_id for shell in fixture.shells for face_id in shell.face_ids}
    for face_id in shell_faces:
        face = fixture.faces[face_id]
        loops = (face.outer_loop,) + face.inner_loops
        for loop in loops:
            for oriented in loop:
                uses[oriented.edge_id].append({"face_id": face.id, "direction": oriented.direction})
    return dict(uses)


def _loop_is_closed(fixture: BRepFixture, loop: tuple[OrientedEdge, ...]) -> bool:
    if not loop:
        return False
    spans = [_oriented_span(fixture, oriented) for oriented in loop]
    for (_, end), (next_start, _) in zip(spans, spans[1:]):
        if end != next_start:
            return False
    return spans[-1][1] == spans[0][0]


def _oriented_span(fixture: BRepFixture, oriented: OrientedEdge) -> tuple[str, str]:
    edge = fixture.edges[oriented.edge_id]
    if oriented.direction == 1:
        return edge.start, edge.end
    return edge.end, edge.start
