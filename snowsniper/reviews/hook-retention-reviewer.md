# Hook & retention reviewer: snowsniper Gate 2 (preview v2)
Score: 6/10 vs studio benchmark. The story engine is excellent: a problem-fix chain, the enemy-scope motif, a real record and a seamless loop. But four key verbs ("enemy sniper", "blasts", "fire first", "shatters") don't land as picture events, and the hook shows no danger until 2.9 s.

Evidence: the sheets in `reviews/evidence/`, plus my zoom strips in `reviews/hook_retention/` (z_hook, z_blast, z_fire, z_bullet, z_proof_lower, z_scale, z_mouth). Motion and luma come from frames.csv. Camera vectors and glint positions come from overlay_state.json. "Measured" means a number from those files; "taste" is my judgement at phone-tile size.

## Blockers
- **[f77-f90 | S03] The camera flips through 180° twice, and "enemy sniper" (f78/f83) lands on blank snow.**
  - Measured: cam_fwd goes from +Y (toward the enemy) at f77, to -Y (back at you) at f78, to straight down (z -0.96) at f80, and back to +Y at f82.
  - So f79-82 are four frames of empty white snow. f83-84 are a wide of the tree line and f85-86 a dark tree wall. Then at f86-90 the camera yaws another ~180° in 4 frames.
  - At 30 fps this reads as three glitch cuts. It is the exact moment the premise ("an ENEMY SNIPER") should land. The enemy first reads at f87, as a grey lump seen from behind; his scope is a few px at f97.
  - This is where a confused viewer swipes, at 2.6-3.0 s, inside the 80 % stayed gate.
  - Fix in S03:
    - Lock the aim on the enemy position (≈ x -8, y 247) for the whole dash f77-86 (slerp from the cloud to the enemy over f77-79 only). No downward or backward aim; keep fwd.z above -0.25.
    - Raise the path to 1.5-2 m so the tree line stays in the top third.
    - Land on his shape by "sniper" (f83), not f87.
    - Make the swing to over-the-shoulder 8 f (f86-94), not 4 f. End it three-quarter-rear from his right so the PU scope tube and his cheek on the stock read: scope about 12 % of frame width.

## Major
- **[f1 | S01] Frame 1 shows no danger and no action.**
  - Measured: hero (hood + face) ≈ 70 % of the width, so size is good. Motion is 0 on f1-2 and averages 2.3 over f16-30 (a slow push).
  - Taste: frost on the lashes is strange and on the body, which is good. But the planned "last wisp of breath fading off the lips" is not in the frame.
  - The danger exists only in the words. Our analytics rule says frame 1 = something on your body *already happening* + danger. "Minus forty" is cold, not lethal.
  - Fix in S01:
    - Start with a gold breath wisp already leaving the lips at f1 (the same breath volume as S02 at 30 % density, drifting off frame-left by f20).
    - Make the frost race from bare lashes on f1 to full crust on f16, so that change is the event on "forty". Right now the frost is already there on f1, so nothing races.
    - Bring the "-40 °C" pop in from f2 ("Minus"), building, and slamming on f16.
- **[f17-f44 | S01] 0.9 s with nothing new.**
  - The face holds while the -40 sits there. Measured: average motion 2.3 over f16-30 and 6.1 over f31-45. The only change is the caption "Breathe" at f37.
  - Our hook rule is something new about every 0.5 s.
  - Fix:
    - Start the lip-part at f37 on "Breathe", not f40.
    - Add a micro shiver plus an ice-tick frost crawl on the hood fur at f28.
    - Start the S02 pull-back 6 f earlier (f40), so the reveal is already moving when "out" lands at f54.
- **[f49-f76 | S02] The breath cloud doesn't read as the hero giveaway, and the f70 glint plant is invisible.**
  - Taste: the cloud is a grey-white blob on a white suit and white snow, not the planned "brightest, gold" cloud.
  - Measured: GLINT_E glow is 14·sin(π·lin(68,75)), but its screen position is off-frame for f69-73 (x -4330 → -319). It enters the frame only at f74-75 (glow 6 → 0), in the top 30 %, while the camera looks down at snow. The tree line isn't even in frame at f69-73.
  - So the "that flash in the trees?" twist at f574 has no setup. Viewers can't feel "it was there all along".
  - Fix in S02:
    - Raise the gold emission in the breath (or rim it with the 3000 K sun from behind) so its core is ≥ 25 luma brighter than the suit behind it.
    - Re-time the glint to the frames where the tree line is actually in frame (f74-78, or hold a beat at f75-77), at full glow.
    - Draw it as the same 4-point star as the S11 flare, ~4 % of frame width, below the -40 label.
