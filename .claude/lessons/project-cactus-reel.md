---
name: project-cactus-reel
description: "Cactus spines reel (2026-12-10) — built + polished; full-res FINAL masters delivered 2026-12-11; sound mix v5 done; state-snapshot background render pattern"
metadata:
  node_type: memory
  type: project
  originSessionId: e6a3f88e-ccde-411f-89c1-9e62fa377bf7
  modified: 2026-12-10T06:11:27.238Z
---

Cactus spines reel, folder `cactus`. The user approved `SCRIPT_v1.md` (not `SCRIPT.md`, which is a v2 draft) on 2026-12-10.

VO: 3 Lawrence v4 takes (seeds 11/23/37). The user asked me to pick, and I chose C (s37): falling statement on "Ninety-five percent, gone", steadiest pitch and level. A (s11) read the stat as a question. Locked as `cactus_vo_LOCKED.wav` (29.8 s, N=894, −15.5 LUFS / −1.5 dBTP, read-only). Master script: `vo_takes\master_C\master_C.py`. Timings: `cactus_timestamps.json` (8 beats B01–B08).

**Why:** the shot table must be timed to this locked file.

**How to apply:** the next step is the Shot Table approval gate (CLAUDE.md §2), timed to `cactus_timestamps.json`. Tools: Whisper runs in `_temp\stt_venv` (decode with ffmpeg first because of a PyAV bug); torchaudio and librosa are in system Python. Recipe: [[feedback-vo-natural-delivery]], [[feedback-vo-pick-by-ear]].

The user approved the locked VO on 2026-12-10. `cactus/SHOT_TABLE_v1.md` was written the same day and is awaiting "Approved". Its spine: one spine and one pair of tweezers carry the whole reel. The tweezers lift a pork slab in the hook, fail twice in S03 (rip, then rewind and snap), and do the fix in S06-S07. The last spine drops into the pork, so frame 894 = frame 1. Camera voices: Specimen 85-100, Witness 50, Procedure 40 overhead, Reveal 35. Hero frames: S01 f65, then S02 f155.

**Build (2026-12-10):** the user approved SHOT_TABLE_v1. Launch Blender with `D:lenderlender-5.2.4-windows-x64lender-launcher.exe`; the MCP add-on (protocol 16) connects on its own.
- `cactus/cactus.blend` is set up by `cactus/scripts/common_c.py`: veins-style setup, Khronos PBR Neutral, collections 01_Hand to 08_Asset_Anchors, AUDIO_SYNC plus markers S01-S08. In 5.2 use `se.strips`.
- Sketchfab imports are in: PORK_SLAB (has painted green herb on its ends: mask it), OPUNTIA, TWEEZERS (texture missing: shows green), GLUE_BOTTLE, FISH_HOOK.
- Credits: `assets/cactus/SOURCES.md`. Poly Haven has only the cutting board. generate_3d is off.
- Next: import cleanup, the hand rig, the cyan sky world and lights, the procedural spine, then hero frame S01 f65.

**Hero S01 f65 (2026-12-10):** `cactus/stills/hero_S01_f65_v7.png` (compare: `compare_hero_S01_v7.png`). Measured: luma .51, sat .66, 0 % near-black (Zack .47-.50 / .67-.77 / 0-.3 %). Rebuild from MCP: exec `look_c.py`, `spine.py`, `clean_pork()`, `hero_s01.py`; a full-res 64-spp still takes ~9 s.
- Look: Zack's cactus sky is deeper blue than his veins sky. Use SKY_TOP #0F6FB4, MID #2793D2, LOW #58B4E2, plus a sky vignette toward #0A3F73.
- Spine: drawn about 4x life thickness (r 2.1 mm, L 44 mm) so it reads; any thinner reads as a hair on the cyan.
- Tweezers are posed face-on: edge-on, their slanted tips flared and read as a gap. The tip mesh is closed via the `rest_co` attribute.
- Pork herb: the green herb was painted onto raised leaf geometry. Fix that worked: mask (G>.85R & G>1.05B, edge -.05..+.02, plus blue specks), then fill with a texture clone (UV offset -.47,+.21), falling back to the fat colour where the clone hits black atlas gaps. Flat or noise colour still read as a patch.
- The pork hangs with its COM under the hook point (14 mm from one end, -54 deg), yawed 22 deg. The rind tent is a Subsurf + Hook empty lifted 3.5 mm along world up.

