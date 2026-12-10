"""Thumbstick navigation with a Walk and a Fly mode, switchable while VR runs.

The stock fly actions (left stick: forward/back/left/right, right stick: up/down/turn) are
rebound to vrsculpt.navigate when the session starts (actions.py), so the mode is read live
instead of being baked into the action map. Left Handed swaps the sticks' jobs (SWAPPED).

Walk: the left stick moves on the horizontal plane and the floor follows the scene's surfaces
under you (stairs, slopes), the right stick snap-turns. Fly: the left stick flies where you
look, the right stick goes up/down and turns smoothly.

The grips are ours too (vrsculpt.grab on the stock nav_grab action): Blender's own grab only
moves and zooms. One grip holds the world in that hand, so it follows the hand and, with Grip
set to Turn (settings.nav_grab_turn), turns with the wrist about the vertical axis; Free also
lets it tilt. Both grips zoom with the distance between the hands and turn with the line between
them. The work is done in tracking space (the poses with the navigation taken out), against the
navigation and hand poses from when the set of held grips last changed, so nothing drifts.
"""

import json
import math
import time

import bpy
from mathutils import Matrix, Quaternion, Vector

from . import actions

# action -> (kind, x, y): MOVE uses x/y as right/forward, LIFT and TURN use x as the sign.
ACTIONS = {
    "fly_forward": ('MOVE', 0.0, 1.0),
    "fly_back": ('MOVE', 0.0, -1.0),
    "fly_left": ('MOVE', -1.0, 0.0),
    "fly_right": ('MOVE', 1.0, 0.0),
    "fly_up": ('LIFT', 1.0, 0.0),
    "fly_down": ('LIFT', -1.0, 0.0),
    "fly_turnleft": ('TURN', 1.0, 0.0),
    "fly_turnright": ('TURN', -1.0, 0.0),
}

SCROLL_ACTIONS = ("fly_up", "fly_down", "fly_turnleft", "fly_turnright")  # the right stick
# Left Handed: each stick does the other's job (the bindings stay; the actions read swapped).
SWAPPED = {"fly_forward": "fly_up", "fly_back": "fly_down", "fly_left": "fly_turnleft",
           "fly_right": "fly_turnright"}
SWAPPED.update({v: k for k, v in SWAPPED.items()})
SCROLL_RATE = 12.0  # wheel notches per second at full tilt, over the desktop screen
TURN_SPEED = math.radians(90.0)  # Fly: radians per second at full tilt
DEAD_ZONE = 0.3  # stick values below this count as zero (the bindings' threshold)
STEP_UP = 0.3  # Walk: hand-space meters the floor may rise at once (stairs, not tables)
FALL_MAX = 3.0  # Walk: hand-space meters to look down for a floor
FLOOR_RATE = 12.0  # Walk: how fast the floor height catches up (1/seconds)
GRAB_ACTION = "nav_grab"  # the stock grip action, rebound to vrsculpt.grab (actions.py)
GRAB_MIN_SPAN = 0.02  # meters between the hands below which two grips don't zoom or turn
GRAB_SCALE = (1e-3, 1e4)  # the navigation scale a two-hand zoom stays within
GRAB_ALIVE = 0.25  # seconds without a step after which a grab counts as gone (a modal Blender dropped)


# Blender stores the XR navigation location as float32. Keep unrounded stick motion
# between updates so small movements still accumulate at georeferenced coordinates.
_translation = None
_frame_generation = 0


def translate(ss, delta):
    global _translation
    current = tuple(ss.navigation_location)
    if _translation is None or _translation[0] != ss or _translation[1] != current:
        precise = current
    else:
        precise = _translation[2]
    precise = tuple(value + offset for value, offset in zip(precise, delta))
    ss.navigation_location = Vector(precise)
    _translation = (ss, tuple(ss.navigation_location), precise)


def reset_translation():
    global _translation
    _translation = None


def navigation_matrix(ss):
    s = ss.navigation_scale
    return Matrix.LocRotScale(Vector(ss.navigation_location), Quaternion(ss.navigation_rotation), Vector((s, s, s)))


