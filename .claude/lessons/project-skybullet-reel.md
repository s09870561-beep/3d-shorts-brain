---
name: project-skybullet-reel
description: "Sky-bullet reel (Sniper follow-up, from the 2026-12-17 channel analysis): SCRIPT.md APPROVED 2026-12-17; VO A LOCKED 2026-12-17 (N=1201, 40.03 s); SHOT_TABLE_v1 APPROVED 2026-12-17; all 14 shots blocked + half-res preview, overlays (mux_sky.py) and sound v1 (mix_sky.py) 2026-12-17; user delegated every gate"
metadata:
  type: project
---

Topic chosen by the user on 2026-12-17 from `reference/channel_analytics/NEXT_IDEAS_2026-12-17.md`. Topic: a bullet fired straight up returns in 49 s, base first, at about 330 km/h; a tilted shot stays point first and kills; the 1919 US Army Miami tests (500+ shots, 2 landed in a bucket, men under an armour-plate roof).

- `skybullet/SCRIPT.md` (112 words) **APPROVED 2026-12-17**. Facts come from Hatcher's Notebook ch. "Bullets From the Sky" (pp. 512-518). Full text is in `_temp/hatcher_dl/hatcher.txt` lines 34080-34480 (local only; the archive.org fetch tool truncates it, so download it with curl). The OCR "40.2 s" is really 49.2 s.
- VO (2026-12-17): DNA pipeline copied into `skybullet/vo_takes` (splice at "comes back for you.", new pause table, new wcheck numbers). 3 hook seeds (stab 0.5) × 3 body seeds (0.75), all 9 spliced and finished in `vo_takes/fin/`. Listening versions: A = h23+b23 (40.03 s), B = h37+b37 (39.97 s), C = h11+b11 (40.50 s). All pass Whisper ("brakes" heard as "breaks" = homophone). **LOCKED = take A** (`skybullet/skybullet_vo_LOCKED.wav`, read-only, N=1201). The user delegated the pick; I chose A for its hook energy. Word stamps, beats S01-S12 and cues are in `skybullet/skybullet_timestamps.json` (`vo_takes/master_A/` fa/refine/stamps). `SHOT_TABLE_v1.md` **APPROVED 2026-12-17**.
- The user asked NOT to push this reel to git yet (2026-12-17).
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