**Animation S01-S02 (2026-12-10):** `cactus/scripts/anim.py` computes every frame from the frame number (`apply(f)` + a frame_change_pre handler). No keyframes.
- Load from MCP: exec common_c, look_c, spine, barbs, fx, hero_s01, hero_s02, anim and preview into ONE dict, stored as `bpy.app.driver_namespace["cactus_ns"]`. Then call `setup_anim()` and `install_handler()`.
- The hook point is now 14 mm from the min-x end (`HOOK_END -1`). The max-x end carries the herb, and hooking 28 mm in made the slab hang sideways and small.
- Macro camera: put it on the far side from the hanging slab (`macro_dir`). Seen from the front, the slab blurred over 60 % of the frame.
- The spine bow is rebuilt from its formula (SPINE_BEND, shared with barbs.py). A cached rest pose desynced the shaft from its barbs.
- Fish hook: a flipped J (point and barb down, beside the spine's barbs), mirrored. Local -Y of the mesh is the point side. The camera pans and pulls back 1 cm for the beat.
- Preview: `preview.py` `prev()` builds a 9:16 contact sheet. `pb_range()` renders playblast chunks (~2.5 s/frame at 30 %, 10 spp) inside the GUI; don't run a second Blender on the 4 GB GPU.
- The look tool crops to landscape, so judge vertical framing only from real 9:16 renders.
- Playblast v1 for S01-S02: `cactus/previews/pb_S01_S02_v1.mp4`.

**S03-S08 + half-res preview (2026-12-10):** the user asked for a complete half-res preview. Delivered as `cactus/previews/preview_half_v1.mp4` (540x960, 16 spp, frames in `_temp/cactus_half/`, about 4 s/frame in the GUI).
- Sets: skin slice at (3,0,.30) (`set_skin.py` / `anim_k.py`); hand at (-3,0,0) (`set_hand.py`, `set_fix.py`, `anim_h.py`); `anim_late.py` dispatches f>=200.
- Set changes ride the screen-space sky: spine-relative pose blends (`match_pose`, `apply_loop`), or a 58 deg `tilt_pose` crane-over for S03 to S04 (330-352). The loop lock was checked numerically at 894.
- Traps:
  - `rig_cam()` resets the sensor to 36 mm, which made shots 3x wider. Inside per-frame code read `D.objects["CAM_RIG_MASTER"]` directly; only `cam_apply` may call `rig_cam`.
  - Camera framing that reads a live mesh (sheet centroid) follows that mesh when it is animated away. Subtract the fly offset (`cactus_fly`).
  - `cam_state_h` returns None from 877; callers must clamp f.
  - Never hide a big object in one frame. Fly it out (sheet 834-846), or move it out of frame before a world swap (`hand_withdraw` 876-881, swap at 882).
- An MCP render longer than 180 s times out but Blender keeps rendering. Wait on the output PNG with a Bash `until` loop.
- Next: the user's notes on the preview, then the full-res sub-frame-blur render, compositor, SFX and music, and captions.

**Polish pass v2 (2026-12-10, user: "fix tape / tweezers / shine + improve as much as you can"):** `cactus/scripts/polish.py`. Exec after anim_h, then call `polish_all()` and `cactus_compositor()`. The v1 frames are archived in `_temp/cactus_half_v1/`.
- Tape: Blended render method; alpha only at the true rim (edge .8-1.25), because the `edge` attribute ramps across the whole strip; fresnel glossy mix .32. The bump noise caused the "frosted" look.
- Tweezers: the non-camera world is a dim .32 grey, so polished metal read black. Fix: a Reflection-vector soft-box ramp added as emission .55.
- Skin shine: the band moves along palm F*.8+A*.6 (props `glint`, `glint_pos`) over 846-874, plus SPARKLE_0-2 star cards at 855/861/867. It lands before "gone" (875).
- The 95% pop sits at .88 x focus distance, so it stays sharp. The compositor: fog glow, dispersion, vignette, warm-mid grade.
- Re-running mat_replace numbers old materials (Tape_old.002), so swap by prefix. The tweezers are unhidden in apply()/late_common, because otherwise anim_h's hide leaked into S01.
- The first frame rendered right after exec'ing the scripts can be stale. frame_set twice before a render.

**Full render + sound (2026-12-10 evening):** the user asked to "start the full quality rendering and do a master and perfect sound design".
- Background render without the GUI:
  - `bg_init.py` execs the namespace scripts, then `state_io.load_state` loads a pickled GUI state from `render_full/ns_state.pkl`, with a function-hash parity check (BG_FN_MISMATCH must be empty).
  - Compile the trimmed AST of hero_s01/02. Unparse changes the code hashes.
  - `apply()` is not pure. A worker replays apply(894) and then frames 1..start-1 before its chunk (16 s or less).
- Sub-frame blur:
  - `plan_full.py` sets K moments per frame from on-screen motion (K=1 if under 5 px, else ceil(m/9) up to 10).
  - `render_full.py` is the worker; `run_full.py` is the manager (chunks of 30, kills a hung run at 900 s, 4 tries, merges moments).
  - Started 18:10 with 3,268 renders at 32 spp; ETA about 7-9 h.
- `finish_full.py` runs detached:
  - It waits for ALLDONE, verifies the frames and the seam, and re-solves captions on the final frames.
  - It writes `cactus_FINAL_1080x1920{,_no_captions}.mp4` and measures LUFS/TP into `render_full/finish.log`.
- Captions (`scripts/post/captions.py`) use a DP placement over all captions. Per-height cost:
  - non-sky .35, edge-density detail up to 1, near-white (min ch > 178) 1;
  - plus distance from 998 px and a jump penalty between neighbours.
  - PROTECT zones keep the payoff sheet (786-833) clear.
  - A binary sky-mask with greedy smoothing either jumped around or got stuck.
- Sound: `audio/mix_cactus.py`, final v5 (-14.5 LUFS, -2.4 dBTP, -2.3 after AAC). The EL slots `air_bed` and `pluck` came out silent and fall back to real recordings.
  - Music: The Mountain "discovery", stretched to 15 bars and re-cut by bars.
  - Credits: `CREDITS_sound.md`.
  - Review file: `previews/preview_half_v2_SOUND_v5_CAPTIONS.mp4`. The user's ear decides.
- Render finished 2026-12-11 03:17 (9.13 h, 0 missing). The finisher wrote both FINAL mp4s: 894 frames, -14.6 LUFS, LRA 2.7, -2.3 dBTP. The seam diff (f894 vs f1) of 20/255 is the whip-landing arrival blur on 894, by design.
- 2026-12-11: the user approved deleting `_temp/dragon` (11 GB); D: now has 14 GB free.

**Sound v6 (2026-12-11, user: "proper, highest quality sound design"):** `audio/mix_cactus_v6.py` → `cactus_mix_v6.wav` (-14.4 LUFS, LRA 1.4, -2.2 dBTP after AAC). Muxed as `previews/preview_half_v2_SOUND_v6_CAPTIONS.mp4` + `cactus_FINAL_1080x1920{,_no_captions}_SOUND_v6.mp4`; the v5 FINALs are untouched. It is awaiting the user's ear.
- Every cue is placed from the anim_*.py windows and easing (copied into the script), not the shot table. `vfollow()` drives textures by the picture's progress curve; `grains()` places real micro-transients; `mwhoosh()` follows the measured frame-diff speed (`_temp/cactus_sd6/flow.json`). The rewind scrubs the attempt-1 foley along a = 62 (1 - ease5).
- 30 new CC0 sources are in `assets/cactus/sfx/` (sources.json); the EL foley is now only a top layer.
- Audit tools are in `_temp/cactus_sd6/`: audit_mix.py, audit2.py (cue level vs VO phone p95, mono loss), synccheck.py, local_wer.py, spec.py.