def set_navigation(ss, matrix, scale=False):
    reset_translation()
    loc, rot, size = matrix.decompose()
    ss.navigation_location = loc
    ss.navigation_rotation = rot
    if scale:
        ss.navigation_scale = size[0]


_last_floor_frame = None
_mirror_settings = {}
_floor_clip = None


def apply_native_floor_range(context, geometry_clip=0.0):
    """Apply a fixed clip range without reading or writing the tracked head pose or zoom."""
    global _floor_clip
    settings = context.window_manager.xr_session_settings
    current = settings.clip_end
    baseline = current
    if _floor_clip is not None and _floor_clip[0] == settings and _floor_clip[2] == current:
        baseline = _floor_clip[1]
    baseline = max(baseline, geometry_clip)
    target = max(baseline, context.scene.vr_sculpt.native_floor_clip_end) if settings.show_floor else baseline
    if target != current:
        settings.clip_end = target
    _floor_clip = (settings, baseline, settings.clip_end) if settings.show_floor else None
    sync_native_floor_mirrors(context, settings)


def restore_native_floor_range():
    global _floor_clip
    if _floor_clip is not None:
        settings, baseline, applied = _floor_clip
        try:
            if settings.clip_end == applied:
                settings.clip_end = baseline
        except ReferenceError:
            pass
        _floor_clip = None
    restore_native_floor_mirrors()


def mirror_views(context):
    """The desktop XR mirror uses its own 3D Viewport overlay and clipping settings."""
    for window in context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D' and area.spaces.active.mirror_xr_session:
                yield area, area.spaces.active


def sync_native_floor_mirrors(context, settings):
    for area, view in mirror_views(context):
        for owner, attr, minimum in (
                (view.overlay, "show_floor", settings.show_floor),
                (view.overlay, "show_overlays", settings.show_floor),
                (view, "clip_end", settings.clip_end if settings.show_floor else 0.0)):
            key = (owner.as_pointer(), attr)
            current = getattr(owner, attr)
            record = _mirror_settings.get(key)
            original = record[1] if record is not None and record[2] == current else current
            value = minimum if attr == "show_floor" else max(original, minimum)
            if current != value:
                setattr(owner, attr, value)
                _mirror_settings[key] = (owner, original, getattr(owner, attr))
        area.tag_redraw()


def restore_native_floor_mirrors():
    for (_, attr), (owner, original, applied) in _mirror_settings.items():
        try:
            if getattr(owner, attr) == applied:
                setattr(owner, attr, original)
        except ReferenceError:
            pass  # The viewport was closed during the session.
    _mirror_settings.clear()


def toggle_native_floor(context):
    wm = context.window_manager
    settings = wm.xr_session_settings
    settings.show_floor = not settings.show_floor
    if wm.xr_session_state is not None:
        apply_native_floor_range(context)


def floor_ray(context, head, direction):
    """Explain whether a ray can see the world XY plane, independent of the GPU."""
    if abs(direction.z) < 1e-6:
        return {"result": "parallel_to_floor"}
    distance = -head.z / direction.z
    if distance <= 0.0:
        return {"result": "floor_behind_ray"}
    depsgraph = context.evaluated_depsgraph_get()
    hit, _location, _normal, _index, obj, _matrix = context.scene.ray_cast(
        depsgraph, head, direction, distance=distance)
    report = {"result": "geometry_before_floor" if hit else "clear_to_floor",
              "floor_distance_world": round(distance, 3)}
    if hit:
        report["occluder"] = obj.name
    return report


