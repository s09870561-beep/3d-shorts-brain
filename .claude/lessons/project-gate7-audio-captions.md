---
name: project-gate7-audio-captions
description: "Finishing pipeline lessons: real-recording SFX only, VO ducking, own LUFS/TP master, libass captions with overlap check, encode settings"
metadata:
  node_type: memory
  type: project
  originSessionId: f58ae697-6518-4d4b-9f6d-dcd8746609fd
  modified: 2026-12-09T09:32:33.742Z
---

**Sound source rule:** the user rejected all synthesized audio on the dam reel (2026-12-03): use real recordings only (CC0 Freesound, Mixkit, ElevenLabs SFX where needed). The old synth engine (`_temp/g7_audio.py`, `g7c_engine.py`) is retired as a sound source; Basement/Cave used it.
Never use freesound 399548, 409824, 96176 (not cleared for monetised video).

**Mix (still valid):**
- Split-band sidechain ducking: bed >600 Hz dips ~10–13 dB under VO, low end only ~3–6 dB. Judge intelligibility on the 600 Hz–5 kHz band, and test with a phone filter (220 Hz–8 kHz, mono) A/B.
- Retention moves the user liked (cave v2, "perfect"): phone-speaker harmonic layer (110–480 Hz) on big hits, cold-open hit in the first frames, 0.25 s suck-outs before big hits, "fix complete" chime in the gap AFTER the noun, 0.5 s risers into payoffs.
- Own BS.1770 meter + 4x-oversampled lookahead limiter, cross-check with `ffmpeg ebur128=peak=true`. Mono VO counts +3 dB when duplicated to stereo. AAC can add ~1.3 dB to transients: leave headroom.

**Captions:** ASS + libass (`subtitles=...:fontsdir=<fonts>`, fonts copied locally). Sniper caption spec (user asked for it again on blister v3, 2026-12-18): `sniper/captions/sniper_FINAL.ass` styles, reusable code in `blister/scripts/assemble.py`; font file `assets/fonts/montserrat/Montserrat-ExtraBold.ttf` (OFL). Check caption vs 3D overlay overlap at stroke level, not bbox; use a per-caption placement solver (`g7c_place.py`, `g7c_overlap.py` as templates).

**Encode:** CRF16 slow High@4.2, `scale=out_color_matrix=bt709` + bt709 tags.

Related: [[feedback-vo-pick-by-ear]], [[project-blender52-gotchas]]
- Camera whooshes (user flagged 2026-12-10 "no whoosh on camera movement"): on veins v3 they were placed at -27..-13 dB and then went through the speech ducks too, so they sat 15-30 dB under the mix and couldn't be heard. Fix: give them their own bus with only a -4 dB 1.2-4 kHz carve under the voice, place them at -13..-6 dB by camera speed (-2 under voice), add a slowed whoosh_deep layer below 450 Hz for moves of 0.4 s or more, and give step-pushes explicit whooshes. Check each whoosh's window RMS against the mix (aim for -7..-1 dB), then confirm phone WER is unchanged (it was, 0.9%).
  - Vest v3 (2026-12-18, user asked for "sfx on every camera move and shift"): place them from the MEASURED camera path, not by eye. `vest/scripts/campath.py` (background Blender, camera_at() every 1/4 frame) -> `cam_motion.py` (screen widths/s = rotation + perpendicular translation / focus distance + zoom, over the horizontal FOV) -> peaks with find_peaks on log speed (prominence .25). Each peak gets `mwhoosh()` (mix_vest.py): peak on the fastest frame, stretched to the move, envelope from the speed curve, pan drift, deep layer for moves >= .4 s. Families: whip mk_1468, swish 1471, snap 2607, mid 2605, air 1474, deep 2604.
  - On the vest the lesson's -4 dB 1.2-4 kHz carve was NOT enough: speech margin fell 15.0 -> 9.7 dB and short words under whips went to -17 dB. What worked: cam bus -4 dB, 600 Hz-5 kHz carve -16 dB plus -4 dB broadband under speech, driven by a more sensitive voice detector (ve / -34 dB, 60 ms hold), and 3-4 dB less on whips that land on a word. Result: whooshes -1..-9 dB vs the mix, median margin 14.0, worst word +0.8, LRA 2.1.
  - Check the FIRST WORD separately (Whisper on the first 6 s, phone band): a thump on f1 plus the loop whoosh wrapping into f1 made Whisper hear "And this vest...". Nothing new may sit on the first syllable.
- Hook sound design (user flagged 2026-12-10 "hook sound is very weak"): on veins v3 the hook SFX and music sat 20-28 dB under the voice in the phone band (300-7000 Hz). The opening "hit" was sub-only, so phones couldn't play it, yet it still filled the LUFS meter. The fix that worked:
  - a separate hook bus with only a light speech-band carve;
  - phone-audible impact and heartbeat layers made by saturating the sub into a 150-1400 Hz body;
  - a reversed slowed-whoosh riser plus a speeding heartbeat into the puncture, with the music cut 0.4 s before it;
  - no music low-pass during the hook.
  Targets: hook SFX at about the voice's integrated level, hook 3 s short-term about 3 dB hotter than the body, key hits within about 2 dB of the voice's phone-band peak.
