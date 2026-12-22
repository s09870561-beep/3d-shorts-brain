# Heart bullet ("Why the Winner Let Him Shoot First"): who does what

Two people, two machines. The **teammate's laptop builds** the reel (Blender 5.3). The **owner** approves, picks the VO by ear and **renders on their own PC**. Quality first: never lower resolution, samples or asset quality because of a PC limit. Pull before every step and push after it.

**Git carries text only** (plans, scripts, json). Models, .blend files, voice takes, stills and preview videos are ignored by git: put them in the Syncthing folder `_transfer/heartbullet/` instead. New here? Start with `START_HERE_TEAMMATE.md`.

**Read first:** `SCRIPT.md` (title, VO, beats, facts, data checklist), `SHOT_TABLE_v2.md` (the shots and the S01 build notes), and `writers_room/05_decisions.md` (what was chosen and why).

**Superseded, kept for history (do not use, do not delete):** `SHOT_TABLE_v1.md` and `vo_tts_v1.txt` belong to the old medical draft "Why Doctors Leave the Bullet In". The VO text is now **`vo_hook.txt` + `vo_body.txt`**. The old `SCRIPT.md` is in git history.

---

## Owner: 3 decisions before anything is animated
1. **Shot table: APPROVED 2026-12-22** (`SHOT_TABLE_v2.md`).
2. **Title: APPROVED 2026-12-22:** "Why the Winner Let Him Shoot First".
3. **STILL OPEN: VO by ear** (after teammate step 3): listen in `_transfer/heartbullet/VO_LISTEN/` and pick one hook take and one body take. Your ear beats every metric.

## Teammate's laptop (creation)

1. **Pull and re-check two facts.** Run `git pull`, then confirm:
   - nobody has posted a Jackson/Dickinson duel Short since 2026-12-22 (Zack D. Films title list via yt-dlp, youmadeit3d, Moodie). If a big channel has, stop and tell the owner (01_topic fallback: the WWI dummy head);
   - Jackson is still on the $20 (uscurrency.gov).
2. **Assets, library first.** These can be gathered before approval. Sources are listed in `writers_room/04_visual.md` §6.
   - **Flintlock duelling pistol:** Sketchfab or BlenderKit (`flintlock pistol`, `dueling pistol`, `Wogdon`, `Manton pistol`). Fallback: `generate_3d` from a CC0 Met Museum photo.
     - Split the cock, frizzen, trigger and pan into separate objects.
     - Use a right-hand lock and **never mirror** it.
   - **Characters:**
     - Jackson = **Eric Rigged 001**, tall and gaunt;
     - Dickinson = Renderpeople **Nathan**;
     - Overton = **Manuel**, grey, ~53;
     - Catlett = a different body in the background.
     - Never clone the hero mesh. HumGen3D for hair.
   - **Clothing (1806 civilian):** frock coats or tailcoats, waistcoat, stock, breeches, top or Hessian boots. Jackson's coat hangs loose (cloth pass). No tricorns, no percussion caps, no revolvers.
   - **Body kit:** the hand rig (`assets/human_base_meshes/hand_rig.blend`); the skeleton (`assets/vest/bk/skel.blend`); a beating heart from Sketchfab or BlenderKit; the vest/skin-tag cutaway shaders.
   - **World:** Poly Haven morning HDRI. A **clearing under tall tulip poplars** on a river bottom, not an open meadow; the trees stay soft and the sky stays bright.
   - **The $20:** a stylised one-sided note.
     - Use the public-domain BEP engraved portrait (Sully pose, Wikimedia Commons link in SCRIPT.md), a generic guilloche, "20" and "TWENTY DOLLARS".
     - No serials, seals, signatures or security features.
     - Delete any real-note scans after use.
   - **Procedural only:** the 13.5 mm ball, the pegs, the window, the flame/smoke for the slow segment, and the graphics.
   - **Import cleanup** follows CLAUDE.md §3. Log every source and licence in `assets/heartbullet/SOURCES.md` and `heartbullet/CREDITS.md` (Renderpeople CC BY credits, freesound IDs, "U.S. government work, public domain; stylised, not a reproduction of currency").
3. **VO takes** (`VOICEOVER_RECIPE.md`; the key comes from your own `ELEVENLABS_API_KEY` environment variable).
   - Copy `dragon/gen_vo_natural.py` into `heartbullet/vo_takes/`.
   - **Hook:** 3-4 seeds from `vo_hook.txt` at stability **0.5**. Keep only takes where **"heart" ends by 2.0 s** and **"first" starts at 3.8-4.2 s**, with stress on "one" and "first".
   - **Body:** 2-3 seeds from `vo_body.txt` at stability **0.75**.
   - Splice with `meteor/vo_takes/splice.py` (the cut must sit below -75 dB in the pause after "first"), then finish with `meteor/vo_takes/finish.py`.
   - Trim pauses only (0.17-0.32 s); the first 18 s must hold under ~2 s of silence. No speed-up past 1.10x. Whisper must return all 95 words.
   - Put the listening copies in `heartbullet/VO_LISTEN/` and copy them to `_transfer/heartbullet/VO_LISTEN/` (git ignores audio). **Wait for the owner's pick.**
   - Lock the pick as `heartbullet/heartbullet_vo_LOCKED.wav` (read-only, never overwritten).
   - Place word starts on the spectrogram (`dragon/vo_takes/master_A/spec_a.py`, `stamps_A.py`) and write `heartbullet_timestamps.json`.
   - Re-time the frames into `SHOT_TABLE_v3.md`, headed "retime of approved v2, no shot changes". A change of content needs a new "Approved".