def floor_diagnostics(context):
    """A short clipboard report the user can choose to share."""
    wm = context.window_manager
    settings = wm.xr_session_settings
    report = {
        "blender": bpy.app.version_string,
        "native_floor": settings.show_floor,
        "fixed_floor_clip_end": context.scene.vr_sculpt.native_floor_clip_end,
        "xr_shading": settings.shading.type,
        "xr_xray": settings.shading.show_xray,
        "xr_clip_start": settings.clip_start,
        "xr_clip_end": settings.clip_end,
        "last_frame": _last_floor_frame,
        "mirrors": [{"overlays": view.overlay.show_overlays, "floor": view.overlay.show_floor,
                     "clip_end": view.clip_end} for _, view in mirror_views(context)],
    }
    ss = wm.xr_session_state
    if ss is not None and bpy.types.XrSessionState.is_running(context):
        head = Vector(ss.viewer_pose_location)
        forward = Quaternion(ss.viewer_pose_rotation) @ Vector((0.0, 0.0, -1.0))
        towards_floor = Vector((0.0, 0.0, -1.0 if head.z >= 0.0 else 1.0))
        report.update(viewer_position=list(head), viewer_scale=ss.viewer_scale, navigation_scale=ss.navigation_scale,
                      viewer_forward=list(forward), looking_ray=floor_ray(context, head, forward),
                      vertical_ray=floor_ray(context, head, towards_floor))
    return json.dumps(report, indent=2)


def frame_object(context, obj):
    """Frame evaluated world bounds with a one-time navigation translation."""
    global _frame_generation, _last_floor_frame
    ss = context.window_manager.xr_session_state
    if ss is None or not bpy.types.XrSessionState.is_running(context):
        return
    evaluated = obj.evaluated_get(context.evaluated_depsgraph_get())
    corners = [evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box]
    center = sum(corners, Vector()) / len(corners)
    rotation = Quaternion(ss.viewer_pose_rotation)
    inverse = rotation.inverted()
    forward = rotation @ Vector((0.0, 0.0, -1.0))
    # Fit every corner inside a conservative 50-degree cone and past the near plane.
    settings = context.window_manager.xr_session_settings
    clip_before = settings.clip_end
    near = settings.clip_start * ss.viewer_scale
    slope = math.tan(math.radians(25.0))
    relative = [inverse @ (corner - center) for corner in corners]
    distance = max(max(p.z + max(abs(p.x), abs(p.y)) / slope for p in relative),
                   max(p.z for p in relative) + near * 2.0, 0.35 * ss.viewer_scale)
    target = center - forward * distance
    far = (distance - min(p.z for p in relative)) / ss.viewer_scale
    apply_native_floor_range(context, geometry_clip=far * 1.1)
    _last_floor_frame = {
        "object": obj.name, "bounds_min_z": min(c.z for c in corners), "bounds_max_z": max(c.z for c in corners),
        "viewer_before": list(ss.viewer_pose_location), "target": list(target), "viewer_scale": ss.viewer_scale,
        "native_floor": settings.show_floor, "clip_before": clip_before, "clip_after": settings.clip_end,
    }
    reset_translation()
    translate(ss, (float(t) - float(v) for t, v in zip(target, ss.viewer_pose_location)))
    _frame_generation += 1
    return True


def ramp(value):
    """Stick value past the dead zone, rescaled to 0..1 and eased."""
    t = min(max((abs(value) - DEAD_ZONE) / (1.0 - DEAD_ZONE), 0.0), 1.0)
    return t * t


def move(ss, settings, x, y, value, dt):
    """Move the viewer along its right (x) / forward (y) directions."""
    rot = Quaternion(ss.viewer_pose_rotation)
    forward = rot @ Vector((0.0, 0.0, -1.0))
    right = rot @ Vector((1.0, 0.0, 0.0))
    if settings.nav_mode == 'WALK' or abs(y) < 1e-9:
        # Strafing and walking stay level.
        forward.z = 0.0
        right.z = 0.0
    if forward.length > 1e-6:
        forward.normalize()
    if right.length > 1e-6:
        right.normalize()
    delta = (right * x + forward * y) * settings.nav_speed * ss.viewer_scale * ramp(value) * dt
    translate(ss, delta)
    return delta


def lift(ss, settings, sign, value, dt):
    delta = Vector((0.0, 0.0, sign * settings.nav_speed * ss.viewer_scale * ramp(value) * dt))
    translate(ss, delta)
    return delta


def turn(ss, angle):
    """Rotate the world around the viewer (about the vertical axis)."""
    offset = Vector(ss.viewer_pose_location) - Vector(ss.navigation_location)
    offset.z = 0.0
    rotation = Quaternion((0.0, 0.0, 1.0), angle)
    translate(ss, offset - rotation @ offset)
    ss.navigation_rotation = rotation @ Quaternion(ss.navigation_rotation)