- ElevenLabs SFX often put the real transient late (the latex_snap and wet_tear peaks are at about 0.65 s). Check the envelope and use t0 plus align="peak", or the cue lands soft and late.
- **Mono/phone audit (veins v3, 2026-12-10):** the reused sub-hit `fs856174` has uncorrelated lows (corr +0.13 under 140 Hz) and its saturated 150-1400 Hz body comes out anti-phase (corr -0.21). Every hit()/impact() therefore cancels on mono phone speakers, and the seal tear lost about 16-20 dB in mono (SFX L/R corr -0.98). Before using any hit source, sum it to mono, and check the mono fold-down of the whole mix at every big hit. The same audit also found:
  - The v3 mix had +17.5 dB at 63 Hz relative to 1 kHz (Zack: +4).
  - The music sat 22-30 dB under the voice in the phone band.
  - The climax was the loudest moment full-band but the quietest in the phone band.
  - Audit scripts: `_temp/sd_audit/audit*.py`.
- **v4 recipe that passed the audit (veins, 2026-12-10)** — `veins/audio/mix_v4.py` is the template:
  - Every non-ambience cue goes through mono() (corr < .6 -> left channel only).
  - `monolow` on the master: the side channel is high-passed at 150 Hz.
  - Sub budget: below 70 Hz passes only in windows around 4 story hits.
  - Music phone-band sits about 9 dB under the voice in gaps and about 15 dB under while speaking. The split-band duck crosses over at 280 Hz: a dark track's phone energy is at 300-500 Hz, so a 500 Hz split hardly ducks it.
  - Key cues sit -1 to -5 dB from the voice's phone-band peak, and the climax gets the highest one.
  - Every cue gets a 3 ms fade-in.
  - LTAS check: compare against pink noise, which reads +12 dB at 63 Hz relative to 1 kHz on a per-Hz Welch spectrum, not against 0.
- **Veins CC0 kit** (`assets/veins/sfx/`, `sources.json`, `kit/`): heartbeat 428874 (real field recording, 10 lub-dub slices `hb_XX`), ticks 434841/412751, hospital room tone 670070, ZAZZ impacts 754420-4 (use left channel). Avoid 213181 (anti-phase) and 249716 (looks synthetic).
- **Meter traps (cactus v6, 2026-12-11):**
  - A phone-band (300-5000 Hz) cue meter misses bright cues. Raising a 1 s EL ting to match pushed momentary loudness to -5 LUFS and LRA to 5.6. Always check the ebur128 momentary/short-term curve after any level move; S at time t covers t-3..t.
  - Real impacts keep long 90-150 Hz tails: decay-envelope them (tau 0.4 s).
  - Whisper on the full file is context-fragile: one word flipped when unrelated windows changed. Judge intelligibility with per-shot excerpt transcription (`_temp/cactus_sd6/local_wer.py`).

- **Whoosh design (blister v3b, 2026-12-19).** The user rejected a version where the whooshes were only made louder ("didn't feel perfect"), so they are now designed per move. Reuse `blister/audio/whoosh_engine.py`; mix_blister.py exec's it and calls `WH_FINISH()`:
  - `cam_keys.py` exports camera speed, orbit and zoom per frame from the scene key tables, into `cam_motion.json`. Measuring motion from the video fails on a flat background.
  - One whoosh per speed peak, built in layers:
    - **AIR core:** a real whoosh re-timed so its swell matches the move's acceleration. Its peak lands half a frame before the fastest frame. It is re-shaped by the speed curve, through a lowpass that opens with speed (dark when slow, up to 15 kHz on whips).
    - **GLIDE:** for moves longer than 0.8 s, a long whoosh flattened into steady air (divide by its own envelope), then shaped by speed^1.1. The air keeps moving until the camera settles, and fades within 10 frames after.
    - **TOP:** a short swish on moves with speed > 3.
    - **LOW:** a 240 Hz layer on moves with speed > 4.5.
    - Pan follows the orbit direction. Music dips 2.5 dB under whips.
  - Each move is levelled as one group against the rest of the mix: -8.5 dB for slow moves up to -2.5 dB for whips, and never louder than voice -2.5 dB (phone band) while someone talks.
  - Smooth the speed only across world dissolves; elsewhere, smoothing merges nearby moves.
  - Clamp every `uniform_filter1d` result before sqrt or power. Tiny negatives become NaN and silently drop layers (they made the whole mix NaN once).
  - Check with `wh_audit.py`, the level per frame against speed, and `wh_spec.py`. The spectrogram hides dark glides, so trust the numbers.
  - Freesound titles lie, so tag every whoosh. Rejected: 349698, 146932, 80937, 389590, 268226.
- Whooshes were inaudible AGAIN on blister v2 (2026-12-19): 24 of 25 sat 15-29 dB under the rest of the mix, because hand-set cue levels lose against music, VO and hero SFX. Now automated, so reuse it (`blister/audio/`):
  - `cam_keys.py` gets the camera speed per frame from the scene's own key tables (exact; no Blender needed). Measuring from the video fails on the flat Zack background, which has no texture, so it reads as "not moving".
  - Every speed peak (find_peaks height .75, prominence .35) gets a whoosh.
  - Mix: each move's whoosh is gained to a target vs the rest of the mix in a -0.3..+0.2 s window: -8 dB for slow drifts up to -2.5 dB for whips. The gain is capped so the whoosh stays at or below voice -2 dB (phone band) while someone talks, with an extra 3 dB carve at 0.9-4.5 kHz.
  - `wh_audit.py STEMS keys.json` lists every move and its level, so you can prove each whoosh is heard.
- openai-whisper is NOT installed on the blister PC (the WER check exists only on the other PC). Here, use the phone-band levels instead.
