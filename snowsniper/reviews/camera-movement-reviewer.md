# Camera movement reviewer: snowsniper Gate 2 (preview v2)
Score: 5/10 vs studio benchmark. The one-camera chain and the loop are strong. But the camera passes through geometry or turns blind four times (hook dash, S18 head, two spruce crowns), several moves land with a one-frame snap, and the impact shakes are too small to see.

Measured from `overlay_state.json` with shot-aware differences (scratch analysis; nothing in the production was touched):
- The camera moves on 75 % of frames, and the picture changes on 82.9 %.
- 26 moves, which is 7.4 per 10 s. Mean move 1.0 s, median 0.8 s.
- Contact sheets of every transition are in `snowsniper/reviews/camera/`.
- Units: %H/f is screen travel as a % of frame height per frame. %W/f is a % of frame width per frame.

## Blockers
- **[f77-f83 | S03] The hook's fly-through turns round and looks at the snow.**
  - Measured: from f77 to f78 the camera's forward vector turns 137° in one frame. Yaw goes 84° → -74°, so it looks back at Simo. On f80 the pitch is -73°, almost straight down.
  - The preview shows f79-f82 as 4 frames of blank snow, under "enemy", 2.6 s into the hook. The launch along the sight-line never reads.
  - Cause: line 417, `keep_in(pos, ..., hood, 13°)`, keeps clamping the view to Simo's hood after the camera has flown past it, so the hood is now behind the lens.
  - The same frames also get no motion blur: `blur_table.json` has K=1 and v=0 on f79-f81, because the point grid is behind the camera.
  - Fix: drop `keep_in` from S03. Start `t0` from S02's f76 forward direction (yaw 84°, pitch -11°, already toward the trees) and slerp to `E+(0,0,0.5)` over f77-f81. Keep pitch at -15° or above for the whole dash, so the tree line stays in frame from f78.
- **[f692-f697 | S18] The crane-up starts by flying backwards through Simo's head.**
  - Measured: the camera goes from y 0.40 (the eye) to y -0.49 in a straight line, at z 0.17-0.41.
  - f695 is a full frame of hood fabric (`_prev/post/f0695.png`). Blur K=1 on f694-f695.
  - It lands on "In under a hundred days", the scale beat.
  - Fix: use a spherical exit. Rise first: add `Vector((0,0,0.45*sin(pi*sm(lin(f,691,699)))))` and an x offset of -0.25 m over f691-f699. Or lift 0.30 m straight up over f691-f694 before pulling back. Ray-cast the path against SIMO meshes, with a 0.15 m clearance.

## Major
- **[f735-f742 | S18] and [f929-f936 | S21] The camera passes through the same backdrop spruce crown behind Simo.**
  - In S18 the camera is at x -4…-8, y -9…-22, z 8-23. In S21 it starts at `hi = tgt+(-7,-12,9)`.
  - The preview shows dark, needle-filled frames (`f0739.png`) right as the "500+" counter starts (f739), and again under the white flash into the name reveal.
  - Blur K=1 on f739-f740 and f934.
  - Fix: in b9 or b14, delete the 2-3 backdrop trees inside a 6 m corridor around both paths. Or swing S18 `dirv` and S21 `hi` about 25° toward +x, then ray-check them.
- **[f63-f76 | S02] The glint plant is never on screen.**
  - The crane passes over the head with yaw going -50° → +84° in 12 f. Peak rotation is 18.5°/f (555°/s) at f68. Speed goes 1.6 → 27.5 → 7.0 → 10.2 %H/f, a double hump from `keep_in` fighting the `aim` blend.
  - Pitch is -35° to -57°, so there is no horizon from f63 to f74.
  - GLINT_E fires f68-f75, but it projects off-frame on f69-f73 (x -4330 … -319 px). It shows only on f74, at (49, 225) px, inside the top 15 % UI band and at about 40 % strength. On f75 its strength is 0.
  - The S15 payoff ("that flash in the trees?") therefore has no visible setup. The f1 plant was already dropped.
  - Fix:
    - Replace `keep_in` with one slerp from cloud to tree line over f58-f74 (`ss`), with pitch at -35° or above.
    - Lower the top of the crane (`p_top`) from z 1.5 to 1.0 m.
    - Retime the glint to f73-f80, peaking f76, where it projects to about (280, 567) px, inside the safe zone. The S03 dash then launches straight at it.