def floor_below(context, ss):
    """World z of the first surface below the headset, or None."""
    head = Vector(ss.viewer_pose_location)
    depsgraph = context.evaluated_depsgraph_get()
    hit, location, _normal, _index, _obj, _m = context.scene.ray_cast(
        depsgraph, head, Vector((0.0, 0.0, -1.0)), distance=FALL_MAX * ss.viewer_scale)
    return location.z if hit else None


class FloorFollower:
    """Walk: keeps your height above the surface under you while you walk over it.

    The VR tracking origin isn't the real floor, so instead of putting you on the surface,
    this follows its changes: a step up lifts you by the step, a slope carries you along. A
    rise over STEP_UP (a table, a wall) is ignored, so you walk through it at the same height.
    """

    def __init__(self, context, ss):
        self.floor = floor_below(context, ss)
        self.pending = 0.0
        self.frame_generation = _frame_generation

    def step(self, context, ss, dt):
        z = floor_below(context, ss)
        if self.frame_generation != _frame_generation:
            self.floor, self.pending, self.frame_generation = z, 0.0, _frame_generation
        if z is not None:
            if self.floor is None:
                self.floor = z
            elif z - self.floor <= STEP_UP * ss.viewer_scale:
                self.pending += z - self.floor
                self.floor = z
        # Ease into height changes, so stairs don't jolt.
        d = self.pending * min(FLOOR_RATE * dt, 1.0)
        self.apply(ss, d)

    def apply(self, ss, d):
        if abs(d) > 1e-9:
            translate(ss, (0.0, 0.0, d))
            self.pending -= d

    def finish(self, ss):
        if self.frame_generation == _frame_generation:
            self.apply(ss, self.pending)


class VRSCULPT_OT_navigate(bpy.types.Operator):
    """Thumbstick navigation (Walk or Fly, from the VR Authoring panel)"""
    bl_idname = "vrsculpt.navigate"
    bl_label = "VR Navigate"
    bl_options = {'INTERNAL'}

    @classmethod
    def poll(cls, context):
        return bpy.types.XrSessionState.is_running(context)

    def invoke(self, context, event):
        xr = event.xr
        if xr is None or xr.action not in ACTIONS:
            return {'CANCELLED'}
        self.action, self.hand = xr.action, xr.user_path
        settings = context.scene.vr_sculpt
        role = SWAPPED[xr.action] if settings.left_handed else xr.action
        self.kind, self.x, self.y = ACTIONS[role]
        self.value = xr.state[0]
        self.last = time.perf_counter()
        ss = context.window_manager.xr_session_state
        self.floor = FloorFollower(context, ss) if self.kind == 'MOVE' and settings.nav_mode == 'WALK' else None
        from . import desktop
        if role in SCROLL_ACTIONS and ss is not None and desktop.pointing_at_content(context, ss):
            # Main stick while pointing at the desktop screen: the mouse wheel.
            self.kind = 'SCROLL' if role in ("fly_up", "fly_down") else 'HOLD'
            self.notches = 0.0
            if self.kind == 'SCROLL':
                desktop.scroll(context, ss, self.x)
        elif self.kind == 'TURN' and settings.nav_mode == 'WALK':
            # One snap per push; the rest of the push is ignored (but still ours, so it
            # doesn't start another turn every frame).
            turn(ss, self.x * settings.nav_turn)
            self.kind = 'HOLD'
        self.timer = context.window_manager.event_timer_add(1.0 / 90.0, window=context.window)
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        try:
            return self._modal(context, event)
        except Exception:
            import traceback
            traceback.print_exc()
            self._finish(context)
            return {'CANCELLED'}

    def _modal(self, context, event):
        ss = context.window_manager.xr_session_state
        if ss is None or not bpy.types.XrSessionState.is_running(context):
            return self._finish(context)
        if event.type == 'XR_ACTION':
            xr = event.xr
            if xr.action != self.action or xr.user_path != self.hand:
                return {'PASS_THROUGH'}
            if event.value == 'RELEASE':
                return self._finish(context)
            self.value = xr.state[0]
            self._step(context, ss)
            return {'RUNNING_MODAL'}
        if event.type == 'TIMER':
            value = ss.action_state_get(context, actions.ACTIONMAP, self.action, self.hand)
            if not isinstance(value, float):
                value = value[0]
            if abs(value) < DEAD_ZONE:
                return self._finish(context)
            self.value = value
            if time.perf_counter() - self.last > 1.0 / 120.0:
                self._step(context, ss)
        return {'PASS_THROUGH'}

    def _step(self, context, ss):
        now = time.perf_counter()
        dt = min(now - self.last, 0.05)
        self.last = now
        settings = context.scene.vr_sculpt
        if self.kind == 'MOVE':
            move(ss, settings, self.x, self.y, self.value, dt)
            if self.floor is not None and settings.nav_mode == 'WALK':
                self.floor.step(context, ss, dt)
        elif self.kind == 'LIFT' and settings.nav_mode == 'FLY':
            lift(ss, settings, self.x, self.value, dt)
        elif self.kind == 'TURN' and settings.nav_mode == 'FLY':
            turn(ss, self.x * TURN_SPEED * ramp(self.value) * dt)
        elif self.kind == 'SCROLL':
            from . import desktop
            # A first notch on push (in invoke), then a steady rate after a short delay.
            self.notches += SCROLL_RATE * ramp(self.value) * dt
            while self.notches >= 1.0:
                self.notches -= 1.0
                desktop.scroll(context, ss, self.x)

    def _finish(self, context):
        if self.timer is not None:
            context.window_manager.event_timer_remove(self.timer)
            self.timer = None
        ss = context.window_manager.xr_session_state
        if self.floor is not None and ss is not None:
            self.floor.finish(ss)
        return {'FINISHED'}