- **[f246-f291 | S07] "blasts" has no blast.**
  - Measured: there is no visible plume f246-260. A faint haze rises at the right frame edge from f261, white on a white-pink sky at about the same luma.
  - The crane drifts off Simo (he leaves the frame by f267), so 1.5 s of the shot is the rifle plus empty sky. Average motion is 2-4 over f226-285, which is slow.
  - The same plume reads instantly in the S08 scope view because it sits on dark trees. This is the second problem of the story; if it doesn't read, the water fix (S09) has no reason.
  - Fix in S07:
    - Start the plume within 2 f of f246, 30-40 % of frame height, from the snow under the muzzle.
    - Frame it against a dark background: either swing the crane 20-30° so the far spruce wall sits behind the plume, or drop the camera so the plume crosses the tree line.
    - Keep Simo's hood in frame through f291 (use keep_in).
- **[f372-f394 | S10] The proof shot freezes.**
  - Measured: muzzle flash at f377, then motion 0.0 for f382-394.
  - The peach dashed "ghost plume" is a 1-px line at the upper right, invisible at tile size. Sound off, this reads as nothing happening: no caption, no change.
  - Fix:
    - Draw the ghost of the S07 plume as a thick dashed peach outline (4-6 px at 1080, 70 % opacity) on f377, fading by f392.
    - Add a few sun-sparkle ice crystals.
    - Add a 3-5 % push-in across f372-394 so the frame never stops.
- **[f505-f534 | S13] Dead sight picture.**
  - Measured: motion is 0.0-0.1 for f515-534 (0.65 s). It sits on "sights" and the pause before "Head lower".
  - Taste: the rear notch is a big out-of-focus dark double blob, and the pale-blue eye-to-post arrow is a hairline that is invisible at tile size.
  - Fix:
    - Keep a slow 2-3 % drift and breathing sway on the sight picture.
    - Thicken the pale-blue arrow to 5-6 px at 1080.
    - Rack focus from the notch to the post across f506-514, so the "click" is a visible change.
- **[f565-f600 | S15] The callback glint is too small.**
  - Measured: the glint on "flash" (f574) is about 3 px in the 270-px preview, ≈ 1 % of frame width. The peach circle doesn't arrive until f589.
  - Fix:
    - Use the S11 star-burst shape at ~5 % width on f574, so the viewer's eye rhymes it with "your scope flashes".
    - Start the peach circle on f576, not f587.
- **[f653-f690 | S17] "You fire first" has no visible result.**
  - The glint sits behind the post tip (camera on the glint-post line), so the post never visibly lands *on* a target.
  - Muzzle flash on f671 is good. After it, measured motion is 0.0 for f679-690 (0.4 s). The planned "glint goes out, snow drops off a branch" is sub-pixel behind f/5.6 blur.
  - This is the turn of the whole reel.
  - Fix:
    - Make the glint a ~4 % star sitting just above the post from f655 (so the post visibly settles under it).
    - On f671, kill the star.
    - Over f675-690, rack focus from the post to the tree line, so a clump of snow sliding off the branch reads (≥ 3 % of width). This also removes the freeze.
- **[f727-f778 | S18] The scale beat has night black-outs and flies through a tree.**
  - Measured: luma drops to 26-45 over f729-740 and to 41 over f768-776. The crane passes through a spruce crown at f735-741 (dark needle mush on "over").
  - The counter shows "60" when the VO says "five hundred" (f744/745), and only reaches 500+ at f763.
  - Two dark voids plus geometry in the lens break our bright-world and no-blend-through-geometry rules.
  - Fix:
    - Keep the sun sweep, but clamp the night dips to dusk (luma ≥ 90).
    - Lift the crane path ≥ 8 m above the canopy at f730-745.
    - Re-time the roll so the counter reads 500 at f748 (start the roll at f730).
