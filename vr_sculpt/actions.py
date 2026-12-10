"""Patch the VR Scene Inspection action map before a VR session starts.

Blender syncs one active action set, and OpenXR action sets can only be created
before the session attaches them. So instead of a separate set, we edit the
stock "blender_default" map right before the stock add-on turns it into
OpenXR actions: the trigger teleport becomes our stroke action, two buttons
get brush/radius cycling, the thumbstick fly actions get our Walk/Fly
navigation and the grips our grab (navigation.py).
"""

import sys

import bpy
from bpy.app.handlers import persistent

ACTIONMAP = "blender_default"
ACTION_STROKE = "vrsculpt_stroke"
ACTION_BRUSH = "vrsculpt_cycle_brush"
ACTION_RADIUS = "vrsculpt_cycle_radius"
ACTION_HAPTIC = "haptic"

HANDS = ("/user/hand/left", "/user/hand/right")

# (new action, stock action whose bindings we copy, operator, mode, remove stock)
_PATCHES = (
    (ACTION_STROKE, "teleport", "vrsculpt.stroke", 'MODAL', True),
    (ACTION_BRUSH, "viewfinder_apply_action_up", "vrsculpt.cycle_brush", 'PRESS', False),  # B / Y
    (ACTION_RADIUS, "viewfinder_swap_hands", "vrsculpt.cycle_radius", 'PRESS', False),  # stick click
)

last_status = "VR session not started yet"


def vr_addon():
    return sys.modules.get("viewport_vr_preview")


def hand_index(user_path):
    return HANDS.index(user_path) if user_path in HANDS else 1


# The main hand sculpts and points at the panel, the off hand holds the panel. Right-handed, they are
# the right and left controllers; Left Handed (settings.left_handed) swaps them.

def main_index(context=None):
    """Controller index (0 left, 1 right) of the main hand."""
    settings = getattr((context or bpy.context).scene, "vr_sculpt", None)
    return 0 if settings is not None and settings.left_handed else 1


def off_index(context=None):
    return 1 - main_index(context)


def is_off_hand(user_path, context=None):
    return hand_index(user_path) == off_index(context)


def by_role(pair, context=None):
    """(off hand's, main hand's) from a (left, right) pair."""
    return pair[off_index(context)], pair[main_index(context)]


def _patch(session_state):
    vr = vr_addon()
    defaults = vr.defaults

    # Start from the stock maps each time so toggling the option works.
    for item in defaults.VRDefaultActionmaps:
        am = session_state.actionmaps.find(session_state, item.value)
        if am:
            session_state.actionmaps.remove(session_state, am)
    if not defaults.vr_ensure_default_actionmaps(session_state):
        return "Could not load the default VR action maps"

    if not bpy.context.scene.vr_sculpt.enabled:
        return "Sculpting off: stock controls"

    am = session_state.actionmaps.find(session_state, ACTIONMAP)
    if not am:
        return f"Action map '{ACTIONMAP}' not found"

    items = am.actionmap_items
    missing = []
    for name, source, op, mode, remove_source in _PATCHES:
        src = items.find(source)
        if not src:
            missing.append(source)
            continue
        ami = items.new_from_item(src)
        ami.name = name
        ami.op = op
        ami.op_mode = mode
        ami.haptic_name = ""
        if remove_source:
            items.remove(src)
    # Thumbstick navigation: our operator reads Walk/Fly live (navigation.py).
    from . import navigation
    for name in navigation.ACTIONS:
        ami = items.find(name)
        if not ami:
            missing.append(name)
            continue
        ami.op = "vrsculpt.navigate"
        ami.op_mode = 'MODAL'
    # Preserve the user's grip zoom when A/X resets the navigation position and rotation.
    reset = items.find("nav_reset")
    if reset is not None and reset.op_properties is not None:
        reset.op_properties.scale = False
    # Grips: our grab, which also turns the world (Blender's only moves and zooms).
    ami = items.find(navigation.GRAB_ACTION)
    if ami:
        ami.op = "vrsculpt.grab"
        ami.op_mode = 'MODAL'
    else:
        missing.append(navigation.GRAB_ACTION)
    if missing:
        return "Patched, but stock actions missing: " + ", ".join(missing)
    return "Trigger = sculpt/model/draw/tools, Y = mode, B = next brush / undo, stick clicks: L = pin panel, R = radius"


@persistent
def on_xr_session_start_pre(_context):
    global last_status
    context = bpy.context
    # Before anything can return or fail: the file may have been saved in Rendered, and an engine like Cycles
    # would crash Blender within seconds of the session's first frames.
    from . import lookdev
    lookdev.guard_view(context)
    session_state = context.window_manager.xr_session_state
    if not session_state:
        return
    if vr_addon() is None:
        last_status = "Enable the 'VR Scene Inspection' add-on"
        return
    # Our cursor is drawn by an add-on draw handler, which the headset only shows with this on.
    context.window_manager.xr_session_settings.show_custom_overlays = True
    from . import navigation
    if context.scene.vr_sculpt.enabled and context.window_manager.xr_session_settings.show_floor:
        navigation.apply_native_floor_range(context)
    # Draw mode's Note strokes are annotations.
    context.window_manager.xr_session_settings.show_annotation = True
    # Our own controllers instead of Blender's (put back when the session ends).
    from . import controllers
    controllers.on_session_start(context)
    # Pick up primitives from extensions enabled since the last session.
    from . import catalog
    try:
        catalog.entries(refresh=True)
    except Exception as ex:
        print("VR Sculpt: could not list Add > Mesh entries:", ex)
    try:
        last_status = _patch(session_state)
    except Exception as ex:  # Never block the VR session from starting.
        last_status = f"Action map patch failed: {ex}"
    print("VR Sculpt:", last_status, flush=True)


def register():
    # Run before the stock handler, which creates the OpenXR actions from the map.
    bpy.app.handlers.xr_session_start_pre.insert(0, on_xr_session_start_pre)


def unregister():
    if on_xr_session_start_pre in bpy.app.handlers.xr_session_start_pre:
        bpy.app.handlers.xr_session_start_pre.remove(on_xr_session_start_pre)
