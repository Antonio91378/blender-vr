"""VR Sculpt prototype: sculpt, model, draw and measure with VR controllers.

Needs the bundled "VR Scene Inspection" add-on, which starts the VR session.
"""

import importlib
import sys

# Blender can leave submodules in memory when an update fails to load the parent
# package. Refresh those modules as well as the normal in-place reload case.
_module_names = (
    "smoothing", "brushes", "rest", "native", "strokes", "retopo", "props", "catalog", "primitives", "generic",
    "kit", "actions", "hud", "grid", "symmetry", "shading", "uv", "hardsurface", "snapping", "anim", "paths",
    "onion", "paint", "limbs", "pose", "rig", "puppet", "physics", "measure", "camera", "lookdev", "refs",
    "desktop", "tracking", "navigation", "gfx", "vr_ui", "presence", "menus", "interactions", "gizmo", "curves",
    "drawing", "pencil", "operators", "controllers", "live", "draw", "ui",
)
_cached = {name: sys.modules.get(f"{__name__}.{name}") for name in _module_names}
for _name in _module_names:
    _module = _cached[_name]
    globals()[_name] = (importlib.reload(_module) if _module is not None
                        else importlib.import_module(f".{_name}", __name__))
del _cached, _module, _module_names, _name

_modules = (props, strokes, primitives, physics, retopo, kit, uv, actions, operators, navigation, camera, lookdev,
            desktop, onion, paint, puppet, controllers, live, draw, ui)


def register():
    for m in _modules:
        m.register()


def unregister():
    for m in reversed(_modules):
        m.unregister()