- **[f95-f105 | S03→S04] The planned "dive into his eyepiece" isn't there. It is a hard cut.**
  - f95-f104 is a near-static over-the-shoulder shot (0.02 m/f creep). His scope is not visible in it, because the fur hat and shoulder block it. f105 cuts to a full scope ring, with picture motion 102.6.
  - The same hard cut enters S06 (f197), S08 (f292) and S12 (f448). S05 leaves the scope by zooming inside the ring, then the ring pops off on f140.
  - Fix:
    - In S03, f96-f104: frame his scope in the over-the-shoulder shot, then push along the scope axis from 0.85 m to 0.05 m behind the eyepiece. Use an ease-in so it accelerates into the eyepiece, lens 32 → 50.
    - In `post.py`: open each scope insert with a 4 f iris (ring radius 1.6R → 1.0R, `ss`). Close S05 with the reverse, so the ring grows out past the frame over f137-f141 instead of vanishing.
    - Apply this to all four inserts, so the device reads as one deliberate motif.
- **[f140 | S05] The reverse dash flies over a broken ground patch.** The lower 40 % of f140 is a flat blue rectangle: the ground mesh ends near y ≈ 180-195. Fix: extend GROUND detail under the sight-line corridor (y 150-200), or raise the dash arch from 1.6 m to 4 m there, so the frame bottom sees snow further off.
- **[f145-f147 | S05] The reverse dash lands with a 63° snap in one frame, and no settle.**
  - Measured: translation goes 15.9 → 2.8 → 0 m/f while rotation goes 6.8 → 63 → 1.9°/f.
  - Fix: the aim slerp does nothing while the camera is far away, so the turn bunches into the last frame. Add a waypoint 2.5 m behind `m_pos`, along `-(focus - m_pos)`, so the last 3 f approach along the final view axis. Land with `back_out(…, 1.3)` over f145-f149 and about a 2 cm overshoot.
- **[f212-f218 | S06→S07] The whip-pan reverses direction across the cut.**
  - Measured: S06 ends with the image sliding one way (az -6 → -10 %W/f, accelerating). S07 opens sliding the other way (az +86 → +47 → +33 %W/f).
  - The "whip blur matches into it" idea fails. It reads as a jolt.
  - Fix: flip the S07 swing sign (`tgt_ + Vector((0, +swing*2.0, 0))`), or phase-shift the S06 sine so the last sweep runs the same way. Also ramp S06 f211-f214 up to about 30 %W/f, so S07's first frame is only about 1.5x faster, not 8x.
- **[f197-f200 | S06] The search starts with the reticle centred on Simo's white hood, under "No cloud".**
  - `sweep(0) = 0` puts the crosshair right on him, which reads as "he's spotted". That contradicts the line.
  - Fix: start the sweep 0.9 m to the side, where the cloud was. Keep the reticle centre at least 0.4 m from the hood on every frame.
- **[f317-f371 | S09] The arc never frames the muzzle.**
  - All 55 frames show snow, the canteen and the wet patch from 0.6 m at 50 mm. Without the barrel tip, "pour water on *it*" has no referent: the viewer sees a puddle on nowhere. f317-f320 is plain snow texture straight after the scope cut.
  - Fix: set `look = c.lerp(muzzle_tip, 0.35)`, `rad` 0.62 → 0.85, lens 50 → 40. End the arc with the muzzle tip in the top third and the patch in the middle.
- **[f471-f479 | S13] The "lateral slide" runs at 150-180 %W/f.** The rifle and strap are unreadable for 8 f, and the final gets only 10 blur samples spread across 800-1000 px. Fix: start S13 near `side1` (the f481 rifle-side framing is good) and push 0.15 m over 10 f. Or keep the slide, but over 18 f at 35 mm, which keeps it under about 25 %W/f.
- **[f638-f654 | S16→S17] The push ends inside the enemy's objective, then two pure-white frames.**
  - `near = lensp + fwE*0.09` at 100 mm. f640-f652 is about 13 f of blurred blue glass with the peach ring on nothing (exact repeats f645-f651). The clearing reflection doesn't read.
  - f653-f654 are fully clipped white. S17 starts 9 cm in front of the objective, inside GLINT_E's 1.8-size glow at almost the same point. The white also steals the punch from the real muzzle flash at f670.
  - Fix: stop the S16 push at 0.25-0.30 m, so the objective ring and the rim of his hat stay in frame for the "That's the sniper" hold. Hide GLINT_E for f653-f655, or start the S17 whip 0.4 m out.
