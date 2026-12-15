---
name: project-freefall-reel
description: "Free-fall reel (Alan Magee 1943): preview v2 accepted 2026-12-14, full 1080x1920 render finished 2026-12-14, final MP4s in freefall\\ (with and without captions), sound mix v1 not yet judged by the user"
metadata:
  type: project
---

Folder `freefall`. On 2026-12-14 the user agreed to pause [[project-meteor-reel]] and asked for a free-fall script with the strongest hook and best retention for YouTube Shorts views.

State: `SCRIPT.md` v1 (107 words, hooks A/B/C, A recommended: "The ground hits you in eighty seconds. Unless you hit something else first."; ends "You will." into the loop). APPROVED with hook A 2026-12-14. **VO LOCKED 2026-12-14** (user let me pick, I chose A): `freefall_vo_LOCKED.wav` (read-only, N=1097, 36.57 s, -15.5 LUFS, no tempo change), words and cues in `freefall_timestamps.json`. `SHOT_TABLE_v1.md` (24 shots) APPROVED by the user 2026-12-14. Scripts in `vo_takes\` (splice.py, finish.py).

**Why:** the [[project-sniper-pipeline]] formula with one character and obvious danger in frame 1; meteor's hook frame was weak and needed many acted kids.

**How to apply:** 80 s is only true for a feet-first fall (spread = 110 s), so the animation must show feet-first until the spread beat, where the clock jumps +20 s. Magee was unconscious: never show or say he steered. No building jumps.


**Gate 1 (2026-12-14):** heroes in `freefall\previews\hero\` (HERO_f020, f489, f928, sheet HEROES_gate1.jpg) await the user's verdict. No shot is animated yet; next is blocking all 24 shots + playblast (Gate 2). Full-res frames take 4-8 s.
- Scene `freefall.blend`, scripts `freefall\scripts\f1_ortho` (IGN photos) -> f1b_grade -> f2_world -> f3_rig (runs once on the raw import) -> f4_dress -> f6_station -> f7_air (clouds, air streaks, glint, comp) -> f9_fixes (rerun after f6/f7) ; `f_lib.py` = pose/reach/aim helpers, `f8_heroes.py` = hero(frame) states. `f1_maps.py` is abandoned.
- Scale is real: `W_ROOT` sits at z = -altitude, faller and camera stay near the origin. Station is at the map origin.
- B17_Body + 4 props imported, still hidden, not lit or tested in a shot (texture looked very dark).
- IGN Geoplateforme WMS (data.geopf.fr, no key, Licence Ouverte) gives real aerial photos of France: 4x4 tiles, retries needed.
- Sketchfab downloads work without an API key because the Sketchfab plugin is signed in; the per-scene "use Sketchfab" tick is off in every new file.
- Fresnel and Layer Weight (Fresnel) go white on back faces: feed IOR through Backfacing, use Facing for edge glow.
- Cloud VDBs rendered to alpha cards (f5_cloudcards.py, CPU, ~8 min each, only 2 of 8 done): never while the GUI is open, it crashed Blender.

**Preview v1 (2026-12-14):** user asked for 7 fixes (cloth wind/blur/DOF, hard sun + blacks, new poses, smash, clouds, leather/buckles, modern roads removed) + the full animation. All done: `previews\FREEFALL_preview_v1.mp4` (540x960, 1097 frames, VO only, no music/SFX). Awaits the user's verdict before the 1080x1920 PNG render.
- Pipeline now: `f12_shots.py` (shots as functions of f) -> `f12_bake.py` `bake()` -> `f15_render.py` `rs_start(frames,out)` timer render inside the open GUI (~5 s/frame half-res) -> `mux_preview.py` (overlays, captions, VO; `--sheet f1,f2` for contact sheets). `go.py` calls noanim(): always re-bake after it.
- Known weak spots I told the user: clock over the helmet in the goggles close-ups, air wisps in the spread shot still line-like, one roof beam crosses the hole.
- Camera aimed near straight up: never build it with to_track_quat per frame (pole flip, 106 deg in 3 frames); rotate the previous view by rotation_difference and add roll separately.
- D: had 5.8 GB free; full-res PNGs need about 3.7 GB.

**Hook v2 (2026-12-14):** user liked preview v1 except the hook. Rebuilt f1-127 (S01, S01B, S01C, S02) and the loop into it; extra objects from `f18_hookfx.py` (ST_Sheen, ST_Spray, ST_Web). Delivered `previews\FREEFALL_preview_v2.mp4` + `HOOK_only_v2.mp4`; old hook kept in `previews\pv1_oldhook` and `FREEFALL_preview_v1_oldhook.mp4`. Never reuse a material name: M_Web is the strap webbing, the crack is M_Crack. Wait for DONE.txt before touching the scene while a render timer runs.

**Final render (2026-12-14):** user accepted v2 and asked for final quality + captions. 1097 PNGs in `render_full` (32 samples, ~15-19 s/frame inside the open GUI via `rs_start`). Finals: `FREEFALL_FINAL_1080x1920.mp4` and `FREEFALL_FINAL_1080x1920_nocaptions.mp4` (`overlay_final.py OUT --audio audio/freefall_mix_v1.wav [--nocap] [--cy .52]`); post text in `POST.md`, sound in `audio/mix_ff.py` (checked by meters and Whisper only).
- Captions sit at 69 % height, not the usual 52 %, because 52 % covered the chest/mask; user told, verdict open.
- Full-res showed faults the half-res preview hid: comb stripes in cloud slices (`f20_cloudgaps.py`) and a roof glint flaring on the lap (`f21_glint.py`). Render every 8th frame first and check it before the rest.
- Motion blur steps=1 smears fast landing shards into a full-frame sheet for one frame (f963): re-render that frame with 8 steps. `_temp/chkfull.py` (frame-difference scan) found it.
- The laptop slept on low battery mid-render and the timer did not resume: ask for the charger BEFORE a long render. After a Blender restart, re-render one finished frame and diff it, then call `rs_start` again (it skips existing files).
