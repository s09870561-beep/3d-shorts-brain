---
name: project-lucas-reel
description: "Jack Lucas reel (war true-story lane, first 5 M attempt after the 2026-12-18 outlier scan): VO LOCKED N=1062; all 12 shots built in lucas.blend; continuity pass + fixes 2026-12-18; sound mix_lucas.py; preview pv1"
metadata:
  type: project
---

Folder `lucas\`. Picked by me on 2026-12-18. The user delegated the choice: "build anyone you like". It is the first reel in the war/military true-story lane from `reference\channel_analytics\OUTLIER_SCAN_2026-12-18.md`. **Not pushed to git** (reel folders stay local until the user says so).

## Story

- Hook: "Two grenades just landed at your feet. And this seventeen-year-old dives on both."
- Arc: Iwo Jima → 200 pieces of metal → 1961 parachute jump where both chutes fail → Truman.
- Reveal / end line: "Sir, I'll swap you."
- Fact table in `SCRIPT.md`.

## Files

- VO `lucas_vo_LOCKED.wav` (read-only): N=1062, 35.4 s, −15.5 LUFS.
- Word frames: `lucas_timestamps.json`, from vo_takes `V_refined.json` (starts) and `V_fa.json` (ends).
- Scenes are driven by code:
  - `scripts/s_load.py` loads `char_lib.py` ("lc") and `s_shots.py` ("sh") into `bpy.app.driver_namespace`.
  - `h_handler.py` adds the `lucas_go` frame handler.
  - Inside MCP, get modules from the driver namespace, not from `sys.modules`.
- Sets, swapped behind the camera-parented `CLOUD_CARD` white-out:
  - Iwo trench at the origin.
  - Drop zone at X=+30000: C-130 (Sketchfab, CC BY), procedural farmland shader, grass disc.
  - South Lawn at X=−30000.
- **Not in any script:** the material tweaks and the TRUMAN mesh reshape below live only in `lucas.blend`. Re-importing would lose them.

## Lessons from this build

- **Check the measured camera path for hidden cuts before rendering.**
  - Run `campath.py` (go(f) every 1/4 frame), then list per-step jumps in position, view angle and up vector.
  - It found three problems the shot-by-shot looks missed:
    - Shot boundaries that started from new poses. Fixed by making each shot start from the previous shot's last camera function, e.g. `s02_cam(109)`.
    - A 33 m / 93° hard cut from the fall to the ground camera.
    - A one-frame 180° roll flip at f367.
  - Set swaps behind the cloud card are the only allowed jumps.
- **Up-vector blends:** never lerp between two up vectors whose projections are opposite across the view axis; the roll flips in one frame. Turn the heading through a third direction instead (yaw the horizontal part through +Y).
- **Falling-subject continuity:** let the camera fall with the subject, then brake it exponentially (τ ≈ 12 frames) about 10 m up, so he drops away into the impact. Then crane down.
  - Orbit the braking camera to the side away from the streamer, or the canopy wipes across the lens.
- **Narrow trench:** for a hand-on-the-ground beat, go straight overhead. A side or oblique camera ends up inside the wall or behind a shoulder.
- **Imported "businessman" models can read as women from behind** (tiny waist, wide hips). Reshape the rest mesh by height band:
  - Scale torso x toward a straight male profile and flatten the +y butt.
  - Do the clothing mesh about +1 cm wider than the body mesh, or skin pokes through.
  - Keep `<name>_orig` mesh copies with a fake user.
- **Unrigged imports:** bone heat fails. Copy weights from a rigged donor with an applied DATA_TRANSFER (POLYINTERP_NEAREST, groups by name), with the donor moved to the same spot.
- **Blender 5.2:**
  - Random Value node sockets are rebuilt per data_type, so address them by name ("Max") and use outputs[0].
  - Use Vector Math WRAP, not MODULO, for tiling procedural plots (MODULO goes negative for negative coordinates).
  - Boolean cutters must be parented to the moving object.
  - The `look` tool re-runs the frame handler at the current frame.
- **Sub-frame evaluation:** fractional ages can go past `life`, and `x ** 0.5` of a negative gives a complex number. Clamp or skip `age > life` in particle helpers.
- **Motion blur with per-frame FX buffers (GN point instancers):** EEVEE ghosts when the instance count or order changes between blur sub-steps. Make every emitter count-stable inside [F, F+0.5]:
  - emit zero-size points instead of `continue`/`if` skips;
  - use half-open integer bounds (`0 <= t < 8`, not `<= 7`) and `math.floor` (never `int()`, which rounds negatives up);
  - draw rng values before any condition;
  - counters by `floor(f)`.
  - Audit: go(F + s) for s in 0/.25/.5 over every frame and compare instance counts. Lucas passed with 0 mismatches, so blur stays on everywhere (no NOMB list).
- **Never read `matrix_world` for cached rig offsets.** In `blender -b` it can still be identity at load, even after `view_layer.update()`.
  - This put Truman's head 130 m up, and the background preview aimed at empty sky for f900–1030, while the GUI looked fine.
  - `char_lib.world_of()` now builds the matrix from parent chain × `matrix_parent_inverse` × `matrix_basis`.
  - Always check a background-rendered contact sheet, not only GUI looks.
- **A long ribbon stretched from hand to throat reads as a white blade.** When a character offers a medal, hang it short from the fingers.
- **Background renders exec the scripts once at start.** Restart the render after any `s_shots.py` change; don't keep a half-stale preview.
- **Keep sets within a few km of the origin.** Sets at ±30 km gave blotchy brown speckle on skin and cloth in close-ups (float32 precision ≈ 2 mm there).
  - Moved to lawn X = −1500 and drop zone X = +6000.
  - Shader nodes that hold world positions (the LZ distance vector) must move with the set.
- **The Blender Python in the GUI has no scipy.** Use numpy only in MCP code.

- **Hook for a <70 % stayed-to-watch rate: both threats on screen at frame 1.** Grenade B used to appear only at f30. Now both grenades tumble in the sky from f1, with a wide 24 mm lens that pushes to 46 mm on the feet. Jack makes eye contact with the camera on "seventeen" (f70–106).
- **Library landmark beats a hand-built one.** The Sketchfab White House (Void.com, CC BY) reads at a glance where the procedural portico read as "a building". Clean it like any import: roughness Map Range .55–.92, emission 0. Hide the old set in its own hidden collection, because `sets()` re-shows every object in a set collection.
- **A ground that looks like a game map from the air:**
  - pull the plot palette 35 % toward grey;
  - multiply in a large noise (0.78–1.12) inside each plot;
  - make the track lines thinner and closer to the soil colour;
  - soften the grass disc edge (4–45 m).
- **One tiling rock texture on a trench:** blend a second sample of the same image (×0.43 scale, rotated) by a large noise, plus a slight warm/cool tint noise. This breaks up the repeat with no new download.
- **A camera-parented fill light (disk, 5 W, warm)** lifts faces in narrow trenches. At 45 W it washed everything out.

- **A procedural gradient-plus-noise sky is the weakest thing in any sky shot.** Swap in a real Poly Haven pure-sky photo for camera rays only (Light Path *Is Camera Ray* → Mix), so the lighting stays exactly as it was.
  - Lucas: `sunflowers_puresky` tonemapped JPG (8192 × 4096, 8-bit, light on a 4 GB GPU).
  - Pick the rotation by rendering frame 1 at a few angles (25° won: deep blue and crisp cumulus behind the grenades). Matching the sun position mattered less than the hook framing.

- **Measure the light against our best reels before the final render.** Use `reference/lightstats.py` (mean luma, saturation, centre-vs-edge on sampled frames). The user's "low light" gut feeling was right:

  | | Luma (0–255) | Saturation | Centre − edge |
  |---|---|---|---|
  | Lucas before | 92–109 | 15–28 % | −20 to −28 |
  | Sniper | 124 | 35 % | — |
  | Vest | 126 | 33 % | — |

  - The cause was a sun almost behind the camera (flat front light, no shadow side) plus a weak rim and a grey grade.
  - The fix (luma about 120–147, faces modelled):
    - three-quarter key `KEY_SUN` rot (30, 0, −58), energy ×1.25 (`KEY_E` in `s_shots.py`);
    - rim ×2.6 (`RIM_E`);
    - exposure +0.45;
    - `GRADE_HS` saturation 1.28;
    - darker volcanic ground (HSV sat .42, val .45).
- **Captions in the sniper typography come from libass, not PIL.**
  - `scripts/captions_lucas.py` writes `captions/lucas_FINAL.ass` (captions + labels) and `lucas_LABELS.ass` (labels only, for the no-captions master).
  - `mux_lucas.py --ass captions/lucas_FINAL.ass` burns it in after the 1945 grade.
  - Style: Montserrat ExtraBold fs104 at (540, 1330), #141414 5 px outline + blurred offset shadow layer; key words fs116 in yellow FFC92E / coral FF7468; numbers slam in at y = 300 with a fs46 label at y = 398.
  - Cap a counter's last step before the slam frame, or the two overlap.
- **A preview mp4 can be older than its frames.** `LUCAS_preview_v1.mp4` was muxed 2 minutes before the lawn re-render, so 29–34 s showed only sky. Re-mux after any frame patch, and check the mp4's time stamp against the frames.

## Status (2026-12-18, fix pass)

- Fix pass done: hook v2, White House, faceted gold medal, DZ ground, trench rock, fill light. `lucas.blend` saved.
- Sound v2: `audio/lucas_mix_v2.wav` (−14.5 LUFS). Adds an air whoosh for grenade B. The camera path was re-measured; the hook peaks are still f18/51/114.
- Full-res render restarted from f1: `scripts/run_full.sh` → `render_full/`. The old-state frames were moved to `_temp/lucas_render_old/`.
- Then: count frames, run `python scripts/mux_lucas.py render_full LUCAS_FINAL_1080x1920.mp4 --pat f{:04d}.png --audio audio/lucas_mix_v2.wav --ass captions/lucas_FINAL.ass`, plus the no-captions master with `--ass captions/lucas_LABELS.ass`. Full render restarted at about 15:10 with the new lighting (third restart).

**Pro pass 2026-12-18 evening.**
- **"Barcode" eyes on close-ups (f140–200)** came from the camera shake, not from the eyes or the motion-blur steps. The handheld shake ran at 9–20 Hz (sin(f*2…4)), so the camera moved several times inside the half-frame shutter and every high-contrast detail (eyes, teeth, buckles) printed 2–3 times. More blur steps (8, 16) and a rigid bone-parented eye did not help. **Rule: keep handheld shake below ~1.2 rad/frame (2–5 Hz at 30 fps).** The fix is in `cam()` in `s_shots.py`; the loop still matches (f1 = f1062). Frames 1–300 rendered with the old shake were moved to `_temp/lucas_oldshake` and re-rendered by `_temp/queue_all.sh`.
- **Flat white-out.** The camera cloud card (1945→1961 time jump at f576–592, again at f815–831 and the loop) was one flat white emission: 0.3 s of a featureless frame. `scripts/b7b_cloudtex.py` adds 4D noise billows (W follows the card's `fade`) through a blue-grey→white ramp. Noise scale must suit the ~0.4 × 0.7-unit window the card shows on screen (scale 11/3.2; 2.4 was invisible). Test a material in an empty factory-startup scene, not the reel, while a final render is running.
- The C-130's Australian tail markings never appear in shot, so no fix was needed.

**Sound v3, a whoosh on every camera move (2026-12-19).** The user asked for "a whoosh at every camera moment".
- Re-measure the camera path after ANY camera change (the shake fix moved peaks by 12–18 frames: 833→845, 888→904, 1032→1014).
- The camera-path speed saturates on sky/plane shots (no near geometry); there, time the moves from optical flow of the rendered final (OpenCV Farneback, caption bands masked: pan = mean vx, zoom = divergence).
- 28 moves + 2 plain cuts covered (v2 had 19). Drift direction follows the picture's pan sign; sub layer only on whips/dives; plain cuts get a reversed swish sucking into the cut plus a low drum.
- Slow pushes stay soft (whoosh about 9 dB under the mix), fast whips about 1–3 dB under; voice-band carve keeps median speech margin ≈ 11 dB. Master −14.6 LUFS, TP −2.6.

**Pause trim (2026-12-19, user said yes).** `scripts/edit_lucas.py` removes 9 silent pause tails (55 frames, 1.83 s; N 1062 → 1007, 33.6 s) in the first 19 s: 9 pauses > 0.3 s → 1.
- Joins checked by ratio (frame jump / normal step ≤ 2.4) AND by eye: a pull-back join at 266→276 looked like a jump cut and was shortened to 268→275; the cut after "later," (ratio 5.7) was skipped; the cut before "with 200 pieces" was skipped because the 0→200 tally overlay starts there.
- Pipeline: `ass_cut.py` (EDIT=edit_lucas) → `captions/lucas_FINAL_cut.ass`; `EDIT=edit_lucas VER=v4 python audio/mix_lucas.py` (every bus cut with 12 ms crossfades before the music, music/gains/carves/voice placed on the new timeline, so the music never skips); `mux_lucas.py ... --edit edit_lucas` (old frame numbers, so the per-shot grade stays right). No re-render.
- **Sound v5 (2026-12-19, user said yes):** music swapped to the sniper pulse (leberch "Suspense Mystery" 375354), beat-tracked (beats on the grenades landing, the 200 tally, the jump, JACK LUCAS) at −18 dB from frame 1; story drops kept (blast, fall impact, comic beat before "Sir,"). Music median −29.1 → −22.2 dB, speech margin median 13.3 dB. **Trap:** that track is only 106 s; a section offset past ~100 s plays silence. Keep every `mseg` start + length inside the track. v4 mixer kept as `audio/mix_lucas_v4_backup.py`.
