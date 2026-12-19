---
name: project-vest-reel
description: "Bulletproof-vest reel (plan slot Sat 12-19, bullet kit, this PC): VO LOCKED (N=1066, 35.5 s); v2 hook pass 2026-12-18 (first 5 s rebuilt for stayed %), sound v2, FULL-RES render restarted (scripts/run_full.sh -> render_full/)"
metadata:
  type: project
---

Folder `vest\`. Reel 2 of the 7-day plan (`reference\channel_analytics\CONTENT_PLAN_2026-12-18.md`), built on the bullet + sky PC. The other PC builds the blister reel for the same day.

- Script `SCRIPT.md` (about 100 words, fact table): hook "This vest just stopped a bullet. And it can still punch four centimetres into your chest."; reveal: Richard Davis shot himself in his own vest 192 times. 44 mm = NIJ 0101.06 clay backface limit; 1,400 km/h = NIJ level II 9 mm test round.
- VO LOCKED 2026-12-17: `vest_vo_LOCKED.wav` (read-only) = hook seed 23 (stability 0.5) + body seed 37 (0.75), N=1066, 35.53 s, -15.5 LUFS, TP -1.5. Picked by pitch (hook ~+4 st over calm, widest range) and the longest pause before "and shot himself". All 9 splices passed Whisper with zero word diffs. A/B/C in `VO_LISTEN\`. The pipeline is copied from sky-bullet into `vo_takes\` (splice point "into your chest.").
- Word frames `vest_timestamps.json` (Whisper medium fast pass; refine with the wav2vec2 `fa.py` before the final sync).
- `SHOT_TABLE_v1.md`: 14 shots, self-approved under [[feedback-user-delegates]]. Show the Davis beat as a vest test, never as self-harm; no blood.
- Tooling lesson: the faster-whisper medium cache in `_temp\whisper_models` is incomplete (model.bin missing) and hangs offline. Use openai-whisper with `download_root=_temp/whisper_models` (medium.pt, small.pt cached) instead.

## Build (2026-12-17)
- Word frames now come from wav2vec2 forced alignment (`vo_takes\master\fa.py`, `refine.py`, `stamps.py`); the Whisper pass is kept as `vest_timestamps_whisper_fastpass.json`.
- Scene = `vest.blend`, built by `scripts\b0_base.py` .. `b9_light.py` (b0 runs with `blender -b --factory-startup`); everything per frame comes from `scripts\s_shots.py` (`go(f)` frame handler, loaded by `s_load.py`), the skybullet pattern. Preview: `scripts\run_pv1.sh` (half res, 100-frame chunks) -> `scripts\mux_vest.py` (stat pops, Davis label, 1->192 tally, 1970s grade f799-1045, captions).
- Assets: Sketchfab API gave 504 all session, so the officer (rigify "Police officer character rigged"), skeleton (rib cage islands), revolvers came from BlenderKit (royalty free); the branded Domino's pizza box was rejected, the box is procedural. Davis = Renderpeople Eric appended from skybullet.blend.
- Move a rigify character by its parent EMPTY, never the armature object: moving the rig left partly-weighted sleeve verts behind (stretched arms during the walk).
- Blender 5.2: set a GN modifier input with `getattr(md.properties.inputs, identifier).value` (`md[identifier] = ` raises TypeError).
- Frame-handler rule: `set_sets()` resets EVERY per-shot property (xray, glow, cut_x, a_* alphas) before the shot sets its own. A leftover `xray = 1` from S11 made the weave vanish in S05 when frames were rendered out of order (bg chunks and `look` strips do that).
- Shader cutaway: one `NG_CUT` group in every officer material (cut_x/cut_z planes, object "fade", X-ray window around `XR_CENTER`), view-layer attributes drive it. A painted section cap (numpy distance field to the shirt slice) beats boolean cuts on a skinned mesh.
- Readability fixes found on frame strips: a front camera hid Davis's backwards gun grip (profile from his gun side reads at once); a Mach cone wedge read as grey noise (dropped); a frozen foreground bullet in the weave dolly read as a blurry blob (hidden).

- pose_lib `rest()` must reset rotation (all modes), location AND scale: `_rotate_pb` writes pb.matrix, small scale drift piled up over hundreds of re-poses and stretched Davis's fingers into 40 cm rods in the bg render (the GUI, posed fewer times, looked fine).
- Bg preview chunks can die on Windows "Permission denied" when saving a jpg (file lock); `scripts/run_pv_gaps.sh A-B ...` re-renders only missing ranges with retries.
- The officer-vest normal + AO maps carry embossed POLICE lettering: Davis's khaki copy needs normal strength .25 and AO mix .2.
- Gates 2026-12-18: luma mean 52 %, crushed 0.56 % mean; Whisper small on the final mix = all 101 words (only numeral/spelling diffs); speech margin median 15 dB.
- Sound v1 `audio/mix_vest.py` (from mix_sky.py): music The Mountain "Discovery World" 158068 (Pixabay, first use), drops before the f35 hit, cut before "But" f531-549, darker bed to f750, lift on "but they walk away", silence for the first shot f969, montage f996-1045, loop pre-roll. New CC0 kit `assets/vest/sfx/` (sources.json): .357 revolver, body hits, damp fabric, celery/bone crack, velcro, boots, revolver cock, town + back-yard ambience. -14.6 LUFS / -2.9 dBTP / LRA 1.9.

## v2 hook pass (2026-12-18, user: "work on the first 5 seconds the most", recent reels < 70 % stayed)
The first full render was stopped at f41, and its frames were deleted. The fixes:
- S01: a side-on low camera (`OFF01`) shows the bullet in profile, nose at the POLICE chest, the face above. It tracks to t18, then a velocity-continuous brake lets the bullet pull away into the vest, and the hit lands centre frame. The officer's jolt ramps over 3 f (it used to snap 3.5 deg in one frame).
- `scripts/b10_hookfix.py` (static, saved into vest.blend; backup `_temp/vest_fix/vest_v1_backup.blend`): pouch `zip_bag_small013` slid +5 cm in X (it hid the hit); bullet base metallic/specular .12 (it read as a white pill); officer `Glasses` material Normal link removed (the roughness jpg was wired as a normal map, which gave white sparkle "eyes" in S11).
- S02 macro dropped. The new cam `P13` (f42-74) pulls straight back, then orbits to the S03 side view. The section opens f62-80, the vest PUNCHES 0.6 -> 4 cm on "punch" (f95-101, back-out overshoot + shake), and the push-in runs f84-150. The "4 cm" pop is at f99.
- S04: side-on (the base used to show).
- Sound `audio/vest_mix_v2.wav` (run with `VER=v2`, because the script's default VER is v1): pull-back whoosh f54, slice whoosh f70, pop f99; -14.5 LUFS / -2.9 dBTP / LRA 1.9. v1 was regenerated unchanged.
- Hook preview: `previews/VEST_hook_v2.mp4` (f1-260, half res). Full render restarted 2026-12-18 ~01:00.

FINAL masters rendered 2026-12-18 05:00: `vest/VEST_FINAL_1080x1920.mp4` + `_nocaptions.mp4` (1066 f, 35.5 s, sound v2, -14.6 LUFS, TP -2.9). Render gotcha: random EXCEPTION_ACCESS_VIOLATION crashes; chunk 571-600 used up its 3 tries and left f589-600 missing while run_full.sh still wrote DONE.txt. Always count frames after DONE (or loop retries until a chunk is complete); re-rendering the gap took 1 try. Sound v3 2026-12-18 (user: "add a sfx on camera moments and shifts"): 20 measured camera moves each get a whoosh on their own bus (see [[project-gate7-audio-captions]]); old wh-bus camera whooshes removed. `VER=v3 python audio/mix_vest.py` -> I -14.6, LRA 2.1, TP -2.9; phone Whisper transcript identical to v2. Finals remuxed with v3 (video stream copied); v2-sound finals kept as `*_soundv2.mp4`. Next: user's ear on v3, then upload. Related: [[reference-channel-analytics]], [[feedback-hook-needs-action]], [[project-skybullet-reel]].

**Typography redo (2026-12-18, user: "captions and typography like sniper"):** same conversion as sky-bullet ([[project-skybullet-reel]]). `scripts/overlay_vest.py` -> `captions/vest_FINAL.ass` (+ `_nocap`): Montserrat ExtraBold libass, one-word captions FIXED at y=1330 (104 px, key words 116 px yellow/coral), ONE top stat slot (150 px at y=300, 46 px label at y=398). Stat beats keep the old PIL frames (4 cm slam f99 on the punch, 1,400 km/h, 5x, 44 mm, RICHARD DAVIS, VEST TEST), and the 1 -> 192 tally now lands on "two" (f1036) with a yellow slam. `mux_vest.py --ass <abs path>` skips the PIL text, keeps the 1970s grade, and burns the ASS. Old master kept as `VEST_FINAL_1080x1920_oldtype.mp4`. Quick placement check without a full mux: ffmpeg `ass=...,select=...,tile` over render_full PNGs.

**Upload review 2026-12-18 23:30** (user asked "studio grade / ready / 20 M?"). Verdict: ready to upload, good indie, not studio grade. Light OK (mean 129, sniper 124), sound -14.6 LUFS / -2.8 dBTP / LRA 2.1. Weak spots for a future v2:
- Hook frames are grey (saturation 24 vs sniper 35).
- The body cutaway is a flat pastel 2D diagram, which doesn't match the photoreal vest.
- "1,400 km/h" is 2.5 s of a bullet on an empty grey blur.
- The Kevlar "5x" shot is a flat yellow weave with no context.
- The WEAVE square shows as a sticker-like card with a pouch poking through (f486–516).
- The X-ray ribs are half a cage of white sticks, and the rib crack is too small to see.
- The 44 mm clay shot is dull grey.
- Davis wears a bulky over-shirt carrier; the real 1970s vest was thin and worn under the shirt.
Not fixed: the GPU queue (Lucas/DNA/sky-bullet) has the card until about 15:00 on 12-19.
