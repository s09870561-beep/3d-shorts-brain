---
name: reference-studies
description: "Where the reference-short frame studies live (youmadeit3d, Dr. Tie dragon, Moodie sniper, Zack D. Films splinter) and the reusable analysis scripts"
metadata:
  node_type: memory
  type: reference
  originSessionId: f58ae697-6518-4d4b-9f6d-dcd8746609fd
  modified: 2026-12-10T05:43:35.491Z
---

Reference frame studies (30 fps frames, contact sheets, Whisper transcripts):
- @youmadeit3d (Cu Chi Tunnels 7J2V-np5Bks, Cave Home 0qy8Q1-CGaA): `reference\STUDY.md`, sources in `reference\<id>\`
- Dr. Tie dragon fire (3kNwqcY18fg): `reference\3kNwqcY18fg\STUDY.md`
- Moodie sniper (7By-JrhAuO0): `reference\7By-JrhAuO0\STUDY.md`
- Zack D. Films splinter (yGw0nhlUtkQ): `reference\yGw0nhlUtkQ\STUDY.md`
- Zack D. Films blown veins (J9t9XfHG1lc, read 2026-12-09): `reference\J9t9XfHG1lc\STUDY.md`; user wants to beat it on animation, sound and script

- Zack D. Films cactus spines (-PFDUOFCMl0, read 2026-12-10): `reference\-PFDUOFCMl0\STUDY.md`; draft script `cactus\SCRIPT.md`; user wants to beat it on hook, retention, animation, sound, VO and script

- Zack D. Films stitches (ttuKeS5k4Uo, read 2026-12-11): `reference\ttuKeS5k4Uo\STUDY.md`
- Zack D. Films skin tag (hdW-XeoDzzA, read 2026-12-16): `reference\hdW-XeoDzzA\STUDY.md`; our version is [[project-skintag-reel]]
- Zack D. Films ingrown hair (Ewfnd2Fvi3c, read 2026-12-16): `reference\Ewfnd2Fvi3c\STUDY.md`, with a Blender rebuild table and a proposed direction

- Zack D. Films blood-vessel length (c5G_25dhoeU, 158 M views, read 2026-12-16): `reference\c5G_25dhoeU\STUDY.md`. Scale-comparison format: impossible hook, strawman, 5-step geographic ladder, one red strand links 7 worlds, callback ending; Blender build table included. The 100,000 km premise is disputed, so verify it.

Reusable analysis scripts in `_temp`: `analyze_ref.py`, `ref_motion.py`, `ref_strip.py`, `ref_audio.py`, `ref_segstats.py` (per-segment luma/sat/motion: `ref_segstats.py <root> start:end:name ...`). Download: `python -m yt_dlp` (no exe on PATH). Run numpy scripts without `-I` (numpy is in user site-packages).
Whisper medium model is cached at `_temp\whisper_models` (`--model_dir`); faster_whisper lives in `_temp\stt_venv\Scripts\python.exe`. On 2026-12-09 it hung on an HF Hub check (set `HF_HUB_OFFLINE=1`); YouTube auto-subs (`--write-auto-subs`) give per-word timings as a fallback.

On this PC `stt_venv` and `whisper_models` are gone (checked 2026-12-16). Faster route for captioned Shorts: read the script off the caption cards, then force-align it with `_temp\align_venv` + `_temp\torch_hub` (same method as `skintag\vo_takes\master_A\fa.py`); 75 words came out clean even under music.

Use studies as background only, never as targets: [[feedback-original-direction]].