- **[f793-f853 | S19] The survival twist is a static re-run.**
  - Measured: motion < 1 for f803-832 (1.0 s) on "exploding bullet". This is the third use of the S07/S10 side-profile composition.
  - The bullet is not visible at tile size.
  - "shatters" (f833) gets a 2-frame full-screen particle flash. After that, a small puff sits at the muzzle end (frame right), not beside the hood.
  - This is the second-biggest emotional beat, and it currently plays as nothing happening, then a glitch.
  - Fix in S19:
    - Change the angle to a three-quarter rear on the other side of the hood, so the frame is visibly new.
    - Add a slow push from 50 to 65 mm across f793-833.
    - Draw a bullet streak in profile crossing ≥ 60 % of the width over f806-831, in slow motion.
    - Make the burst 6-8 f long, 35-40 % of the frame, centred beside the hood (not at the muzzle). Then the knock and white-out on "jaw".
- **[f949-f996 | S21] The famous-name reveal is static and faceless.**
  - Measured: motion 1.2-2.0 for f952-996 (1.5 s).
  - Taste: "SIMO HÄYHÄ" lands over a high wide of a tiny white figure from behind. The strongest image of the reel (his frosted face) is saved for after the name.
  - Fix:
    - Keep S21's descend moving through f990 (ease-out ending at f985, not f950).
    - Bring S22's push in earlier, so the hood turns toward the camera on "Häyhä" (f973) and the face is half revealed under "DEADLIEST SNIPER".

## Minor
- **[f137-f160 | S05]** The mitten scoop reads as white blobs on white snow. Fix: put the scoop where the shadow side of the mound is behind it, or rim the mitten with the gold sun.
- **[f179-f190 | S05]** The arm swings across and covers the face for ~0.3 s just after "snow". Fix: route the arm under the camera line.
- **[f199-f214 | S06] "No cloud" shows a round white hood under the crosshair.** Taste: at tile size it looks like the small early cloud of S04 (f105-115). Fix: make the S04 cloud visibly gold and ≥ 3× the hood size by "aiming" (f107), so the hood-only frame in S06 reads as "gone".
- **[f115-f136 | S04]** The scope holds still for 0.7 s (motion ~1.4). Fix: add a 1-2 px breathing sway plus a slow 3 % zoom creep so the lock feels alive.
- **[f535-f560 | S14]** On a phone the real head barely moves; the ghost slides up and to the right instead of staying above. Fix: start the real head at the ghost's height on f535 and drop it on f544, leaving the ghost behind. Make the yellow dashed drop line 4-5 px.
- **[f643-f652 | S16]** The reflection in the scope glass is a dark blue blur. Fix: brighten the reflected clearing (or cut the push at f640 and jump to the white flash).
- **[f862-f880 | S20]** The lamp-in-black POV (luma 22-58) is abstract. Fix: show eyelid edges (two dark arcs opening) on f871-876, so "wake" reads as eyes opening and not as a light.
- **[f16-f36]** The number shows twice: the yellow "-40 °C" pop plus a red "40°" caption. Fix: blank the caption while the pop is on screen, or caption it "-40°".

## Drop-off predictions
1. **0-1.5 s (f1-45):** a calm, static frosted face with no visible threat. This is the swipe gate; the risk is a stayed % in the mid-70s instead of ≥ 80 %.
2. **2.6-3.5 s (f77-104):** blank-snow flips and a grey back on "enemy sniper". Viewers who stayed for the face lose the premise.
3. **7.5-10 s (f230-290):** "blasts the snow into a white puff" over an empty sky with a faint haze. This is the first mid-video sag.
   - A smaller dip is likely at **26.8-28.4 s (f803-853)**: the static bullet beat.

## Sound-off and loop (check results)
- **Sound off:** the single-word captions plus the stat pops carry the story. The gaps are S07, S10, S17 and S19, where the picture event is missing (fixes above).
- **Loop:** the seam is measured at 1.22. The narrative ("…deadliest sniper in history. / Minus forty.") flows. No change needed.

## Keep
- The enemy-scope motif snapping onto each giveaway, and the one-time iron-sight POV for the turn. The S08 plume in the scope and the S11 star flare are the reel's best images.
- The problem-fix chain with a stat pop every 4-6 s, the calendar flip landing on "ends" (f913), and the seamless loop back onto the frosted face.
