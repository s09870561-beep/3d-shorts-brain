---
name: project-skybullet-reel
description: "Sky-bullet reel (Sniper follow-up, from the 2026-12-17 channel analysis): SCRIPT.md APPROVED 2026-12-17; VO A LOCKED 2026-12-17 (N=1201, 40.03 s); SHOT_TABLE_v1 APPROVED 2026-12-17; all 14 shots blocked + half-res preview, overlays (mux_sky.py) and sound v1 (mix_sky.py) 2026-12-17; user delegated every gate"
metadata:
  type: project
---

Topic chosen by the user on 2026-12-17 from `reference/channel_analytics/NEXT_IDEAS_2026-12-17.md`. Topic: a bullet fired straight up returns in 49 s, base first, at about 330 km/h; a tilted shot stays point first and kills; the 1919 US Army Miami tests (500+ shots, 2 landed in a bucket, men under an armour-plate roof).

- `skybullet/SCRIPT.md` (112 words) **APPROVED 2026-12-17**. Facts come from Hatcher's Notebook ch. "Bullets From the Sky" (pp. 512-518). Full text is in `_temp/hatcher_dl/hatcher.txt` lines 34080-34480 (local only; the archive.org fetch tool truncates it, so download it with curl). The OCR "40.2 s" is really 49.2 s.
- VO (2026-12-17): DNA pipeline copied into `skybullet/vo_takes` (splice at "comes back for you.", new pause table, new wcheck numbers). 3 hook seeds (stab 0.5) × 3 body seeds (0.75), all 9 spliced and finished in `vo_takes/fin/`. Listening versions: A = h23+b23 (40.03 s), B = h37+b37 (39.97 s), C = h11+b11 (40.50 s). All pass Whisper ("brakes" heard as "breaks" = homophone). **LOCKED = take A** (`skybullet/skybullet_vo_LOCKED.wav`, read-only, N=1201). The user delegated the pick; I chose A for its hook energy. Word stamps, beats S01-S12 and cues are in `skybullet/skybullet_timestamps.json` (`vo_takes/master_A/` fa/refine/stamps). `SHOT_TABLE_v1.md` **APPROVED 2026-12-17**.
- The user asked NOT to push this reel to git yet (2026-12-17); on 2026-12-19 the user said to push everything, so its text files are now in git (media stays local, per .gitignore).
- Whisper: `_temp/whisper_models` medium snapshot is incomplete (no model.bin). Pass the small.en snapshot folder path to wcheck.py instead.

Related: [[project-sniper-pipeline]], [[reference-channel-analytics]].

**Build (2026-12-17), `skybullet/skybullet.blend`, scripts in `skybullet/scripts/`:**
- `b0_base.py`: scene, collections, CAM_RIG_MASTER/CAM, the .30-'06 M1906 BULLET (28.3 x 7.82 mm, flat base, open lead base, cannelure), compositor CMP_SKY.
- World: PH homecoming_center_rooftop 4k, mapping Z 164 deg, env clamped (MINIMUM 3.2), strength .75, camera-ray saturation 1.35 / value 1.12. Key = SUN lamp az -20, el 52, 4.5 W, angle .55 deg. KEY_CARD = camera-parented area light, specular only, for copper highlights.
- Shooter = DNA "Eric" appended (collection ERIC_SRC; ERIC_ROOT turned 180 deg so he faces -Y). Rifle = Sketchfab Tnkii "Hunting Rifle" 5df7cc598b134b1cb19d41669df05c4b (CC BY), scale 0.56 = 1.12 m; anchors T_GRIP/T_FORE/T_MUZZLE/T_BUTT/T_WRIST_*. Glue: the IK constraint fails on this glTF rig, so `arm_ik.py` reach() is an analytic two-bone solve over `pose_lib.py` (copy of dna e1_pose).
- `b1_party.py`: PH patio_tiles floor (object coords + box), parapet, 7 cloth tables, PH outdoor chair copies, 50 latex balloons (Sketchfab leha_pu "Air Balloons" 72fedbfe779d475586e31f2ef2920d2e, CC BY, one template), string lights. Hero bunch BAL_H*/STR_H*.
- Balloon lesson: a subsurface radius near the object size (0.3 m on a 0.3 m balloon) turns latex grey. Use about 0.02 m. Backlit balloons read dark, so put them on the anti-sun side.
- Hero f29 = camera 6 cm from the bullet, 24 mm, f/8, looking up 25 deg toward the anti-sun bunch. `scripts/r_still.py <f> <out> <pct>` = background still. Full-res still about 90 s including about 40 s compile. luma 109, 0 % crushed.

