# Cactus: rebuild the GUI animation namespace inside a fresh (background) Blender from cactus.blend + ns_state.pkl.
#   g = {"__name__": "cactus_bg"}; exec(open("D:/3d shorts/cactus/scripts/bg_init.py").read(), g); g["apply"](f)
# Scripts are exec'd in build order; hero_s01/hero_s02 contribute definitions only (their tails rebuild the hero frames).
# The pickled state then overlays every runtime value; function code is checked against the GUI's hashes.
import bpy, ast
_SD = "D:/3d shorts/cactus/scripts/"
_ORDER = ["look_c", "spine", "barbs", "fx", "hero_s01", "hero_s02", "anim", "preview", "set_skin", "anim_k",
          "anim_late", "set_hand", "set_fix", "anim_h", "polish"]
_DEFS_ONLY = {"hero_s01", "hero_s02"}

def _src(name):
    s = open(_SD + name + ".py", encoding="utf-8").read()
    if name in _DEFS_ONLY:
        t = ast.parse(s)
        last = max(i for i, n in enumerate(t.body) if isinstance(n, (ast.FunctionDef, ast.ClassDef)))
        t.body = t.body[:last + 1]
        return compile(t, _SD + name + ".py", "exec")
    return compile(s, _SD + name + ".py", "exec")

import io as _io, contextlib as _cl
with _cl.redirect_stdout(_io.StringIO()):
    for _bg_n in _ORDER:
        exec(_src(_bg_n), globals())
_io_ns = {}
exec(open(_SD + "state_io.py", encoding="utf-8").read(), _io_ns)
_S = _io_ns["load_state"](globals())
_bg_fr = hand_rest_frame()
bpy.app.driver_namespace["cactus_h"]["fr"]["bvh"] = _bg_fr["bvh"]
if isinstance(globals().get("hi"), dict) and "fr" in hi: hi["fr"]["bvh"] = _bg_fr["bvh"]
bpy.app.driver_namespace["cactus_ns"] = globals()
_now = _io_ns["fn_hashes"](dict(globals()))
BG_FN_MISMATCH = sorted(k for k, h in _S["fn"].items() if _now.get(k) != h)
BG_FN_MISSING = sorted(k for k in _S["fn"] if k not in _now)
