---
name: project-stitches-reel
description: "Stitches reel (vs Zack D. Films ttuKeS5k4Uo): SCRIPT v3 final, VO LOCKED 2026-12-11 (26.0 s, N=780); shot table v1 APPROVED 2026-12-11; build started"
metadata:
  node_type: memory
  type: project
  originSessionId: 4f6629c2-b61c-4d54-9b1f-1e6d2b297de5
  modified: 2026-12-13T06:16:54.356Z
---

The user wants to beat Zack's "How Stitches Work" (256 M views) on animation, VO, sound design and script. On 2026-12-11 they handed me the script decision (target at least 20 M views) and then the choice of voice take.

State: `stitches/SCRIPT.md` = v3, 83 words. VO locked as `stitches/stitches_vo_LOCKED.wav` (780 frames, -15.5 LUFS, -1.5 dBTP, read-only); words, 9 beats and 29 cues in `stitches/stitches_timestamps.json`. The user has not yet listened to the locked file. Build file: `stitches/stitches.blend` (copied from veins_world.blend), scripts in `stitches/scripts/`.

Angle: the wound rips open after the stitches come out; one object (the collagen rope); an orange in the hand from frame 1, explained by the last line. The HMS Centurion story goes in the pinned comment.

**Why:** v1 and v2 (102-103 words) leaned on scar and sailor topics, which do worse in the channel sample ([[reference-zack-channel-sample]]). The VO is take `is_s23`: "The fix? An orange." jumped to about 280 Hz in every seed, so I changed the line to "The fix is an orange.", which falls calmly to about 105 Hz. Wording changed the read; seeds did not.

Shot table: `stitches/SHOT_TABLE_v1.md` written 2026-12-11 (10 shots, cue frames checked against the JSON), APPROVED by the user 2026-12-11 (including these choices): wound on the OUTER forearm (inner arm or wrist can read as self-harm), strength shown as a rope of 10 strands (1 real + 9 ghosts), stitches seen leaving from inside, orange toss in S03, orange falling past the lens as the loop wipe, Khronos PBR Neutral instead of AgX.

**How to apply:** hero frames first: S02 f90 and S06 f445. Reuse the arm/sky/window rig from [[project-veins-reel]]; keep [[feedback-readable-bright-world]]. Reusable VO finisher: `stitches/vo_takes/finish.py` (pause targets by sentence). Never say scars are repaired "forever" or that an orange heals normal wounds.

**Hero 1, S02 f90 (2026-12-11):** `stitches/stills/hero_S02_f090_v3.png`, shown at the Hero Frame Gate, awaiting the user's lock. Next: hero 2 (S06 f445 section), then the half-size preview.
- Scripts in `stitches/scripts/`: `common_s`, `tools`, `rig_s` (one arm+hand rig, 5 fingers x3 bones), `grip` (contact solver `arm_setup`, `solve_grip` with squeeze, `orange_dent`), `wound` (`wound_build`, `wound_set(w, dict(front, amp, rag, ridge))`), `look_s`, `hair_s`. Exec order after Blender starts: rig_s must NOT be rerun; exec common_s, rig_s with `__name__="lib"`, grip, wound, look_s, hair_s into one dict, stored as `driver_namespace["st_ns"]`.
- Tear is parametric: `front` runs -HL to HL down the arm. Scene props: w_open, w_white, w_red, w_holes, age.
- Hero camera: `camp(-50, 0, .445, (-.062,-.02,-.040), 60 mm, foc .484, f/14)`.
- Lessons: the veins camera carried shift_y .10 (zero it); hair `visible_shadow` must be off (shadow blobs read as moles); soft area lights make skin doll-like, a hard SUN about 30 deg off the camera axis fixed it; vertex group names live on the mesh, so re-add them after swapping mesh data. The full frame takes about 108 s at 48 spp in the GUI: benchmark and optimise before the full render.

