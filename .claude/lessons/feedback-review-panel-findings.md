---
name: feedback-review-panel-findings
description: Generic rules from the first 15-agent review panel (snow sniper Gate 2, 2026-12-19) - FX readability gate, camera path lint, one FX per meaning, breathing characters, mix defaults, on-screen facts
metadata:
  type: feedback
---

The first full panel run (snow sniper preview v2, director score 5.5/10) found that the PLAN was strong but the PICTURE dropped the payoffs. The same mistakes will recur on every reel unless checked before the preview.

**Why:** 7 beats whose meaning lives in an effect were invisible (the same luma as their background, off-frame, or under the Shorts button column). The camera also flew through a head and two trees, and both characters were frozen mannequins. None of this showed up in my own contact-sheet checks.

**How to apply (before every preview render):**
1. **FX readability gate.** For each beat carried by an effect (breath, plume, glint, impact, flash), get its screen box from the state dump. On the 25 % check render, it must be:
   - in frame on its word;
   - inside the safe zone (not under the right ~15 % button column or the bottom ~20 %);
   - at least 25-40 luma away from the pixels behind it, warm against cool.
   - Dark backing (trees) beats extra emission.
2. **Camera path lint.**
   - Aim clamps (`keep_in`) must assert the subject is IN FRONT of the lens.
   - Ray-cast every path against characters and tree crowns with ≥ 0.15 m clearance.
   - Turns over 30°/frame only on designed whips; pitch ≥ -35° on dashes.
   - Sprite and glint cards hide within 5 m of the camera, or they white out the frame.
3. **One FX object per meaning.** Reusing the muzzle flash for "being hit" made the hit read as a shot.
4. **Characters breathe by default** (moving holds). Every hit gets an anticipation, a flinch and a settle. A second character needs his own silhouette and costume, not a recolour of the hero's.
5. **Enemy-POV inserts must hide the hero** (e.g. a berm visible only to the scope camera), or the "invisible" logic collapses.
6. **Time-lapse and night beats:** minimum luma 80, dusk ≥ 8 frames, no shadow edge crossing the hero faster than 6 frames (strobe and photosensitivity).
7. **No procedural cloth bump under ~1 cm period.** It aliases into moiré even at 1080.
8. **Mix defaults:**
   - hits at -1 to -5 dB re voice peak, the climax the loudest;
   - whoosh bus high-passed at 110 Hz plus a 14 dB voice carve;
   - a mid-band layer on every stat pop (timpani and sub are silent on phones);
   - hook +3 dB over the body;
   - nothing new on the first syllable.
9. **On-screen facts:**
   - stat cards must not double a disputed claim;
   - props must match the story's paradox (no scope beside the man who refused scopes);
   - check equipment dates.
10. **Sub-frame blur samples stay inside their shot,** and flash frames use a leading shutter. See [[project-snowsniper-reel]].

Run the panel (`.claude/review/README.md`) at Gate 2 and before upload. Related: [[feedback-hook-needs-action]], [[project-gate7-audio-captions]], [[feedback-readable-bright-world]].
