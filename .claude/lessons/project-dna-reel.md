---
name: project-dna-reel
description: "DNA thread reel (scale-ladder format from the Zack blood-vessel study): VO C LOCKED (N=1129), user delegated all creative choices 2026-12-16; preview v1 reviewed (previews/an_v1/REVIEW_v1.md), all fixes applied, FINAL rendered 2026-12-17 + sound v1 (mix_dna.py) awaiting ear"
metadata:
  type: project
---

Started 2026-12-16 after the study of Zack D. Films c5G_25dhoeU ([[reference-studies]]). The user chose "same format, new topic". Folder `dna\`.

- `SCRIPT.md` v1 (113 words) + `SHOT_TABLE_v1.md` **APPROVED 2026-12-16**; `SHOT_TABLE_v2.md` = re-timed to the locked VO.
- **2026-12-16 the user handed me every creative decision** ("pick the one you like ... create better than Zack"). Still show results (hero frame, playblast) before big renders.
- Core idea: the camera rides the tip of your DNA from a fingertip past Moon, Sun, Jupiter, Saturn, Neptune to Pluto, then the rope reels back into the finger (loop to f1).
- **Fact twist, keep it:** viral "Pluto and back 17x" counts all 37 T cells. ~90 % of cells have no nucleus (red cells + platelets); only ~3 T nucleated cells x 2.1 m = ~6.3 bn km = "out by Pluto". Source Sender et al. 2016. New Horizons line says "launched faster than anything before it" (fastest launch; Parker is the fastest spacecraft overall).
- **VO LOCKED = take C** (`dna\dna_vo_LOCKED.wav`, read-only, 37.63 s, N=1129). Word stamps + beats S01-S12 + cues in `dna\dna_timestamps.json` (wav2vec2 forced alignment, `vo_takes\master_C\`).
- Character: **Renderpeople "Eric"** (Sketchfab a46bc9f67aaa415bb4f3241eef900e7f, CC BY, rigged glTF, face bones). Not HumGen (trial watermark), not the rip-current body.
- Scripts in `dna\scripts\`: `g1_thread.py` (GN helix `DNA_Helix_GN`), `g1b_taper.py` (adds "Taper Start" in place, keeps keyed sockets), `a1_opening.py` (S01-S03 camera/thread/Eric keys, `CAM_RIG_MASTER`), `e1_pose.py` + `poses.json` (armature-space posing), `h1_space.py` (Pluto/probe/sun/stars), `t1_pluto_tex.py` (USGS mosaic -> 8k albedo + bump).
- Space set sits at +3000 m Y; one world `W_DNA` mixes park HDRI / stars through scene prop `space` (0/1). Lawn objects need `hide_render` (not just hide_set) in space shots.
- Hero frame S11: `dna\previews\HERO_S11_v2_0985.png`.
- **Full blocking built 2026-12-16** (`anim.py` build_all = s04, s05, s06_s07, s08, ride, s11, s12, eric_loop, set_visibility). Set layout: lawn at origin; micro cell X=+3000 (`b4_cell.py`, Sketchfab "Eukaryotic Cell Cross Section" dav169 CC BY); vessel X=-3000 (`b6_vessel.py`, RBC_UNIT cut from the RBC model, GN flow `RBC_Flow_GN`); space set moved to Z=+8000 so the ride is one real climb (`r1_ride.py` path fingertip -> above head -> clouds -> planets -> Pluto, L=9.6 km, stored in driver_namespace `dna_ride`). Burst = `b5_burst.py` (GN on BURST reading posed Object_6). Set swaps hidden by camera-parented `FX_CARD` (scene props fx_a/fx_r/g/b). World `W_DNA` mixes park / stars / bright "lab" gradient via scene props `space`, `lab`; DNA colour switch `dna_colour`. Preview runner `previews/run_pv1.sh`.

**Preview v1 review -> v2 fixes (2026-12-16).** The user said "do all fixes and directly start complete quality rendering" (no second preview gate). Fixes: S01 frames the face; S03 a 24 mm low push; skin/red/grey cover flashes cut to 2-3 frames full with a noise-textured card; glowing SPECK lands in the nucleus; S05 orbit closer + Eric reacts (`eric_react`, arm out + lean back 229-236, held to 1040); burst arcs jittered per thread (`b5_burst.patch_jitter`); vessel cell-free lane along the camera path (`b6b_lane.py`); S07 3/4 high view so the donut reads; ride camera offset grows after launch, asymmetric whips (turn in sigma 8, away sigma 4), FILL 1.6, DUST grains (motion blur turns them into speed streaks), sun tinted orange (AgX makes bright emission pastel: tint (1,.42,.07) at 2.6); S10 85 mm aimed between rope end and Pluto; New Horizons keyed in screen space (`at_screen` in `s11`) so it is in frame on its name and stays clear of the rope end; S12 pchip reel-back with a cloud white-out (1058-1067), then a 25 m overhead swoop down to the fingertip (screen-up +Y on both sides of the swap, else a 180 deg roll).
- Final render: `dna\render_full\run_final.sh` (40-frame chunks, fresh `blender -b` per chunk, 4 passes, DONE.txt) + `scripts\render_final.py` (1080x1920 PNG, 64 spp, RT scale 2, motion blur shutter .5 at START, steps 2/4/8/12 from `scripts\plan_blur.py` optical flow of pv1). Measured 5 s/frame on easy lawn frames, 12 s ride, 32 s vessel. `scripts\keep_awake.ps1` holds the PC awake until DONE.txt.
- Final mux: `python scripts\mux_preview.py render_full out.mp4 --final` (captions .72, micro .32, "NO DNA" pop 363-386, "9.5 YEARS" at .18 above the probe). `--nocap` = no word captions, `--audio PATH` = mix instead of the VO.
- **Final render v1 done 2026-12-16 23:32 (3.8 h).** Faults found and fixed: (1) red cell S07 had square holes: `M_HeroCell` BLENDED mis-sorts its own faces once alpha > ~0.7 -> set DITHERED (`b6_vessel.py`), re-rendered 314-492. (2) Glassy, blocky ghost cells in the slow vessel drift (322-372, worst 354/356/358/363/365/370): the RBC flow GN deletes cells (lane / clear radius), so instance order changes and EEVEE motion blur mixes wrong cells. Fix = render those frames with motion blur OFF (`DNA_NOMB=1` env var in `render_final.py`); the fast whip 373-395 is fine with blur. Check any GN-flow section with a sheet of every frame, not only the spike detector.
- **Sound v1 = `dna\audio\mix_dna.py`** (built on ripcurrent `mix_rc.py`) -> `dna\audio\dna_mix_v1.wav` + stems. Music Pixabay 509555 "Discovery" (123 BPM, beat k at 1.04+.48765k s): hard cut at f306 ("Except"), back at f390, build from 480, drop at 542 (launch) to 1031, reversed slice on the reel-back, pre-roll for the loop seam. Beds: park + birds (lawn), underwater/river/room tone (body), skydive wind (sky), lp desert wind (space). Measured -14.6 LUFS, LRA 1.9, TP -2.8. Awaiting the user's ear.

More gotchas (DNA reel):
- `shape_key_add()` on a curve leaves the new key at value 1.0: set every key to 0 after creating.
- A DNA thread trimmed to 0 renders a big white bar (degenerate frame); `g1d_guard.py` outputs nothing below 3 mm.
- A new socket added to a GN group gets value 0 on existing modifiers, not its default: set it explicitly (Taper Start had to be reset to 1.0).
- Sun lights light every set at once: key their energies per set (`set_state`), and give the far sets local area lights.
- Bright backdrops in AgX MHC wash out to grey above strength ~0.5; keep the lab gradient at ~0.42.
- motion_blur_position START: CONSTANT camera jumps at set swaps never smear (the shutter only looks forward half a frame).
- In space the planets must be lit from the camera's side of the climb (sun direction keyed per shot), else every body is a black disc.

Gotchas learned here:
- **NASA New Horizons STLs are a 3D-PRINT LAYOUT, not an assembly**: every part lies on its own print bed at y=0, and `body_l`/`body_r` are just halves of `body`. Assemble: hide body_l/r; antenna rotated 180 deg about X with its y=0 collar on the body's y=0 pedestal; RTG rotated 90 deg about Z with its base on the side stub (x=-2.70, y=1.35, z=1.764 in STL units). Dish opening = assembly local -Y.
- **Renderpeople glTF rig:** bone axes do not follow limbs, `*_end` bones sit at the origin (use parent tail), tail lengths are arbitrary, armature parent scaled 0.0096 -> pose in armature space.
- bmesh spheres/planes need `bm.loops.layers.uv.new()` before `calc_uvs`, or image textures render flat.
- Planet haze shell: Layer Weight Facing -> ColorRamp bump peaking at the planet limb (~0.80 for a 2 % bigger shell), times dot(N, to-sun). Plain Facing^n gives a hard dark ring. Update the to-sun vector whenever the sun moves.
- Metallic gold foil in space reflects black and goes brown; use metallic ~0.45 so the sun lights it.

**How to apply:** read this before continuing the DNA reel; keep the corrected number and the loop.

**v2 pass (2026-12-18, user: "do the same changes" as the Lucas reel).**
- Measured with `reference/lightstats.py`:
  - hook f1–25 and loop f1081–1129: luma 77–86, with the face darker than the frame edges (Eric backlit);
  - f673–800: near-black space (73–94 % crushed pixels), about 4 s with only a thin streak.
- Fixes in `dna.blend`:
  - **`FACE_FILL`**: disk area light parented to `CAM_MAIN`, energy driver `40*(1-space)*(1-lab)`. A simple expression, so it also works in `blender -b`. Lights the face on the lawn and is off in the cell, vessel and space sets.
  - **Milky Way for camera rays only.** The NASA starmap goes through `STAR_GAMMA` .6 → `STAR_HS` 1.4 → `STAR_BC` bright −.024 → `BG_STAR_CAM` strength 3.4, mixed by Light Path *Is Camera Ray* (`STAR_CAMMIX`), map rotation 240°. Lighting still uses the raw map at strength 1, so the planets are lit exactly as before.
  - Shader Bright/Contrast works on linear values: a starmap's median is ~0.0016, so subtract a few hundredths at most, or the sky goes black.
- Captions in the sniper typography via libass: `scripts/captions_dna.py` → `captions/dna_FINAL.ass` / `dna_LABELS.ass`; `mux_preview.py --ass`.
- Re-render only lawn + space (865 frames listed in `render_v2_frames.json`: 1–121, 211–318, 494–1129) with `scripts/run_v2.sh` → `render_v2/`. Unchanged cell and vessel frames are copied from `render_full`. It waits for the Lucas render because there is one GPU.
- `_temp/finish_lucas_dna.sh` then builds `previews/DNA_FINAL_v2_1080x1920.mp4` + `_nocaptions` (sound = `dna_mix_v1.wav`). The old DNA_FINAL files are kept.

**v3 retention pass (2026-12-19, user: "sound design and other components didn't catch me at all").**
- Measured, not guessed. Picture motion per half second (mean abs frame difference at 135×240) showed the dead zones: 0–1 s (3.0), 2.5–3.5 s (0.6–1.2), and **29–34 s New Horizons, ~6 s at 1–6** (the ride is 20+). The audio profile (LUFS, sub/air balance, onset rate) matched sniper, so "doesn't grip" wasn't technical. Music sat 13–17 dB under the VO all the way, and every planet hit was a −18 drum.
- **Edit `scripts/edit_v3.py`:** one cut removes old frames 846–1028 (the New Horizons sentence); "Out by Pluto." runs straight into the whip-back on "And all of it…". 37.6 s → 31.5 s (N=946). The locked VO is cut in the edit, never rewritten. `ass_cut.py` shifts the captions (it drops events the cut leaves under 0.06 s), `mux_v3.py` concatenates frames through KEEP.
- **Sound v2 `audio/mix_dna_v2.py`** (MUSIC=suspense → v2a, darkness → v2b):
  - a leberch pulse (sniper's recipe) full from frame 1, about 9 dB louder than v1; music ducking 3/11 → 2/6 dB;
  - big() hit on frame 1, plus a riser that wraps from the loop end into it;
  - planet pass-bys moved 3–4 frames BEFORE each name (on the name they masked "The Sun" at −1.9 dB);
  - counter ticks at −27 and a lock-in hit at 786; a heartbeat that speeds up under the red cell; a snap on the cut.
  - Result: −14.5 LUFS, TP −2.8, speech margin median 11.7 dB.
- Master `previews/DNA_FINAL_v3_1080x1920.mp4` (sound A) + `_soundB`.
- Hook: the thread was hidden until f11. `scripts/o1_hookv3.py` puts a glowing stub on f1, starts the whip on f2 and moves Eric's twist f11→f3, so only frames 1–38 change (`render_v3_frames.json`; `render_v2.py` now takes DNA_OUT/DNA_ONLY). Saving dna.blend failed with "Error: No error" because **drive D: was full**.
- **v4 (2026-12-19, user: "first 18 s not hooking").** `edit_v4.py` trims 7 VO pauses at shot changes (47 frames) on top of the New Horizons cut: N=899, 29.97 s, launch at 16.5 s instead of 18.1 s. `mix_dna_v3.py` (v3a/v3b) runs on edit_v4, with landmarks given as old frames mapped by `ED.new` and a swish on each join. `o2_camv4.py` adds camera energy: S01 push 0.30 → 0.45 m (loop creep f1105 re-keyed), S03 big low expo arc landing at f91 on the old f103 framing, S04 a real push into the nucleus. Its aim math is checked against stored keys first. Re-render 218 frames → `render_v4` (`_temp/dna_v4.sh`, after sky). The vessel (S06/S07) was left alone: expensive and prone to GN ghosting.

**v5 camera (2026-12-19, user said yes):** the v4 "taller than you" move looked still because it was keyed EXPO ease-out: ~90 % of the motion lands in the first 6 frames. `scripts/o3_arc.py` = a real 50° orbit around Eric (3.3 → 2.1 m, LINEAR out of f64, BEZIER into the unchanged f91 key), blur steps 64–80 raised to 8 in `render_full/blur_plan.json` (that file is needed by render_v2.py; rebuilt by `scripts/plan_blur.py` from previews/pv1). Frames 64–90 in `render_v5` (rest hard-linked from render_v4) → `previews/DNA_FINAL_v5_1080x1920.mp4` (music A) + `_soundB`. **Rule: never use EXPO ease-out on a move that must read for its whole length; check mid-move frames, not just the end keys.**

**Final polish (2026-12-19, user: "pick the one ... remove boring part ... final polish video", output names DNA_FINAL_v4 + _soundB).** Base = v5 picture (`render_v5`, orbit camera). The earlier v4 masters were moved to `previews/_old_v4/`; the new masters reuse the v4 names the user asked for.
- Measured on v5: VO silence was already 3.2 s in 30 s (every pause ≤ 0.37 s, on shot changes), so the slow part was the picture. **S07 "Red blood cells throw theirs out to make room for oxygen."** = 2.8 s of slow drift past big pale cells (motion 4.4–5 per half second vs 20+ in the ride), and it is a side note. Cut.
- `scripts/edit_v6.py`: audio cut old 384–478 (replaces the v4 trims 382–388 and 471–478); the other cuts stay. **Join trick:** audio 383 → 479 would land the S06 whip on a still close-up, so `frames()` (via the PIC map) keeps the whip running for 5 picture frames (384–388, ends on a near-empty blue frame) and then joins S08 at 484. `mux_v3.py` now uses `frames()` when the edit module has it.
- `audio/mix_dna_v4.py` (copy of v3; MUSIC=suspense → v4a, darkness → v4b): music back in on the new join (RED = new(479), not the deleted 390). Landmarks inside the cut (390/411/470) are filtered out, otherwise ED.new() returns None and the mixer crashes. The join swish moved 478 → 484 (the picture cut). −14.5 / −14.4 LUFS, TP −2.8. The speech-margin median fell 11.6 → 10.5 dB only because the quiet red-cell stretch is gone; every remaining word has the same margin as in v3.
- Masters: `previews/DNA_FINAL_v4_1080x1920.mp4` (music A) + `DNA_FINAL_v4_soundB_1080x1920.mp4`: 27.2 s, N=817, captions `captions/dna_v6.ass`. Whisper (stt_venv, small.en, phone band) gets every word right on both.
- **Rule:** when cutting a whole sentence, look at the frames on both sides of the join. If a fast move lands on a still frame, let the picture run on a few frames past the audio cut (a PIC map) and join where the next shot is moving.