- **[f862-f868 | S19→S20] The "match on white" goes white → black.**
  - The white-in fades onto fully closed, near-black lids (luma 253 → 12 at f868). Then they open. The bright match is lost and the luma swing feels like a dropped frame.
  - Fix: render the closed lids as warm backlit skin (#B0705A, luma about 110-130), with whitein 1 → 0 over f862-f872, so it goes white → warm pink → ceiling.
- **[f233, f376, f833 | S07, S10, S19] The impact shakes can't be seen.**
  - `shake()` only translates the camera, by 4-6 mm at 1.6-2.2 m. Measured screen motion is 0.10-0.25 %H, about 2-5 px.
  - The gunshot on "shot", the proof shot and the "exploding bullet shatters" beat all play on a locked camera. f836-f852 is then 17 f of dead stillness.
  - Fix: add a rotational kick plus decay:
    - S07 and S10: 0.35° pitch and yaw peak, decaying over 6 f at about 12 Hz.
    - S19 f833: 1.2° peak over 8 f, plus a 2-frame lens punch 50 → 53 mm and back over 6 f.
    - S19 after f836: a 0.3 % push-in creep through f852, so the camera doesn't freeze before "jaw".
- **[f951-f989 | S21], [f452-f470 | S12], [f515-f534 | S13] These holds look frozen.**
  - Measured camera travel is under 0.05 %H/f, with picture motion 1.9 / 0.3 / 0.2.
  - S21 is 1.3 s under "You are Simo Häyhä", the last beat before the loop. The plan says hold 6 f in S12.
  - Fix:
    - S21: replace the 5 cm creep with a 0.4 m eased push and an 8° orbit over f950-f989. It can lead into S22's push, so the two read as one move.
    - S12: lens 1500 → 1750 over f451-f470.
    - S13: lens 55 → 62 over f514-f534.
- **[Final render | motion blur] The blur table will strobe on the fastest frames.**
  - Frames whose point grid is lost get K=1, so they render with no blur at all: f79-f81, f694-f695, f739-f740 and f934.
  - The frames with the largest screen travel (v 900-3000 px: f84-f87, f145, f473-f475, f655, f741, f798) are capped at K=10. That leaves 90-300 px between sub-frame samples, which shows as visible ghost copies.
  - Fix:
    - In `blur_table.py`, when fewer than 3 points are visible, fall back to `max(K[f-1], K[f+1])`.
    - Better: remove those moves with the fixes above.
    - For frames that keep v over 250 px, add a 2D vector blur along the measured flow in `post.py`, on top of the 10 samples.
- **[f1019-f1034 | S22] The loop push loses the face for about 15 f.** The aim stays 0.45 m ahead of the face until the orbit blend `w` ≈ 1, so the frame is rifle stock and snow, with the face cut off at the right edge. Fix: blend the aim offset with `(1-w)**2`, or `keep_in(face, 12°)` from f1010. That way the frosted face is the subject for the whole last second.

## Minor
- **[f86-f89 | S03]** The swing round the enemy peaks at 72°/f at 28 mm. He first reads on f89. Stretch the `back_out` from f86-f94 to f84-f96.
- **[f397-f447 | S11]** The orbit has a hitch at the f402 key, where speed drops 4.3 → 3.0 → 3.8 %H/f. It also stops dead at f436 and then makes a second small move over f438-f447, right after the flare. Fix: remove the f402 key, and make f436-f447 one continuous `eout` creep.
- **[f798-f801 | S19]** The dive lands with a 60° aim swing on f799. Position runs on `(1-u)**3` while the aim follows `u`, so they don't land together. Then it stops dead on f801. Fix: drive the aim from the same `(1-u)**3` curve, and add a 3 f settle with about 1 cm of overshoot.
- **[f197-f214 | S06]** The search is a pure sine, so it moves at robotic constant speed. Fix: add 3 f pauses at each end of the sweep: scan, check, scan.
- **[f292 | S08]** The first snap frame is a flat grey-white wash (the plume in front of the face). Fix: start the snap 0.3 m off the plume's edge, so f292 shows trees and snow.

## Keep
- Loop lock is exact: the f1053 camera equals f1 (location, forward vector, 85 mm), and the seam diff is 1.22. S22 slows to 0.37 %H/f, and S01 carries the same push-in direction.
- S15 → S16 → S17 → S18 is one unbroken camera, with a 0.00 m jump at every boundary. S07/S10 share an exact match framing. In S17 the eye follows the recoil (18-32 %H/f kick).
- Lens-zoom ride-back with the breath (S02, f37-f58), and the S20 whip to the calendar.
