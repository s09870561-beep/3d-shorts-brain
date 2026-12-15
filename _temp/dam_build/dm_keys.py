"""Keyframe helpers that work with legacy action.fcurves and Blender 4.4+/5.x slotted actions (channelbags)."""
import bpy
import numpy as np


def _fcurves(idb):
    ad = idb.animation_data; act = ad.action
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        cb = action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None: return cb.fcurves
    except Exception:
        pass
    return act.fcurves


def fcurve(idb, path, index=0):
    if path.startswith('["') and path.endswith('"]') and path[2:-2] not in idb.keys():
        idb[path[2:-2]] = 0.0                                   # create the custom prop on first key
    if not idb.animation_data or not idb.animation_data.action or not any(
            f.data_path == path and f.array_index == index for f in _fcurves(idb)):
        try: idb.keyframe_insert(path, index=index, frame=1)
        except (TypeError, RuntimeError): idb.keyframe_insert(path, frame=1)
    return next(f for f in _fcurves(idb) if f.data_path == path and f.array_index == index)


def keys(idb, path, kv, index=0, interp="BEZIER", handle="AUTO_CLAMPED"):
    """kv: [(frame, value), ...] -> replaces the fcurve's keys."""
    fc = fcurve(idb, path, index)
    fc.keyframe_points.clear()
    kv = sorted(kv)
    fc.keyframe_points.add(len(kv))
    fc.keyframe_points.foreach_set("co", np.array(kv, np.float32).ravel())
    for kp in fc.keyframe_points:
        kp.interpolation = interp; kp.handle_left_type = handle; kp.handle_right_type = handle
    fc.update()
    return fc


def bake(idb, path, frames, values, index=0):
    return keys(idb, path, list(zip(frames, values)), index, interp="LINEAR", handle="VECTOR")


def vis(ob, spans, nframes=1560):
    """spans: [(first_visible, last_visible), ...] -> CONSTANT hide_render / hide_viewport keys."""
    kv = [(0, 1.0)]
    for a, b in spans:
        kv.append((a, 0.0)); kv.append((b + 1, 1.0))
    d = {}
    for f, v in kv: d[f] = v
    kv = sorted(d.items())
    for p in ("hide_render", "hide_viewport"):
        keys(ob, p, kv, interp="CONSTANT", handle="VECTOR")


def vec(ob, path, kv, interp="BEZIER"):
    """kv: [(frame, (x, y, z)), ...] for 3-component properties."""
    for i in range(3):
        keys(ob, path, [(f, v[i]) for f, v in kv], index=i, interp=interp)
