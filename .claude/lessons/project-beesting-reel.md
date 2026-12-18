---
name: project-beesting-reel
description: "Bee stinger reel (Splinter follow-up, folder beesting/): FINAL rendered 2026-12-17 (BEESTING_FINAL_1080x1920.mp4 + _nocaps, N=1100, 36.67 s), sound mix v2; awaiting user verdict. Pop-in, charger and card-wipe lessons"
metadata:
  type: project
---

Started 2026-12-17 from idea 2 in `reference/channel_analytics/NEXT_IDEAS_2026-12-17.md`.

- `beesting/SCRIPT.md` v1 (114 words, fact table), `beesting/SHOT_TABLE_v1.md` (timed to take A, N=1100). User handed over all choices 2026-12-17 ("its all up to you"). Still show them the previews.
- Voice options in `beesting/VO_LISTEN/`: A = hook_s37 + body_s11, B = hook_s11 + body_s11, C = hook_s37 + body_s37. **A is LOCKED** as `beesting_vo_LOCKED.wav`; frames and beats in `beesting_timestamps.json`. Raw word starts are in `vo_takes/master_A/A_refined.json` (not hand-checked).
- Device: a real-time 20 s clock from f77 to 0 at f677, on "credit card". Re-check this if the voice changes.
- Facts: the full Lancet 1996 text is at https://bees.ucr.edu/bee-sting-removal (PubMed blocks scripts, PNAS gives 403). "Seventy stings" = 50 + 20 for subject PKV, our own sum.
- Bee: Sketchfab e94eda08f2714a49a486af714adabce0 "The Honeybee", Kenny.Maguire.Studio, CC BY. Cleaned file: `assets/beesting/bee.blend` (git does not carry it: rerun the import and `scripts/make_bee.py`). It is rigged: 152 bones, wings, legs, abdomen, sting sheath.
- `assets/human_base_meshes/hand_rig.blend` is missing on this PC; rebuild it from `splinter/scripts/make_hand2.py`.

**Blender:** `beesting/scripts/bs_set.py` builds the world (1 unit = 1 mm, cut plane y=0, sting hole at the origin), `bs_anim.py` has `pose(frame)`, `still.py` and `preview.py` run in background Blender 5.3 with `--factory-startup`. It loads helpers from `skintag/scripts` and `ingrown/scripts/ing_set.py`, so do not change those.

**Lessons:**
- An appended rig reports an identity matrix until `view_layer.update()`: read its scale only after that (the bee came out 100x too big).
- For a side-on creature that does something at its tail, start in profile so it reads at once, then orbit behind it; from the front its own legs hide the action.
- Human skin: peach ramp, pink blotches, freckles and fine crossing lines. The pad relief from the skin tag world reads as a reptile when the frame is wide.
- Extra fill and rim lights overflow the EEVEE shadow buffer on this card: switch `use_shadow` off on them.

- Gold venom vanished against the yellow fat layer: keep the stinger tip in the red dermis and give the venom a glow.
- The clock sits top left (17 % across, 17.5 % down) because hero subjects fill the middle.
- The user does not want a full preview render: show selected shots at half size (said 2026-12-17). Measured at 50 %, 16 samples: about 4.8 s a frame with the bee, 2.8 s in the cutaway.

**Final render (2026-12-17):**
- The user approved the two test clips and asked for the full-quality render. The new shots (S02, S03, S06-S12) were only checked by us, so point that out when handing over.
- `scripts/render_full.py -- 100 48 "D:/3d shorts/beesting/render_full" "1-1100"` runs as its own process (`render_full.pid`, `render_full.log`) and is resumable: run the same command again. Then `scripts/merge.py render_full final_frames 1 1100`, then `scripts/assemble.py final_frames OUT.mp4 audio/beesting_mix_v1.wav` from the project root.
- Blur window is f to f+0.5, not centred, so cuts on whole frames stay clean. Objects whose corners are off screen (the card wipe) are missed by the speed meter: those frames have a forced sample count.

**More lessons:**
- The `al["hand"]` pinch needs Rotation(yaw 305, Z) @ Rotation(-90, X): back of the hand behind, finger and thumb either side of the prop. With the old yaw the palm covered the lens. A negative `open_` (about -.35) closes the pinch tighter.
- The sky used the compass angle, which leaves a vertical seam straight behind the camera: `unseam()` in `bs_set.py` bends it back to 0 there.
- Check every prop's first visible frame: the bees and the two stingers popped into the middle of the frame until their start was moved outside it.
- A track at exactly 120 bpm (Freesound 387223) puts a beat on every one-second clock tick; its first swell is placed on clock zero. Its channels are out of phase, use the left one only.

**Finished 2026-12-17 (evening):**
- Files: `beesting/BEESTING_FINAL_1080x1920.mp4` and `_nocaps.mp4`, sound `audio/beesting_mix_v2.wav` (-14.8 LUFS, LRA 1.2, TP -2.5). Awaiting the user's verdict on sound and on the shots they had not seen.
- The charger came unplugged at 09:03 and the PC died at 09:21 with 634 of 1100 frames done. The `.ok` files made it resumable with no loss. Render time was about 9 h in all; check the charger before a long render and watch the battery status, not only the log.
- Every-6th-frame sheets hide one-frame faults. Run a per-frame check on the merged frames (brightness jump and one-frame outliers) and look at the flagged spots frame by frame. It found three faults that stills had missed: bees and target rings switched off in full view (f634), the card switched on in view (f646), and a wipe that covered the frame between two blur windows (f905).
- With a shutter of f to f+0.5, a wipe faster than one frame can cross the lens in the unrendered half. Time its edge to cross at f+0.1 to f+0.5.
- A wipe object must not be the same object as a prop in the next shot, or the prop appears one frame late.

**Sound design v3 (2026-12-17, user: "act as a most experienced sound design expert"):** `beesting/audio/mix_beesting_v3.py` -> `BEESTING_FINAL_v3sound_1080x1920{,_nocaps}.mp4`, plus `_SOFTER_` (effects 4 dB lower). Awaiting the user's ear; the v2-sound files are untouched.
- Method worth reusing: export bee, card, hand and camera motion from the animation code (`beesting/audio/v3/motion.json`, 2 samples a frame) and drive level, pan and pitch of the bees from it. Measured in the stems, all hero hits land within 2 frames.
- Ideas: three places (meadow, inside the skin, deadpan test), one clock, one pump motif (real Doppler blood-flow recording 871122, slowed to the clock) that fades to an empty-straw slurp, drum loop 843467 at exactly 120 bpm on the same grid as the clock and the music.
- **The titles of Freesound files cannot be trusted.** An AudioSet tagger (`beesting/audio/tools/tag.py`, env `_temp/tag_venv`, model cached in `_temp/hf`) tells what a clip sounds like: "squishing gel" 575333 = gears, "summer meadow with wind" 639459 = waterfall, "Tape audio rewinding 2" 815689 = alarm, tweezers 568984 = bell. Low bee recordings read as cars until 700 Hz and up was lifted.
- `beesting/audio/tools/audit.py` lists cues that are masked in every band: 46 of 463 were, including the biggest hit of S09.

**How to apply:** for changes, edit the scripts, delete the `.ok` files of the affected frames, then rerun `render_full.py`, `merge.py` and `assemble.py`. Related: [[project-splinter-reel]], [[project-ingrown-reel]], [[reference-channel-analytics]].
