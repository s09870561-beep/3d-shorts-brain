---
name: project-ripcurrent-reel
description: "Rip current reel: VO LOCKED 2026-12-14 in ripcurrent, shot table is next; next reel after free-fall; lightning was my other pitch"
metadata:
  type: project
---

On 2026-12-14, after the free-fall finals, the user asked for the next topic, then "another one", then a script "for this topic" with a 20 M view goal. I took "this topic" as the rip current (the last pitch) and said so. `ripcurrent\SCRIPT.md` v1: 113 words, about 38.6 s, hook "Pick a spot to swim. The wrong one drags you out to sea in sixty seconds.", loop line "Tomorrow, the water looks calm again. So...". Script used as is for the locked VO.

The other pitch was a lightning strike ("Your hair already knows", Roy Sullivan struck seven times); its facts are unchecked.

**Why:** follows the [[project-sniper-pipeline]] formula, plus a viewer choice in the first 2 s and a comment question.

**How to apply:** "60 s" needs a strong rip (5 ft/s), never call it average. Keep "float" before "swim sideways". Never show the human chain as a method to copy. No family names. 

**VO LOCKED 2026-12-14** (user chose A after the three versions were offered): `ripcurrent_vo_LOCKED.wav`, read-only, N=1117, 37.23 s, -15.5 LUFS, no tempo change; words, beats B01-B11 and cues in `ripcurrent_timestamps.json`. The user kept "You swim for shore" although I warned that Whisper hears "for sure": do not reopen it, the captions show the word. `SHOT_TABLE_v1.md` (27 shots) APPROVED 2026-12-14. Gate 0 is a water test. On 2026-12-14 the user asked me to delete what is not needed: 9.6 GB of old preview frames removed from _temp (list in `_temp\cleanup_2026-12-14_deleted.txt`), D: now 13 GB free. All final render frames were kept.

**Gate 0 build (2026-12-14):** `ripcurrent.blend` is open in the GUI; scripts in `ripcurrent\scripts\`: `water.py` (pure numpy sea: z, foam, age, depth, lean as a function of x, y, t), `r1_sea.py` (meshes, materials, sky, sun, comp; loaded into `bpy.app.driver_namespace["rc"]`; calls: `set_focus`, `sea_update(t)`, `camera`), `w1*_*.py` (foam, ripple, caustic and billow tiles), `w0_aerial.py` (USGS NAIP public-domain photo of the real beach, sandbars and rip gaps visible). World: x along shore, y out to sea, rip at x=0, bars at y about 50. Half-res about 10-12 s/frame including the sea update.
- Water lesson: bump the reflection only, light the water body with a nearly flat normal, else it looks like wet rock. Whitewater needs rounded domes (billow), not cell-web noise (spikes).
- Gate 0 delivered 2026-12-14: `previews\water\WATER_{above,waterline}_full.png` + `_motion.mp4`, awaiting the user's verdict. Full res at 64 samples cost 55 s (above) and 103 s (waterline) per frame = about 24 h for the reel: speed this up before the final. Known flaws: foam ends in too straight a line beside the channel. Next after OK: Gate 1 heroes f72, f420, f995 (needs swimmer + crowd).

**Full animation preview (2026-12-15):** the user skipped the hero gate ("build and create complete animation and render in low resolution"). Delivered `previews\RIPCURRENT_preview_v1.mp4` (all 27 shots, voice + clock + captions, NO music/SFX, no motion blur), awaiting verdict. Frames in `_temp\rip_prev1` (432x768, 8 samples, about 8 s/frame, 2.5 h).
- Scripts, in load order into `rc`: `nodes.py, r1_sea.py, p1_people.py, p2_pose.py, w3_world.py, s4_shots.py, r5_render.py`; then `cast()`, `PP={n:Person(n)}` for YOU,G1-3,F1-3, `crowd()`, `bake_all()` (fills BK, 1 min), `ringmats()`, `find_break()`; `go(f)` poses any frame; `rs_start(frames,out,w,h,samples)`. Re-exec of `s4_shots.py` empties BK: save and restore it, then call `find_break()`. `mux_preview.py` makes the video or `--sheet`.
- People: CC0 Blender Studio bodies (man and woman share topology) with my own 54-bone rig, Mixamo clips as `clips\*.npz`. HumGen trial content was rejected: its skin is watermarked TRIAL.
- Known weak points for the final: helmet-like hair, stiff face in f534-561, empty blue under the cut-open beach (f318-350). Credits in `CREDITS.md`.

**Fixes + final render (2026-12-15, user: "do fixes and start full quality rendering"):** `scripts\p3_face.py` (YOU shape keys blink/jaw/brow_up/eyes_side, `face()`; clear() resets them), `scripts\p4_hair.py` (`hair_fix()` tapers the shell into the scalp, `hedge`/`hhas` attrs; `hair_mats()` strands + wispy alpha edge; baked crowd meshes lack `hhas` so stay opaque), S14 re-acted and pushed in, cut-face sand 60 m deep. Backups: `s4_shots_preview_v1.py`, `w3_world_preview_v1.py`, `ripcurrent_preview_v1.blend`. Exec order now adds p3_face, p4_hair, r6_final after s4_shots.
- Motion blur works on code-driven animation: a `frame_change_pre` handler `rc_frame` calls go(frame+subframe); EEVEE calls it at the shutter subframes. go() picks the shot with `s[0]-.5<=f<s[1]+.5`. Steps per frame from preview optical flow (`plan_blur.py` -> `render_full\blur_plan.json`: 1/3/6/10).
- Full res is cheap here: 32 spp, 1080x1920, about 15-30 s/frame (55 s on waterline close-ups), not the 55-103 s of the Gate 0 test. `r6_final.py` `rf_start()` renders in the GUI timer into `render_full\` (every 8th frame first, log.txt), started 09:15.
- Real cost measured on the every-8th pass (140 frames, 09:15-11:07): mean 47.5 s/frame (28-63 s by shot), so the full run is about 15 h, finishing around 01:00 on 2026-12-16. The every-8th sheets showed no new faults.
- 2026-12-15 ~21:10 the GUI reloaded ripcurrent.blend (same process, cause unknown): driver_namespace and the frame handler were wiped, the render queue silently died. Rebuild WITHOUT cast()/crowd()/bake_all() (they would undo the hair/face fixes or change the crowd): exec nodes, r1_sea, p1_people, p2_pose, w3_world, s4_shots, r5_render, p3_face, p4_hair, r6_final; `PP={n:Person(n)}`; fill BK from the saved mesh names `B_wk/B_cw/B_tr/B_id/B_ch_<name>_<i>`; ringmats(); find_break(); rf_start(). Parity check on f676: mean diff 0.74/255 (sample noise only). The PC also slept 16:20-18:35; `scripts\keep_awake.ps1` now holds it awake until DONE.txt.
