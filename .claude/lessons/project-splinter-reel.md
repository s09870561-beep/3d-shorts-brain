---
name: project-splinter-reel
description: "Splinter reel (released 2026-12-09): final files, pipeline, true sub-frame motion blur, crowd bake, reusable hand rig"
metadata:
  node_type: memory
  type: project
  originSessionId: f58ae697-6518-4d4b-9f6d-dcd8746609fd
  modified: 2026-12-09T09:32:34.230Z
---

Splinter reel (own version of Zack D. Films yGw0nhlUtkQ) is done: `splinter/splinter_RELEASE_1080x1920.mp4` (+ `_no_captions`), cover (frame 331, `splinter/scripts/post/cover.py`), `splinter/POST.md`. Locked VO `splinter_vo_v2_LOCKED.wav` (N=1078). Licences in `assets/splinter/SOURCES.md`, sound credits in `CREDITS_sound.md`.
Known weak points: sound checked by meters only; slight serration on the stretched hero film edge.

**Pipeline (`splinter/scripts/v2`):** `sup2.py <dir> <pct> <spp> <groups>` = resumable render (patch: delete pngs, rerun); `sup_sub.py` = true sub-frame motion blur; `mix3.py` = CC0 Freesound mix; `post4.py` = final assembly. Approved-preview code copy: `splinter/scripts/v2_preview_approved`.

**Lessons for the next reel:**
- Plan true sub-frame motion blur from the start (render K moments inside the shutter and merge) for Python-driven animation. Optical-flow blur (`mblur.py`) is fine only for slow moves.
- Crowds: per-frame separation makes cells jitter; bake once as a sequential simulation and smooth it.
- Subsurface (Burley) works in EEVEE here. See-through cells = dithered Transparent mix; `use_transparent_shadow` on membranes made frames take minutes.
- Keep organic fluid shapes low and wide (a bead on a neck reads as phallic; a scar capsule read as genitals).
- Reusable CC0 hand rig: `assets/human_base_meshes/hand_rig.blend`.
- D: was down to 11 GB free during renders: merge and delete pieces as you go.
- Blender MCP add-on is protocol 16 (needs 19): Sketchfab search fails until it is updated.
