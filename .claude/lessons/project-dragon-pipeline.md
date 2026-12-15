---
name: project-dragon-pipeline
description: "Dragon reel (released 2026-12-08): final files, credits, how to patch single frames, AgX fire rule, rig and render lessons"
metadata:
  node_type: memory
  type: project
  originSessionId: f58ae697-6518-4d4b-9f6d-dcd8746609fd
  modified: 2026-12-09T09:32:34.115Z
---

Dragon reel (own version of Dr. Tie 3kNwqcY18fg) is done: `dragon/dragon_RELEASE_1080x1920.mp4`, cover (`dragon_cover_1080x1920.png/.jpg`, `_temp/dragon/cover.py`), `dragon/POST.md`. Locked VO `dragon_vo_v2_LOCKED.wav` (N=1191). Locked code copy: `dragon/scripts_locked_final`.
CC-BY credits: "Wyvern Fishing" by BenoitGagnier, "Violet Ground Beetle" by sir.noahmiller.

**Pipeline (`dragon/scripts/v3/`):** `anim3.py` = every frame as a function of frame number (edit there, never key by hand); `sup3.py <outdir> <pct> <samples>` = resumable render that restarts on crash/hang; `post3.py` = grade, joins, captions; `mix3.py` = sound. Rigged master `dragon/dragon_v3_rig.blend`.
**Patch single frames:** delete those `f_####.png` in `_temp/dragon/full3`, fix, run sup3.py again, then post3.py.

**Lessons:**
- AgX Medium High Contrast turns hot red emission pink: total emission ≤ ~1.5, push green up as it gets hotter (g .10 → .45).
- Flame/blast lights need `volume_factor` ~.06, otherwise smoke looks like cream balloons.
- Contour rings in EEVEE smoke = too few volumetric samples (64 → 256 fixed it).
- A live Subsurf on a skinned creature costs ~30 s/frame: apply subdivision to the rest mesh.
- An armature modifier alone ignores the armature object's location: parent skins to the rig.
- Shadow maps at 1 mm were 80% of frame time; 4–12 mm looks the same.
- Subsurface on custom materials rendered magenta here (it worked on the splinter reel: test first).
- Loading two heavy blends together used 14 GB and ran out of memory: use lean files.
- Long renders always need a supervisor with crash/hang restart (an unsupervised one hung for an hour).
- Windows: a script using multiprocessing Pool must not read sys.argv at import time after changing it (endless crash loop).
- Job scripts sharing one namespace: don't reuse short module-level names (Q, M, V, R…).
- Many Sketchfab CC-BY creatures are game rips: check tags and face counts.

Final renders must be full resolution: [[feedback-full-resolution-only]].
