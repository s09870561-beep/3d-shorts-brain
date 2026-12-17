---
name: project-vest-reel
description: "Bulletproof-vest reel (plan slot Sat 12-19, bullet kit, this PC): SCRIPT v1 + VO LOCKED 2026-12-17 (N=1066, 35.5 s) + SHOT_TABLE_v1; next = Blender build"
metadata:
  type: project
---

Folder `vest\`. Reel 2 of the 7-day plan (`reference\channel_analytics\CONTENT_PLAN_2026-12-18.md`), built on the bullet + sky PC. The other PC builds the blister reel for the same day.

- Script `SCRIPT.md` (about 100 words, fact table): hook "This vest just stopped a bullet. And it can still punch four centimetres into your chest."; reveal: Richard Davis shot himself in his own vest 192 times. 44 mm = NIJ 0101.06 clay backface limit; 1,400 km/h = NIJ level II 9 mm test round.
- VO LOCKED 2026-12-17: `vest_vo_LOCKED.wav` (read-only) = hook seed 23 (stability 0.5) + body seed 37 (0.75), N=1066, 35.53 s, -15.5 LUFS, TP -1.5. Picked by pitch (hook ~+4 st over calm, widest range) and the longest pause before "and shot himself". All 9 splices passed Whisper with zero word diffs. A/B/C in `VO_LISTEN\`. The pipeline is copied from sky-bullet into `vo_takes\` (splice point "into your chest.").
- Word frames `vest_timestamps.json` (Whisper medium fast pass; refine with the wav2vec2 `fa.py` before the final sync).
- `SHOT_TABLE_v1.md`: 14 shots, self-approved under [[feedback-user-delegates]]. Show the Davis beat as a vest test, never as self-harm; no blood.
- Tooling lesson: the faster-whisper medium cache in `_temp\whisper_models` is incomplete (model.bin missing) and hangs offline. Use openai-whisper with `download_root=_temp/whisper_models` (medium.pt, small.pt cached) instead.

Next: build in Blender with the sniper bullet shader + Eric rig → contact sheet of f1-120 → full render overnight → sound from `mix_sky.py` + captions. Related: [[reference-channel-analytics]], [[project-skybullet-reel]].
