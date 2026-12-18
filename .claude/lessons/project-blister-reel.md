---
name: project-blister-reel
description: "Blister reel (plan slot A, post Sat 2026-12-19, folder blister/): hook rebuilt 2026-12-18 after the user asked for the first 5 s (swipe rate); VO v2 LOCKED N=1098; v2 FINAL 2026-12-18; user asked 2026-12-18 for v3: Zack light-blue background, realistic shoe fit, sniper captions; v3 FINAL rendered 2026-12-19 02:43 (BLISTER_FINAL_v3_1080x1920.mp4 + _nocaps, ~11.5 h render, checks passed); awaiting user verdict"
metadata:
  type: project
---

Plan: `reference/channel_analytics/CONTENT_PLAN_2026-12-18.md`, body-kit queue ("slot a"). `blister/SCRIPT.md` (113 words, fact table), `blister/SHOT_TABLE_v1.md`, `blister/POST.md`, `assets/blister/SOURCES.md`.

- FINAL 2026-12-18 12:36: `blister/BLISTER_FINAL_1080x1920.mp4` + `_nocaps` from `final_frames/` (merge of `render_v2/`). Checks: 1098 frames, 36.6 s, -14.6 LUFS, TP -2.5, loop diff 1.25 (below the 5.8 median step), mean luma 154-209, crushed <0.4 %. render_v2/ (7k sample PNGs) can be deleted once the user approves the final; ask first.
- v3 (user, 2026-12-18 afternoon, after seeing the v2 final): (1) "light blue background like Zack D Films", (2) "the shoe didn't look real with the foot", (3) "captions exactly like the sniper video in size and font". What I did:
  - Background: `blister/scripts/bl_bg.py` swaps only the camera-ray branch of the world (lighting and reflections keep the old sky) for a screen-space (Window y) gradient. Target sRGB from Zack's skin-tag frames: top (100,187,214), 62 % (160,212,236), 35 % (184,227,246), bottom (176,222,243). AgX + compositor shift colours, so the linear STOPS were calibrated by rendering the bare background and correcting 6 times (`_temp/bg_cal.py`, max error 2/255). No sun glow, clouds or bokeh discs any more.
  - Shoe (`fit_shoe` + `shoe_collar` in `bl_foot_anim.py`): it was 31.5 cm on a 25 cm foot, set off to one side, and 12 % of the foot poked out (leg behind the heel tab, gap at the collar). Now 28.2 cm, rotated onto the foot's own axis, conformed (nothing pokes out, collar pulled to 0.45 cm off the skin), ragged scan collar cut on a smooth line with a 0.3 cm binding roll and an inner lining band, upper desaturated to a white sneaker. The snug fit means the shoe must come on from behind-below and come off back+down first (heel counter swinging into the heel shows skin through the shoe). Rub = heel slip down only.
  - Captions: `assemble.py` now writes the sniper ASS spec (one word, Title Case, Montserrat ExtraBold 104 / numbers 116 coral, 5 px outline #141414, blurred shadow copy +4/+8, centre y 1330). The font file was missing on this PC: downloaded OFL Montserrat-ExtraBold.ttf into `assets/fonts/montserrat/`.
  - v3 FINAL built 2026-12-19 02:43 from blister/render_v3 -> final_frames_v3: 1098 frames, 0 missing, -14.6 LUFS, LRA 1.6, TP -2.5 dB, loop f1098=f1; shoe on/off frames (146-147, 173-174) are the largest motion steps besides the intended whips, and the skin specks are hidden by blur.
  - Whoosh pass 2026-12-19 (user: "add a whoosh sfx on each camera movement to hook the viewers all the time"): BLISTER_FINAL_v3_whoosh_1080x1920.mp4 (+ _nocaps) = v3 picture + `audio/blister_mix_v3.wav`. Of 25 camera moves (peaks from `audio/cam_keys.py`), 9 had no whoosh and 24 of 25 whooshes sat 15-29 dB under the rest of the mix. Added the 9 (CAMWH block) and an automatic per-move whoosh gain in mix_blister.py; v2 script in `audio/v2_backup/`. Mix -14.7 LUFS, LRA 1.7, TP -2.5.
  - Whoosh redesign 2026-12-19, after the user said "the whoosh didn't feel perfect ... act as the most experienced sound designer". Result: BLISTER_FINAL_v3_whoosh2_1080x1920.mp4 (+ _nocaps), mix `audio/blister_mix_v3b.wav`. All 27 hand whooshes were replaced by whoosh_engine.py: 25 camera moves + 4 object moves (roof lifts 500/522, needle 972/999). Levels: -14.6 LUFS, LRA 1.6, TP -2.6; mono fold the same as v2. The first attempt (only louder) is kept as BLISTER_FINAL_v3_whoosh for A/B.
  - v2 versions of assemble.py are in `blister/scripts/v2_backup/`; v2 final stays as BLISTER_FINAL_1080x1920.mp4 until the user picks v3.
- Voice: `blister_vo_v2_LOCKED.wav` = new first sentence "This needle just popped your blister, and now infection can walk right in." + the v1 voice from 4.20 s on (N=1098, nothing after f131 moved). Options in `blister/VO_LISTEN/` (D = used, E, F). Not yet judged by the user's ear.
- v1 scripts are in `blister/scripts/v1_backup/`. `blister/render_full/` holds 12 old v1 frames, never merge it.
- Weak source: Cortese 1968 (83 volunteers, "hurt less") is known only from a search summary; the paper was not opened.
- Two Blender worlds: `bl_foot_anim.py` (f1-262, f630-1098, 1 unit = 1 cm) and `bl_macro_anim.py` (f256-640). `merge.py` dissolves them at f256-262 and f631-637. Pick the world with the environment variable `SET=foot|macro`.

**Finish or change it (from the project root):**
1. `blister/render_v2.bat` (resumable; delete the `.ok` files of changed frames first)
2. `python blister/scripts/merge.py blister/render_v2 blister/final_frames 1 1098`
3. `python blister/audio/mix_blister.py blister/audio/blister_mix_v2.wav _temp/bl_stems`
4. `python blister/scripts/assemble.py blister/final_frames blister/BLISTER_FINAL_1080x1920.mp4 blister/audio/blister_mix_v2.wav`

**Lessons:**
- Hook check that found v1's faults: one sheet of every 2nd frame of f1-150 and ask of each half second "what is new?". v1 had a pop and then 0.7 s of nothing, a torn flap that looked like a slice of bread, dirt-like shadow smudges from things flying above the skin, and 0.9 s of still wound.
- Frame 1: the hero object should be about 65 % of the frame width (v1: 37 %).
- First line = something that just happened to YOU. Do not give away the reel's final reveal in the hook (v1 said "bandage" at 2.7 s).
- A new first sentence can be joined to a locked voice without moving anything: fit it to the old slot (<= 1.10x) and join inside the pause (`vo_takes/join_hookB.py`).
- Torn skin reads as skin only when it is thin, gathered at the tweezers, folded and a bit see-through (`set_roof(rag=...)`).
- Small fast things (spray, flying bits): no shadows on the skin, and slow them until they survive the motion blur (503 px per half frame was invisible, so test at full size with blur). `render_full.py` has a per-frame shutter `SH(f)`: 0.14 on the pop f5-14, 0.5 elsewhere.
- Run a 25 % pass of EVERY frame (about 1 s a frame) before the full render, then `scripts/jumps.py` plus frame-by-frame sheets. It found the stand's shadow vanishing at f850, the sock showing through the x-ray skin at f231, and a plaster that covered the blister for two frames. Single stills had shown none of them.
- Then test about ten frames at full size. Only there did the flat orange bone, the hexagon nuclei and leg stumps poking through the benches show up.
- Highlighting a bone with strong emission flattens it. Use a deeper base colour, a darker rim and emission near 0.15.
- Objects that get switched off in view must not cast shadows on the hero.
- The sky pattern's seam: for a camera that looks straight at it, turn the pattern half a turn (`bl_foot.py`, negated ARCTAN2 inputs). `unseam()` stretches the bokeh there.
- Loop check: compare f1 with the last frame. "Same camera keys" was not enough, because the sideways offset was measured along different axes in the two halves (11 px twitch).
- Cells half sunk in a fluid surface show as polygons. Put them clearly in front of it or behind it.
- Trace strange marks with `scene.ray_cast` from the camera: it names the object in one step. I lost time guessing at reflections and shadows first.
- Render time formula on this PC: about 12 s a frame + 5 s per blur sample. This reel: 1116 frames, about 6100 samples, about 12 h.
- Sound: a 130 bpm loop (Freesound 170591) fitted to exactly 20 bars = the film, so the music loops too.

Related: [[project-beesting-reel]], [[project-ingrown-reel]], [[feedback-user-delegates]], [[reference-channel-analytics]].