def twist_z(q):
    """The angle of q's rotation about the vertical axis (its swing-twist twist)."""
    return 2.0 * math.atan2(q.z, q.w)


def grab_motion(how, start, now):
    """How the hands moved the world in tracking space, as a matrix: start / now map hand index ->
    (location, rotation) in tracking space, both with the same hands. how: settings.nav_grab_turn."""
    if len(now) == 1:
        (p0, q0), = start.values()
        (p1, q1), = now.values()
        if how == 'FREE':
            return Matrix.LocRotScale(p1, q1, None) @ Matrix.LocRotScale(p0, q0, None).inverted()
        angle = twist_z(q1 @ q0.inverted()) if how == 'TURN' else 0.0
        return Matrix.Translation(p1) @ Matrix.Rotation(angle, 4, 'Z') @ Matrix.Translation(-p0)
    (a0, _qa0), (b0, _qb0) = (start[i] for i in sorted(start))
    (a1, _qa1), (b1, _qb1) = (now[i] for i in sorted(now))
    mid0, mid1 = (a0 + b0) / 2, (a1 + b1) / 2
    span0, span1 = b0 - a0, b1 - a1
    k = span1.length / span0.length if span0.length > GRAB_MIN_SPAN and span1.length > GRAB_MIN_SPAN else 1.0
    angle = 0.0
    if how != 'OFF' and span0.xy.length > GRAB_MIN_SPAN and span1.xy.length > GRAB_MIN_SPAN:
        angle = math.atan2(span1.y, span1.x) - math.atan2(span0.y, span0.x)
    return (Matrix.Translation(mid1) @ Matrix.Rotation(angle, 4, 'Z') @ Matrix.Diagonal((k, k, k, 1.0)) @
            Matrix.Translation(-mid0))


