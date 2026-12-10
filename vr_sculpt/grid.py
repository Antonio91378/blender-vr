"""3D grid: a lattice of small crosses around the controller tips, and snapping to it.

The grid is in scene units (its size doesn't change when you scale the world), aligned to
the world axes through the origin.
"""

import math

from bpy.app.handlers import persistent
import gpu
from gpu_extras.batch import batch_for_shader
from mathutils import Matrix, Vector

REACH = 0.12  # hand-space meters around each tip where grid points show
MAX_STEPS = 5  # at most this many grid points from the tip along each axis
COLOR = (0.75, 0.85, 1.0)


def snap(point, size):
    return Vector([round(c / size) * size for c in point])


def snap_if(settings, point):
    """point snapped to the grid when Snap to Grid is on (a copy either way)."""
    return snap(point, settings.grid_size) if settings.grid_snap else Vector(point)


def lattice(center, size, reach):
    """[(point, fade)] for grid points within reach of center; fade is 1 at the center, 0 at reach.

    When the grid is too fine for the reach, only every k-th point is listed.
    """
    step = size * max(math.ceil(reach / (size * MAX_STEPS)), 1)
    n = int(reach / step) + 1
    base = snap(center, step)
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                p = base + Vector((i * step, j * step, k * step))
                d = (p - center).length
                if d < reach:
                    out.append((p, 1.0 - d / reach))
    return out, step


def draw(settings, tips, scale):
    """Crosses at the grid points near each tip, plus the snap target when snapping."""
    reach = REACH * scale
    coords, colors = [], []
    for tip in tips:
        points, step = lattice(tip, settings.grid_size, reach)
        arm = min(step * 0.18, 0.006 * scale)
        for p, fade in points:
            c = (*COLOR, 0.85 * fade * fade)
            for axis in range(3):
                d = Vector((0.0, 0.0, 0.0))
                d[axis] = arm
                coords += [p - d, p + d]
                colors += [c, c]
        if settings.grid_snap:
            # Where a press would land: a bigger, solid cross.
            p = snap(tip, settings.grid_size)
            for axis in range(3):
                d = Vector((0.0, 0.0, 0.0))
                d[axis] = arm * 2.5
                coords += [p - d, p + d]
                colors += [(1.0, 1.0, 1.0, 1.0)] * 2
    if not coords:
        return
    shader = gpu.shader.from_builtin('SMOOTH_COLOR')
    batch = batch_for_shader(shader, 'LINES', {"pos": coords, "color": colors})
    batch.draw(shader)


_frame = None
_floor = None
_vertices = None


def set_frame(scene, obj, corners):
    """Keep the reference grid near the framed geometry rather than at world zero."""
    global _frame
    clear_frame()
    lo = [min(p[i] for p in corners) for i in range(3)]
    hi = [max(p[i] for p in corners) for i in range(3)]
    span = max(max(b - a for a, b in zip(lo, hi)), 1.0)
    ideal = span / 10.0
    unit = 10.0 ** math.floor(math.log10(ideal))
    step = next(unit * n for n in (1, 2, 5, 10) if unit * n >= ideal)
    origin = Vector((round((lo[0] + hi[0]) / (2 * step)) * step,
                     round((lo[1] + hi[1]) / (2 * step)) * step, lo[2] - span * 0.001))
    _frame = (scene, obj, origin, step)


@persistent
def clear_frame(*_args):
    global _frame, _floor, _vertices
    _frame = _floor = _vertices = None


@persistent
def invalidate_vertices(_scene, depsgraph):
    global _vertices
    if _vertices is not None:
        mesh = _vertices[0]
        if any(update.is_updated_geometry and update.id in (mesh, _frame[1])
               for update in depsgraph.updates):
            _vertices = None


def floor_lines(step):
    """Two line sets for minor and major divisions, in grid-local coordinates."""
    minor, major = [], []
    half = step * 20
    for i in range(-20, 21):
        d = i * step
        (major if i % 5 == 0 else minor).extend(
            ((-half, d, 0.0), (half, d, 0.0), (d, -half, 0.0), (d, half, 0.0)))
    return minor, major


def _draw_vertices(shader, obj):
    global _vertices
    import numpy as np

    mesh = obj.data
    if not mesh.vertices:
        return
    if _vertices is None or _vertices[0] != mesh:
        coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", coords)
        _vertices = (mesh, batch_for_shader(shader, 'POINTS', {"pos": coords.reshape(-1, 3)}))
    with gpu.matrix.push_pop():
        gpu.matrix.multiply_matrix(obj.matrix_world)
        shader.uniform_float("color", (1.0, 0.58, 0.18, 1.0))
        gpu.state.point_size_set(4.0)
        try:
            _vertices[1].draw(shader)
        finally:
            gpu.state.point_size_set(1.0)


def draw_frame(context, settings):
    global _floor
    if _frame is None or _frame[0] != context.scene or not (settings.frame_grid or settings.frame_vertices):
        return
    _, obj, origin, step = _frame
    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    gpu.state.depth_test_set('LESS_EQUAL')
    gpu.state.blend_set('ALPHA')
    try:
        shader.bind()
        if settings.frame_grid:
            if _floor is None:
                _floor = [batch_for_shader(shader, 'LINES', {"pos": coords}) for coords in floor_lines(step)]
            with gpu.matrix.push_pop():
                gpu.matrix.multiply_matrix(Matrix.Translation(origin))
                for batch, alpha in zip(_floor, (0.27, 0.58)):
                    shader.uniform_float("color", (*COLOR, alpha))
                    batch.draw(shader)
        if settings.frame_vertices:
            try:
                visible_mesh = obj.type == 'MESH' and obj.visible_get(view_layer=context.view_layer)
            except ReferenceError:  # The framed object was removed from the scene.
                visible_mesh = False
            if visible_mesh:
                _draw_vertices(shader, obj)
    finally:
        gpu.state.blend_set('NONE')
        gpu.state.depth_test_set('NONE')