**Blocking + finishing (2026-12-17), the user delegated every gate ("do what you want"):**
- Whole reel = `go(f)` in `scripts/s_shots.py` (shots registered with `@shot(a, b)`, fractional f for motion-blur subframes), driven by a frame_change_pre handler. `s_load.py` execs it as module "sky" into `bpy.app.driver_namespace` because every MCP call has its own Python namespace. Persistent state = `driver_namespace["sky_state"]`. Background render: `scripts/render_preview.py` (execs s_load, then `-a`), chunks in `previews/run_pv1.sh`; ~2 s/frame at 50 % / 8 spp with the GUI still open (no GPU OOM at this size).
- Set builders: b2 world (clean gradient "miami" sky for aerials, because the HDRI horizon shows a modern skyline), b3 city (procedural, TARGET 3 km), b4 trees (GN instances), b5/b7 FX kits, b6 Miami 1919 tower, b8 VDB clouds, b9 seated soldiers.
- EEVEE traps found: camera clip_start 0.005 killed all sun shadows at city scale (set clip per shot, 1 m for aerials); a full-size ground quad hid the sea (use a coast strip); a default 1000 W point light was secretly lighting the hero frame (delete defaults); VDB clouds need volumetric_tile_size '2'; a GN Object Info source that is hidden is not evaluated (park it at z -600 instead).
- Character traps: Renderpeople Manuel standing at the origin overlapped Eric and looked like "face artifacts"; Eric's hold pose has the head pitched 51 deg DOWN (head-bone local x = skull up), so "look up" = head -68 deg about armature-space X.
- `scripts/mux_sky.py`: PIL overlays (flight clock f151-526 stopping yellow at 49.2, 0 km/h, 330 km/h speedometer, 19 / 1 DIED / 1919 / MIAMI / 500+ / 2 pops, one-word captions at 66-70 %), 1919 sepia-to-colour wipe + fading grain f870-1192, any input size -> 1080x1920.
- Sound v1 `audio/mix_sky.py` (from mix_dna.py): music Paul Yudin "Discovery Epic" 162477 (the sniper track 375354 is almost all sub-bass: -27 dB in the 300-3k band, inaudible on phones); re-entries only after silences (drop on "stops" f221, cut f488 before the thud, comic pause 1040-1088), pre-roll for the loop seam. New CC0 kit `assets/skybullet/sfx/`. -14.6 LUFS / -2.7 dBTP / LRA 1.7, speech margin median 11 dB.
- Full-res render (`scripts/render_final.py`, `scripts/run_full.sh`, 30-frame chunks, 48 spp, shadow_pool 1024, jittered DoF): ~25-30 s/frame with the GUI open. Defocused foreground objects whipping past a fast camera (balloon chase f20-67) get hard-edged pale shells from EEVEE motion blur, and neither 24 steps nor 8-subframe averaging fixes it (the averaged copies show); render those frames with blur off. An 85 mm close-up at 0.8 m needs about f/14 or nothing is sharp.
- Preview v1 = `previews/SKYBULLET_preview_v1.mp4` (half-res frames upscaled, overlays, sound v1). Whisper on the phone-band mix: every word right.

**FINAL (2026-12-17 21:30):** full-res render finished in ~9 h (1201 PNG, 2 chunk retries, 0 missing). Masters: `skybullet/SKYBULLET_FINAL_1080x1920.mp4` (+ `_nocaptions`), sound v1. Measured on the MP4: -14.6 LUFS, LRA 1.7, true peak -1.8 dBTP (AAC adds ~0.9 dB over the wav's -2.7). Loop: camera at f1201 = f1; f1 differs only by the muzzle flash and recoil blur, so the loop lands on the shot. Not pushed to git (user's request); awaiting the user's ear and upload decision.

**Typography redo (2026-12-18, user: "captions and typography exactly like sniper"):** the PIL text in mux_sky.py (no outline, captions jumping between 42 % and 73 % height, stats at different heights stacking: clock over km/h) was replaced by `scripts/overlay_sky.py` -> `captions/sky_FINAL.ass` (libass, sniper styles copied: Montserrat ExtraBold, 5 px dark outline + offset blurred shadow layer, one-word captions FIXED at y=1330, 104 px, key words 116 px yellow/coral; ONE top stat slot, 150 px at y=300 + 46 px label at y=398, POP/slam as sniper; the clock yields the slot to the km/h beats and slams back). `mux_sky.py --ass captions/sky_FINAL.ass` burns it in (paths must be absolute: ffmpeg runs in captions/). Only the captioned master is wanted now (user); the old `_nocaptions` file still has the old PIL stats. Baked 3D labels (2.7 km, 828 m TALLEST BUILDING, PUERTO RICO) unchanged.
- libass digit cells: `\fs` sizes Montserrat by its WIN ascent+descent (1.562 em), so fs150 = 96 px/em; fixed digit cells must be ~64 px apart (digit-dot 44 as sniper). Cells sized from PIL at the same number (100 px) read as "2 5 4".

**v2 "studio grade" pass (2026-12-18, user aim 10 M views).**
- Measured: luma 115 overall (fine). The problems were flat looks:
  - f276–351: bullet on a plain gradient;
  - f376–476: grey fall;
  - f751–851: near-black Puerto Rico night of white dots;
  - f876–1026: flat cyan toy sea;
  - f151–256: static aerial.
