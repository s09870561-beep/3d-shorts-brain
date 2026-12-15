---
name: feedback-vo-speed-limit
description: "Speeding up a TTS voice-over over ~1.10x sounds unnatural to the user; never lock a sped-up VO before they have heard the final file"
metadata:
  type: feedback
---

Meteor reel, 2026-12-13: the user liked the 1.15x pacing on a quick listen, but they called it robotic (rubberband phase vocoder). When I re-did it cleanly at 1.15x (varispeed +3% plus WSOLA) and locked it without them hearing it, they said the speed "not feel natural".

**Why:** a Shorts pacing target does not justify an unnatural voice. Cutting pauses is safe. Speeding up the words themselves is noticeable beyond about 1.10x, and raising the pitch makes it sound more hurried.

**How to apply:** tighten pauses first (tighten.py). Keep the tempo at or below about 1.07-1.10x, with varispeed at or below 2%, and never use rubberband. If the reel is still too long, cut words from the script rather than speeding up. Even when the user says "you pick", let them hear the exact file before locking ([[feedback-vo-pick-by-ear]]).
