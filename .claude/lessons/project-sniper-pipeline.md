---
name: project-sniper-pipeline
description: "Sniper reel (released 2026-12-07): final files, CC-BY credits, and reusable lessons (real SFX sources, Whisper timing, motion blur, cameras)"
metadata:
  node_type: memory
  type: project
  originSessionId: f58ae697-6518-4d4b-9f6d-dcd8746609fd
  modified: 2026-12-13T15:47:36.966Z
---

Sniper-bullet reel (own version of Moodie 7By-JrhAuO0) is done: `sniper/sniper_RELEASE_1080x1920.mp4` (+ `_no_text`), cover, `POST.md`; credits in `sniper/CREDITS.md` must go in the post description. Locked VO `sniper_vo_v3_LOCKED.wav` (N=1185). Scripts in `sniper/scripts/` (v2_* build, `render_final.ps1`, `mix_final.py`, `overlay_final.py`, `assemble_release.sh`, `cover.py`).

**Result (user, 2026-12-13): the best performer so far, millions of YouTube views.** The user wants more reels like it. Formula I credit: "you" + a number in the first 5 words ("This bullet hits you in nine seconds"), a countdown that holds retention, invisible physics made visible, a counter-intuitive line ("aimed at empty sky"), one tiny human action beating the physics, a dark loop ending. About 130 words / 39 s, longer than the Zack median, and it still won.
Picture analysis of the release (2026-12-13; sheets, motion and cut data in `_temp/sniper_anal/`): the bullet tip fills the lens by word 4; the boot is set up at 2-4 s and pays off at 35 s; the copper bullet is in about 65% of frames against a muted desert (sat .32); a new picture about every 2 s (about 20 setups, 74% of frames moving); every number is drawn in 3D (ghost path, 10 m bracket, ring on the Earth); a mode change about every 10 s (scope POV at 9 s, space at 22 s, face close-up at 33 s); seamless loop into the lens. Weak spots: no clock for 10 s (f132-430), a slow 4 s sniper orbit on the backstory (f756-870), blurry cloud mush f648-660, a stiff game-like face.

**Lessons:**
- ElevenLabs Multilingual v2 for Lawrence is rejected ("AI generated"): v4 only.
- Whisper / stable_whisper misplace words around pauses by up to 0.8 s and start ~0.06 s late: check on a spectrogram and snap to pause edges.
- Freesound HQ previews download without login (CC0 filter in the search URL). Mixkit wavs: `assets.mixkit.co/active_storage/sfx/ID/ID.wav`.
- Intelligibility test: phone-filter the mix (300–7000 Hz mono) and run faster_whisper on a numpy array (its file loader is broken in stt_venv).
- Sketchfab search needs 1–2 word queries; check imports for broken custom normals (black when front-lit).
- Scatter shadows were ~70% of frame time: key each cluster visible only in its shots.
- Blender merges fcurve keys closer than ~0.01 frame: a CONSTANT end key must be ≥0.05 frame before a half-frame cut.
- EEVEE single-step motion blur smears sky over ground on fast shots: use 8–12 blur steps on those frames.
- A bullet seen less than ~18° off its axis hides its tip: aim ~30–36° off the view axis. A 1 cm heel lift is invisible on a phone (needs ~3 cm).
- A 3D Bezier seen from its start hooks in perspective: place control points in screen space, spaced geometrically in depth.
- High cameras see the world's below-horizon colour as an orange band: clamp it in the world shader.
- Stopping a background render task leaves blender.exe running: find it by command line and stop that PID.

Related: [[feedback-original-direction]], [[project-gate7-audio-captions]]