**Leg set (2026-12-11):** the user looked at `compare_S02_v3.png` (Zack's calf next to our arm) and asked for a leg "with the same framing, background and skin colour, like Zack or better". Built as a separate file, `stitches/leg.blend`; the arm scene `stitches.blend` is untouched. I first chose the arm; **the user overruled that on 2026-12-11: "use a foot like zack use not arm", plus a complete half-resolution preview. The LEG is the reel; the arm scene is only a prop library.**
- Rebuild: `stitches/scripts/leg/all.sh` (s1_legs, s2_cloth about 3 min cloth sim, s3_dress, t_final). `shots.py` has `shot("med"|"close"|"wide")` = Zack's frames 21, 131, 901. Look-only test: `LOOK=1 SHOTS=med PCT=50 SPP=24 ./run.sh t_shots.py <blend>`.
- Method worth reusing: solve the camera with Nelder-Mead against the reference silhouette (`_temp/leg/fit.py`, 5-8 px rms), compare point colours with `_temp/leg/meas.py`, and use `inv_khronos()` in `look_l.py` to hit exact sky colours through the Khronos view transform.
- Lessons: focus on the real skin point, not an estimate (soft skin looked like felt); give objects without wound attributes wu/wv = 999/99 or they turn red; put the garment's angle wrap on the side the camera cannot see.

**Hero 1 v4 (2026-12-11):** `stitches/stills/hero_S02_f090_v4.png` (compare_S02_v4.png), saved in `stitches.blend`; backup `stitches_pre_v4.blend`. Not yet seen/locked by the user. Look = `scripts/look_v4.py` (patches look_s.py: leg-calibrated tan skin, Zack-matched sky from leg/look_l.py, softer rim, red tissue instead of yellow-orange fat so orange belongs only to the fruit). Use look_v4, not look_s `look_all`, from here on. Next: hero 2 (S06 f445).

**Leg animation (2026-12-11):** `stitches/SHOT_TABLE_v2_leg.md`; scripts in `stitches/scripts/leg/` (`a_setup`, `a_base`, `a_ext` for leg shots, `a_sec` for the section set, `render_anim` + `render_all.sh`), file `leg_anim.blend`, frames in `_temp/leg_anim/half/`.
- Idea: the man balances the orange on his raised foot; flexing rips the cut; flick and catch on "healed"; the orange falling past the lens wipes old leg to young leg and lands on the foot for the loop.
- `apply(f)` is a pure function of the frame (no keyframes), so any single frame can be re-rendered.
- Speed: the procedural skin cost 9 of 10.5 s per half-res frame. `bake_skin.py` bakes it to 4K EXR maps in `stitches/tex/`, and `skin_b.py` keeps wound/age/scar terms live: 3.1 s per frame at 12 spp, same look.
- The wound frame is ray-cast in the ORIGINAL walking pose: call `load_w()` before `hpose()`.
- `run.sh` uses the variable B; never pass env names A/B to scripts run through it.

**Half-res preview delivered 2026-12-11:** `stitches/previews/leg_preview_half_v1.mp4` (540x960, 780 frames, 12 spp, no motion blur) and `_no_captions`. Awaiting the user's notes.
- Sound: `stitches/audio/mix_st.py` (reuses the cactus v6 tools by exec), `stitches_mix_v1.wav`, -14.4 LUFS. Captions: `scripts/leg/post_leg.py` (FY() = manual heights). Assembly: `_temp/leg_anim/finish.sh`, `blend.py` (dissolves at 257-258 and 652-655).
- The fibroblast model is CC-BY (fionanimations): credit in the description.
- For the full render: add sub-frame blur; the section's aged skin is paler than the leg's (hidden by the dissolve).

**My critique of half v1 (2026-12-11, user asked what looks amateur; fixes not yet approved):** grey triangles in the section f265-400 (thread undersides); cell hides the rope repair f566-623; picture static f421-480; month-3 gap stays hollow so "strong" looks unhealed; half the reel has no leg in frame; wound ends blunt and the old wound is the same shape as the young one; orange dented and creased; glove does not pinch the thread; open/closed flips five times in 8 s; captions jump heights. Script gap: "scurvy" is never said (would need a re-voice, user's decision).

**Preview v2 (user said yes on 2026-12-11 to all fixes and to the re-voiced ending "...can open again. That's scurvy. The fix is an orange."):** `SHOT_TABLE_v3_leg.md`, file `leg_anim_v2.blend`, N=816, voice `stitches_vo_v2_LOCKED.wav` + `stitches_timestamps_v2.json` (old voice untouched; everything from old f728 moved +36).
- Scripts: `a_ext.py` + `a_sec2.py` (replaces a_sec: real calf at 10x cut by a moving plane, joins at 246/247 and 672/673), `render_anim2.py`, `render_all2.sh`, `post_leg2.py` (one caption height, time counters), `audio/mix_st2.py`. Frames in `_temp/leg_v2/half/`.
- Speed lessons: a live SUBSURF on the cells cost 10 of 12.5 s per frame (bake it into the mesh); procedural tissue baked to `tex/sec_*.exr`; about 3 s per half-res frame now.
- Light lesson: suns default to 1 mm shadow texels, so a suture casts no shadow at life size. `shadow_maximum_resolution = .0001` made the outside shots clearly more real.

**FULL render started 2026-12-11 22:26 (user: "stop half rendering and start full quality with motion blur rendering", so no half v2 preview was shown):** `stitches/render_full/` (plan.json, frames, manager.log, finish.log), 1080x1920, 32 spp, sub-frame blur, 2,295 renders, about 5-6 h. Detached `run_full2.py` (resumable: rerun the same command) + `finish_full2.py` (waits for ALLDONE, rebuilds mix `v2_final`, captions, writes `stitches_FINAL_1080x1920{,_no_captions}.mp4`).
- A full-size test before launch caught a state leak (section skin visible in later outside shots): always test frames in the order section -> outside in one process.
- Not yet judged by the user: the v2 voice, the v2 sound mix, the picture.

**Sound v3 (2026-12-13, user: "match the sniper_RELEASE sound volume, expert sound design"):** `audio/mix_st3.py` (patch layer over mix_st2; same 289 cues; knobs via env K_*; defaults = chosen v3h) -> `stitches_mix_v3_final.wav` -> `stitches_FINAL_v3sound_1080x1920{,_no_captions}.mp4` (video stream-copied; v2 files kept). Awaiting the user's ear.
- Diagnosis: both reels were already -14.5 LUFS. The real gap was balance: v2 SFX sat 6 dB under the voice in the phone band (sniper 12), the voice was 1.7 LU under the mix (sniper 0.7), and the music was thin and bright.
- Fix: a hero-transient hierarchy (19 hero frames, -40..+280 ms at full size; fill -6 dB plus a 12 dB carve at 800-5k under the voice; transients under speech carved 7 dB; cold-open hit exempt), whooshes left alone, music body back (low shelf +6, high shelf -7), master -14.6 / -2.8 dBTP.
- **User verdict on v3 (2026-12-13): SFX "still feeling very louder", wants them low enough not to bother viewers.** So the sniper balance numbers are too hot for this user's taste; their ear wins. Added knob SFXALL (whole SFX incl. whooshes) + SFXHI -4: `stitches_FINAL_v4sfx-5dB_*` (SFX -15 dB under VO phone band, every hit under the voice) and `v4sfx-8dB_*` (-18). Awaiting pick. For future reels, start SFX around -15 dB phone-band under the voice, not sniper's -12.
- User then said the -5 dB level was right but felt flat: "adjust sfx with emotions, visual, voiceover and music". **v5 emotion ride** (`EMOK` keyframes in mix_st3.py, frame -> dB on the whole SFX layer, plus +1.5 dB in voice pauses; defaults now = v5) -> `stitches_FINAL_v5emotion_1080x1920{,_no_captions}.mp4`. Same average as -5 dB, beat spread 35 dB: scar-rip climax loudest, hook rip next; rope/rewind/repair low (music carries them); SFX carry the music drop-outs; near-silent suck-out 750-764 before the orange catch, which is held under the word "orange". Awaiting the user's ear. Reusable method for every reel: a per-beat emotion curve on the SFX bus + a pause lift, and check per-beat SFX re voice with `_temp/stitches_sd7/beats.py`.
- Lesson: 0.55 s hero windows covered 34% of speech time and defeated the hierarchy; keep the windows to the transient. Audit scripts: `_temp/stitches_sd7/` (aud.py vs sniper, hero.py, wer.py phone per-sentence WER).
