---
name: feedback-hook-needs-action
description: "The first 4 seconds must show an event, not a pose: user accepted the rest of the free-fall preview but rejected a static POV hook as unable to hook viewers by animation"
metadata:
  type: feedback
---

On 2026-12-14 the user said of free-fall preview v1: "all good but hook had problem, they cannot hook the viewers by animation". The v1 hook held one POV pose over a map for 3.4 s while the voice said "the ground hits you".

**Why:** the hook decides if viewers stay; danger that exists only in the words does not stop a scroll.

**How to apply:** for every hook, the picture must literally act out each phrase, something must already be happening on frame 1, show the person's face or body in danger, change the situation about once a second, and end on an unfinished moment (open loop) that the reel pays off later. Check this on a contact sheet of the first 120 frames before rendering the rest.

**Update 2026-12-18 (vest v1 -> v2, after the user said recent reels sit under 70 % stayed and asked to fix the first 5 s first):** the vest v1 hook "passed" my own gate but failed on these points, so check them on every hook strip:
- **The object must read in silhouette on frame 1.** A bullet filmed from behind shows its flat base and reads as a cork or pill. Film it side-on or three-quarter front, so the round copper nose points at the body. Make it big (about 25 % of the width) and keep the face or the body in the same frame.
- **Nothing static longer than about 1 s.** A 1.7 s macro of the stuck bullet under "bullet, and it can still" was dead air. Cut it, or turn it into a move.
- **Camera blends must never pass through geometry.** A straight lerp from a macro shot to a wide one went through the vest and gave a full grey blur exactly on "punch". Use a spherical path round the subject: pull straight back first, then orbit.
- **The key verb gets the picture event on its frame.** Make the change big: a dent that is already a sharp V cannot "punch". Start small (0.6 cm), then jump to 4 cm with overshoot and a camera kick on the word.
- **The hit must be visible.** Check that nothing (pouches, props) sits between the camera and the impact point. Move the prop if needed. Related: [[feedback-hook-needs-energy]] (voice), [[project-freefall-reel]].

**CORRECTION 2026-12-21 (measured, overrides the "change every second" reading above):** we over-applied this lesson. The hooks built after it (vest, Lucas, ingrown, free-fall) average 16.7-19.3 picture motion in the first 2 s (`reference/channel_analytics/hook_motion.py`), and all stalled at 69-78.6 % stayed. The three hits average 3.3-7.5 (stitches, splinter, sniper). **Action means the OBJECT acts (the bullet flies at you, the splinter snaps in, the wound rips), while the camera holds.** No whips, spins or motion-blur smears in the first 2 s. No diagram, cutaway or abstract macro world before ~3 s. One hero on a clean bright background, readable in every frame. Target: first-2-s average ≤ 8. Details: `reference/channel_analytics/NEXT6_2026-12-21.md`.