- Fixes in `skybullet.blend` + `s_shots.py`:
  - **Real Poly Haven `sunflowers_puresky` for camera rays in every "miami" (aerial) shot.** World nodes `PSKY_*`: factor = miami × Is Camera Ray × (1 − night) × smoothstep(z 0 → .12) so it fades into the horizon haze. Without that fade there is a hard seam at the horizon.
  - Sky grade: HS sat 1.4, value 1.45, gamma 1.3 (the world strength .75 multiplies it).
  - **Per-shot sky rotation:** scene prop `psky_rot` → Attribute → Combine XYZ → Mapping rotation. Set by `psky()` in `go()` from `PSKY_ROT` (s05 = 90°, so the bullet sits on clean blue with soft cloud; others 25°).
  - Sea `M_MI_Water`: base (.015, .085, .13), rough .06, noise .25/2.2, bump .32.
  - Night city `M_City`: window emission ×8 in orange (1, .55, .22). At ×14 the city reads as white noise. Night world strength .25 → .45.
  - s04: slow orbit −60° → −50°.
- Partial re-render: 959 changed frames (67–109, 150–482, 610–1192; `render_v2_frames.json`) via `SKY_OUT` / `SKY_ONLY` env vars in `render_final.py` and `scripts/run_v2.sh` (waits for `dna/render_v2/DONE.txt`).
- `_temp/finish_sky.sh` then builds `SKYBULLET_FINAL_v2_1080x1920.mp4` (sound v1, `sky_FINAL.ass`). The old final is kept.

**v3 edit + sound v2 (2026-12-19, user: "a lot of pauses" + "a whoosh on every camera moment").**
- `scripts/edit_sky.py`: 20 pause tails cut with the picture (117 frames, 3.9 s; N 1201 → 1084, 36.1 s). Kept on purpose: the "kilometres..." dead hang (shortened only) and the comic pause before "Two". A cut planned at 365–371 would have removed the reel's fastest whip (f364–367); moved to 368–371. Check a move list before placing cuts.
- `audio/mix_sky.py` (VER=v2, EDIT=edit_sky): new "cam" bus; moves measured from optical flow of the v2 video (`audio/flow_v2.json`); 11 new camera whooshes plus a reversed-swish + thump on 3 plain shot changes; the long-push whoosh moved 676 → 681 (off the trimmed pause, onto the flow peak). The shot change at 973 stays dry because "Over" starts on the cut. Speech margin unchanged vs v1 (median 10.7 vs 10.9 dB; the weak words were already weak in v1).
- `mux_sky.py ... --edit edit_sky` with `captions/sky_FINAL_cut.ass` → `SKYBULLET_FINAL_v3_1080x1920.mp4`. v1 mixer kept as `audio/mix_sky_v1_backup.py`.
- **Sound v3 (same day, user: "sound design cannot hook the viewers").** Measured the cause first: music median −29.9 dB vs −22.3 in the DNA fix the user liked. v3 = the sniper track (leberch "Suspense Mystery" 375354, beat-tracked: the rifle, the base-first drop and the second shot each land on a beat) at −18, full from frame 1, only the story drops kept; a motion-air layer (real skydive air rush, level = measured camera speed); risers + sub hits on 2.7 km, 330 km/h and "19"; the buried spin whirr raised 5 dB. Result: music −22.5, speech margin median 12.3 dB (up from 10.7), bed never more than 8 dB under its median except the 1 s comic beat before "Two". **Rule: when a mix "doesn't hook", measure the music level against a mix the user approved before adding more sounds.**

**v4 edit (2026-12-19, user: "remove pauses and boring part").** Measured first: after v3 the VO had only 0.88 s of silence in 36.1 s, so the "pauses" the user felt were **picture holds** (camera still while the voice runs), not voice gaps. Per-frame motion of the v3 video (90x160 frame diff, `_check/v4/motion_v3.npy`) put the stillest stretches at the dead hang (intentional), the plank ("lucky shot"), the walking man ("who never saw the gun") and the far platform ("straight up"). Only one of those lines could go without losing a fact: **"straight up."** after "Over five hundred shots," (old 1018-1038; the stat label already says SHOTS STRAIGHT UP).
- `scripts/edit_sky_v4.py` = v3 cuts + (1018, 1039), plus **picture retime**: `frames()` resamples the picture of old 1000-1043 into its kept audio length (about 1.9x), so the slow pull-back just speeds up instead of jumping; voice/SFX/captions use the plain cut (KEEP). The retime starts after the gun hammering (979-999), so those shots stay in sync. The music was already out there for the beat before "Two", so the music edit is clean.
- Built with `VER=v4 EDIT=edit_sky_v4 python audio/mix_sky.py`, `EDIT=edit_sky_v4 python scripts/ass_cut.py captions/sky_FINAL.ass captions/sky_FINAL_cut_v4.ass`, `mux_sky.py render_v2 ... --edit edit_sky_v4` -> `SKYBULLET_FINAL_v4_1080x1920.mp4` (35.43 s, N=1063, -14.4 LUFS, LRA 1.5).
- **Lesson:** when the user says "pauses" but the VO silence is already under ~1 s, measure picture motion: the fix is a cut of the words over a still shot, or a re-render with camera motion. A word cut inside a slow camera move hides best with a picture retime of that move, not a jump cut.
- Still slow after v4 (need a re-render with camera motion to fix): walking man (old ~700-745), sepia platform push (870-972), plank (483-526).
