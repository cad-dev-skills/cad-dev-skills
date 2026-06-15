"""Triangle-mesh fixture generators."""

from .generated_meshes import (
    Mesh,
    add_degenerate_triangle,
    duplicate_face_nonmanifold_cube,
    flipped_face_cube,
    open_cube,
    unit_cube,
    unwelded_cube,
    weld_vertices,
    write_ascii_stl,
)

__all__ = [
    "Mesh",
    "add_degenerate_triangle",
    "duplicate_face_nonmanifold_cube",
    "flipped_face_cube",
    "open_cube",
    "unit_cube",
    "unwelded_cube",
    "weld_vertices",
    "write_ascii_stl",
]
