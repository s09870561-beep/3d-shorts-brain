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

**Second panel run (scope pv1, director 4/10, 2026-12-20). New rules:**
11. **Story graphics and a temp sound bed go INTO the Gate 2 preview** (clocks, tags, stat pops, captions + bed + key hits). Without them the panel can't judge the beats and every reviewer re-flags the gap.
12. **Prone/hand IK needs a pole or ground term;** check elbow height above terrain and fingertips on the far side of the wood before any preview.
13. **Never clone the hero mesh for the antagonist;** audit costume pieces carried over from earlier reels against the period.
14. **3D graphics must glow above the Fog Glow threshold and be screen-size clamped / hidden within ~15 m of the lens,** and leave the screen after their beat.
15. **Hook transitions:** view turn ≤ 8°/frame, set swaps only behind a full-frame dark lens, no dot-iris inside the swipe window.
16. **Every state that switches at a shot boundary is a hidden cut** (DOF, lens, sun, exposure, visibility): ramp it over 8-15 f; diff luma/sharpness frame to frame as well as the camera path.
17. **Macro focus goes on the payoff surface,** with the DoF computed (4 mm at 50 mm f/4 0.15 m).
18. **Pushed exposure desaturates in the AgX shoulder:** gate faces on saturation ≥ 0.30, not just luma.
19. **A story clock has no unit and no precise number** unless a source gives one.
20. **Dead-zone and path audits run before the render,** not after the panel.
See [[project-scope-reel]].