4. **Gate A, the frame-1 still** (S01 build notes in `SHOT_TABLE_v2.md`).
   - Render f1 at full resolution, a 108 × 192 tile and a greyscale copy.
   - Run `snowsniper/scripts/scrpos.py` (copied) and check:
     - pistol **≥ 60 %** of the width;
     - ball **≥ 6 %** of the width and **≥ 25 luma** off what's behind it;
     - flame readable in greyscale.
   - **Lock state:** cock forward, flint down, frizzen open, pan smoke; lock facing the camera, not mirrored.
   - Copy the stills to `_transfer/heartbullet/gateA/` (git ignores images); the owner checks them.
5. **Gate B, hook blocking** (after "Approved").
   - Build S01 as `pose(frame)` code. Block S02's opening, and render **f1-200** at final resolution with EEVEE (preview samples are fine for this gate only), captions burned in, as `heartbullet/previews/hook_block_v1.mp4`.
   - From the project root, run:
     - `python reference/channel_analytics/hook_motion.py heartbullet/previews/hook_block_v1.mp4` → **first 2 s avg ≤ 8** (hits 3.3-7.5; flops 10-19). Check it with and without captions.
     - `python reference/channel_analytics/cut_count.py heartbullet/previews/hook_block_v1.mp4` → the first cut is **≥ 5.1 s** and nothing comes before it.
   - Make a 120-frame contact sheet: something new about every second, never a still.
   - **If it fails:**
     - motion > 8: calm the flame and embers first, then the push;
     - the snap at 4.0 s counts as a cut: smoke ≤ 25 %, kick ≤ 4°;
     - the rewind counts: stretch it, starting from the first sound of "Twenty-four".
   - The last fallback is P1 as first written: a hammer click on f18, the shot on "first" (`writers_room/02_hooks.md`).
6. **Build the rest.**
   - Save after every build script. Use context-safe `bpy.data` code only. Characters breathe in every hold.
   - **Hero frame gate:** f482, the ball against the ribs and breastbone with a clear gap to the heart (never in it or around it).
7. **Gate D, full blocking.**
   - Run `cut_count.py` on the whole blocking: exactly the 4 planned events (f156, f408/410, f660, f757), **never more than 2 in any 10 s window**, none before 5 s.
   - Run `path_check.py` (copied from snowsniper): no camera path through people or trees.
   - FX readability: the dust puff, arrow, peach outline, flashes and counter are in frame on their words, inside the safe zone, and ≥ 25 luma off the background.
8. **Gate 2 preview + review panel.**
   - Make the preview with the graphics (sniper typography, captions at y = 1330, one top stat slot), a temp sound bed and the key hits.
   - Build the evidence pack (`.claude/review/make_evidence.py`) and run the 15-agent panel (`.claude/review/README.md`).
   - Fix every must-fix in `reviews/00_DIRECTOR_SUMMARY.md`. The owner gives the Gate 2 verdict.
9. **Pack for the render PC.** Copy `_tools/pack_snowsniper.py` to `_tools/pack_heartbullet.py`, pack the scene and send it through Syncthing `_transfer/`. Push.

## Reviewers' notes from the final sign-off (2026-12-22)
Full text: the "Final sign-off (v2)" sections in `writers_room/reviews_*.md`.

- **Voice takes:** "Fire." must sound like the word being given, not an order to the viewer; keep it in the same voice. Put the stress on "before" in "Shoot before the word". "heart" ends by 2.0 s and "first" starts at about 4.0 s.
- **S01, when re-timing to the locked VO:** start the rewind on the first sound of "Twenty-four", so the boom lands before time reverses. Let the pistol clear the bottom edge on the last frame before the cut, so there is no empty sky. If the rewind has to be longer, stretch it from "Twenty-four", not from f124.
- **S01 focus:** if the fired lock is soft at full size, focus at about 0.47 m instead of 0.40 m.
- **Check on the renders:**
  - f1: hammer forward, frizzen open, gun not mirrored;
  - f482 and S07: a visible gap between the ball and the heart;
  - S06: the hammer never rests midway, no spark on the misfire, no wound shown on Dickinson;
  - S08-S09: the ball is right of centre on the portrait; no serial numbers or seals on the note.

## Owner's PC (render and finish)
1. **Blender version:** if this is the GPU PC with the Quadro M1200, render with **Blender 5.2.4** (5.3.1 draws only the sky there). Render frame 1 and compare it to the teammate's frame 1 before the full run (`.claude/lessons/project-gpu-pc-blender53.md`).
2. **Final render:**
   - background `blender -b`, a **PNG sequence**, full resolution, **never lower the samples**;
   - keep the GPU idle (GUI on the startup file) and check the free space on D:;
   - run `_temp/render_watchdog.sh` beside it (`.claude/lessons/project-render-stability.md`);
   - count the frames after DONE.
3. **Sound:**
   - real recordings: flintlock shot, flint strike, cock click, black-powder boom, birds; reuse the heartbeat 428874, rib snap 388020 and cloth 320876;
   - camera whooshes via `whoosh_engine.py` from the measured camera path;
   - template `snowsniper/audio/mix_ss.py`; master at -14 to -15.5 LUFS, true peak ≤ -1 dB;
   - **8 f of total silence** on the failed pull, and **no triumphant sting** on "Andrew Jackson".
4. **Captions and master:** libass, sniper typography. Run `hook_motion.py` and `cut_count.py` once more on the **final master**, then the review panel before upload.
5. **Posting day:**
   - re-check the $20 status and saturation;
   - title "Why the Winner Let Him Shoot First", no hashtags;
   - any thumbnail or still showing the note must be under 75 % or over 150 % of real size;
   - a person checks the note design before upload (not legal advice).
6. **At 48 h:** read "stayed to watch". ≥ 82 % → plan a sequel; < 77 % → drop this topic family.