class Grab:
    """The world held by one or both grips. step() takes the holding hands' world poses (read with the
    current navigation) and moves the navigation so the world keeps its place in those hands."""

    def __init__(self):
        self.start = None  # hand index -> tracking (location, rotation), from when the hands changed
        self.nav0 = None
        self.last = None  # the world poses last read, to skip stale ones
        self.frame_generation = _frame_generation

    def step(self, ss, settings, world):
        """world: hand index -> (location, rotation) in world space, the hands that hold."""
        if self.frame_generation != _frame_generation:
            self.__init__()
            return False  # Re-anchor the grab using the next post-teleport tracking sample.
        reading = tuple((i, tuple(p), tuple(q)) for i, (p, q) in sorted(world.items()))
        if reading == self.last:
            # No new tracking since we last moved the world: the poses are still the ones read with the
            # navigation before that move, so they'd count it twice.
            return False
        self.last = reading
        nav = navigation_matrix(ss)
        inv = nav.inverted()
        now = {}
        for i, (p, q) in world.items():
            loc, rot, _s = (inv @ Matrix.LocRotScale(Vector(p), Quaternion(q), None)).decompose()
            now[i] = (loc, rot)
        if self.start is None or set(self.start) != set(now):
            self.start, self.nav0 = now, nav
            return False
        moved = self.nav0 @ grab_motion(settings.nav_grab_turn, self.start, now).inverted()
        if len(now) == 2:
            s = moved.to_scale()[0]
            lo, hi = GRAB_SCALE
            if not lo <= s <= hi:
                # Past the zoom limits: hold the scale there and start over from here.
                self.start, self.nav0 = now, nav
                return False
        set_navigation(ss, moved, scale=len(now) == 2)
        return True


class VRSCULPT_OT_grab(bpy.types.Operator):
    """Grip navigation: hold the world in one hand (move, turn) or both (also zoom)"""
    bl_idname = "vrsculpt.grab"
    bl_label = "VR Grab World"
    bl_options = {'INTERNAL'}

    alive = 0.0  # perf_counter() of the running one's last step: one operator follows both grips

    @classmethod
    def poll(cls, context):
        return bpy.types.XrSessionState.is_running(context)

    def invoke(self, context, event):
        xr = event.xr
        if xr is None or time.perf_counter() - VRSCULPT_OT_grab.alive < GRAB_ALIVE:
            return {'CANCELLED'}  # the other grip's grab is running and takes this hand in
        self.threshold = xr.float_threshold
        self.first = actions.hand_index(xr.user_path)
        self.grab = Grab()
        self.timer = context.window_manager.event_timer_add(1.0 / 90.0, window=context.window)
        context.window_manager.modal_handler_add(self)
        self._step(context, context.window_manager.xr_session_state)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        try:
            return self._modal(context, event)
        except Exception:
            import traceback
            traceback.print_exc()
            return self._finish(context)

    def _modal(self, context, event):
        ss = context.window_manager.xr_session_state
        if ss is None or not bpy.types.XrSessionState.is_running(context):
            return self._finish(context)
        if event.type == 'TIMER' or (event.type == 'XR_ACTION' and event.xr.action == GRAB_ACTION):
            if not self._step(context, ss):
                return self._finish(context)
        return {'PASS_THROUGH'}

    def held(self, context, ss):
        out = set()
        for i, path in enumerate(actions.HANDS):
            value = ss.action_state_get(context, actions.ACTIONMAP, GRAB_ACTION, path)
            if not isinstance(value, float):
                value = value[0]
            if value > self.threshold:
                out.add(i)
        if self.first is not None:
            # The press that started us, before its state reads as held.
            out.add(self.first)
            self.first = None
        return out

    def _step(self, context, ss):
        """Follow the held grips; False once none holds."""
        hands = self.held(context, ss)
        if not hands:
            return False
        VRSCULPT_OT_grab.alive = time.perf_counter()
        world = {i: (ss.controller_grip_location_get(context, i), ss.controller_grip_rotation_get(context, i))
                 for i in hands}
        self.grab.step(ss, context.scene.vr_sculpt, world)
        return True

    def _finish(self, context):
        if self.timer is not None:
            context.window_manager.event_timer_remove(self.timer)
            self.timer = None
        VRSCULPT_OT_grab.alive = 0.0
        return {'FINISHED'}


def register():
    bpy.utils.register_class(VRSCULPT_OT_navigate)
    bpy.utils.register_class(VRSCULPT_OT_grab)


def unregister():
    restore_native_floor_range()
    bpy.utils.unregister_class(VRSCULPT_OT_grab)
    bpy.utils.unregister_class(VRSCULPT_OT_navigate)
