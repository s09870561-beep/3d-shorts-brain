# Story & script reviewer: SNOW SNIPER, Gate 2 (preview v2)
Score: 6/10 vs studio benchmark. The script is strong: a clean problem-and-fix ladder, a twist that turns the hunter into the hunted, a real-name reveal and a seamless loop. But the picture fails to show the two biggest payoffs ("You fire first" and "an exploding bullet shatters your jaw"), and the planted glint that the twist relies on can't be seen.

Method: every finding was checked on the 270x480 `_prev/post` frames (montages are in `reviews/story/m_*.jpg`) against `snowsniper_timestamps.json`. The glint and static-hold numbers are measured from pixels and `frames.csv`. Everything else is taste and is marked as such.

## Blockers
- **[f793-861 | S19] The reversal reads as him firing again, not as him being hit.**
  - Evidence (measured on frames): the bullet is not visible in any frame from f806 to f831. The burst at f833 sits at the far right of the frame, at the rifle's muzzle end, about 0.6 m from the hood. It uses the same `MUZZLE_FLASH` object as his own shots (s_shots.py L1127). The hood and head do not react. The camera knock is held back until f853, and the white-out starts at f857.
  - Why it costs views: on a phone this looks exactly like S07 and S10 (Simo shooting). The emotional turn of the reel exists only in the VO.
  - Fix, in S19:
    1. Move `impact_point()` to about 0.2-0.3 m beside the hood at jaw height, between the hood and the camera side.
    2. Make the bullet 3x bigger and add a 0.4 m bright heat streak behind it. Add a peach outline pulse on it from f806 to f820. Nothing may hide it.
    3. Replace `MUZZLE_FLASH` with an ice-shard burst and dark crumbs, so it does not look like our own muzzle shot.
    4. On "shatters" (f833), snap the head and hood 4 frames away from the impact and move the camera knock (roll 8°, shake) from f853 to f833. Keep f853 for the start of the white-out.
    5. Taste, and it adds no new claim: a 2-frame flash in the far tree line at f795-799, so the viewer sees where the shot comes from.
    - It stays non-graphic: no face hit, no blood.
- **[f653-690 | S17] The climax "You fire first" shows no target and no result.**
  - Evidence (measured on frames):
    - f653 is one pure white frame.
    - From f657 to f669 the blurred rear-sight ears cover about 45 % of the frame, and the enemy glint is a 2-3 px dot hidden behind the post tip.
    - The shot at f671 is a star flash, after which the glint "goes out" at f679 (`g = 0`). That is invisible at any phone size.
    - f679-690 is a 12-frame freeze (`frames.csv` motion < 0.6).
  - Why it costs views: this is the payoff of the whole twist ladder, and the viewer has to take it on trust.
  - Fix, in S17:
    1. Hold the glint about 6 px (at preview size) above the post tip, a 6 o'clock hold, instead of 3 mm over it. Raise `glint` size from 1.8 to about 4.
    2. Lower the eye about 1.5 cm so the blurred rear ears sit in the bottom 30 % of the frame.
    3. After the shot, replace the frozen f674-690 with a 16-frame 100 mm tele of the S15 tree-line framing. The glint dies on f676, and snow slides off the branch above it.
    4. Drop the white frame at f653, or turn it into a 2-frame flash wipe.

## Major
- **[f1-76 | S01-S02] The glint planted for the twist is not there, so the S15 callback ("And that flash in the trees?") has nothing to call back to.**
  - Evidence (measured): S01 has no glint code at all. In S02, f64-78 never go above luma 224 anywhere in the frame, so the `GLINT_E` flicker at f68-75 is not visible. The only bright pixels in the hook are at f16 (241, 292), and that is a sparkle on the hood fur, not the trees.
  - Fix:
    1. S01: add one glint blink in the far trees, frame right just above the hood (f8-12).
    2. S02: raise the f68-75 glint to about glow 60 and size 4, placed where the tree line meets the snow, inside the middle 60 % of the frame.
    3. Check that each glint is at least 6 px and the brightest thing in its frame at full resolution.
- **[f601-652 | S16] "That's the sniper hunting you" never shows him hunting you.**
  - Evidence (measured on frames): the push into his objective glass reflects dark blue forest, not your clearing. f643-651 is a dark blue blur exactly on "you."
  - Fix (taste, strongest option): use f637-652 for the fourth enemy scope view. The round reticle slides across the clearing and settles just over your hood, which is now low behind the ice mound.
    - That makes the motif 4/4: his crosshair has finally found you, not a giveaway.
    - It also pays off "Head lower" (the reticle passes over you).
    - It sets up "You fire first" as a mirror cut into your iron sights.
- **[f61-86 | S02-S03] The hook goes unreadable for about 0.8 s right where viewers decide to stay.**
  - Evidence (frames):
    - f63-78: the camera sees the back of the hood, a featureless white egg (it reads as a snowman).
    - f79-82: blank snow and nothing else, on "enemy".
    - f83-86: a dark tree wall.
  - The breath cloud (f49-63) is grey-white on white snow, not the gold "brightest thing in frame" the plan calls for.
  - Fix:
    1. Keep the face or the three-quarter profile of the hood in frame through the crane (`keep_in` 13° → 8°, and don't go behind the head).
    2. Let the cloud fill f79-82 as a foreground wipe instead of bare snow.
    3. Warm the cloud with the sun-side light so it reads gold against the blue shadows.
- **[f233-291 | S07] "blasts the snow into a white puff" is not shown on "blasts".**
  - Evidence (measured on frames):
    - The muzzle sits at x ≈ 93 % of the frame width.
    - On "blasts" (f246) nothing has risen. A faint haze first shows at f263 on the right edge.
    - The crane-up then pushes the plume half out of frame.
  - This is the first new problem after a fix (rung 2 of the ladder), so it has to read as a problem.
  - Fix:
    1. Frame the muzzle at about 62 % width.
    2. Make the plume reach full height by f250 (higher `v0`, denser).
    3. Crane up with the plume and keep it centred. Make it the brightest shape in the frame by f246.
- **[f317-356 | S09] "So you pour water on it": the arm pouring is dark green-grey.**
  - Evidence (frames f321, f345, f349): the sleeve and glove are the enemy's colour; you wear white.
  - Why it matters: viewers will read it as the enemy, or a third person, pouring.
  - Fix:
    1. Give the canteen arm Simo's white suit sleeve and white mitten.
    2. Tilt the frame so the barrel tip shows at the top edge. Without it, the wet patch has no visible link to the muzzle, and the S10 before/after loses its "where".
- **[f145-196 | S05] The clever fix #1 ("fill your mouth with snow") doesn't read.**
  - Evidence (frames):
    - A white mitten carries white snow to a frosted face under a white hood.
    - f151-157 is a full-frame white mitten blob.
    - f179-187: the arm hides the face.
  - Why it costs views: this "oh, that's smart" beat is the one people will quote in comments.
  - Fix:
    1. Shoot it in profile, with the snow lump in cool shadow against the warm sunlit face.
    2. Give the lump a peach outline pulse on "snow" (f176).
    3. Hold the lump at the lips about 6 frames on "mouth" (f163) without the arm crossing the face.
    4. Optional: 6 frames at f190-196 of the lips exhaling with **no** vapour, our side of "No cloud."
- **[f372-394 | S10] The before/after proof is weak.**
  - Evidence (measured on frames):
    - The "before" plume (S07) was never clearly in this framing, so "nothing kicks up" has nothing to compare against.
    - f373-374 use a different camera (wider, trees on the left) before it snaps to the S07 match at f375.
    - f383-394 is a 12-frame freeze.
  - Fix:
    1. Fix the f373-374 camera so it matches S07 exactly.
    2. Show the dashed peach ghost of the plume brighter, at full plume height, f378-392 (today the f385-389 dashes are about 1 px).
    3. Add a slow push of about 3 % over f383-394.

## Minor
- **[f16-36] The caption drops the minus.** The caption shows "40°" in peach while the VO says "Minus forty", and muted, "40°" can read as hot. Make the caption "-40°".
- **[f453-470 S12, f517-534 S13] Two 18-frame dead holds (measured).** Add a reticle "breathing" drift of 1-2 px on S12, and a 2 % push or rack on the sights in S13.
- **[f721-781 | S18] The "100 days / 500+" beat goes dark twice.**
  - The night dips are f727-739 and f769-781.
  - On "over" (f739) the camera flies through a spruce: a muddy dark-green frame just before the counter.
  - The idea is good. Keep one night cycle, not two, and keep the camera above the treetops at f736-742.
- **[f928-1015 | S21] The reveal shows a tiny figure from behind; the face isn't seen until f1039.** Two cheap boosts to surprise and comments, with no VO change:
  1. On-screen line "THE WHITE DEATH" under the name card at f965. The nickname is widely sourced; add it to the fact table.
  2. The planned real 1940 photo for about 20 frames. Many Finnish wartime archive photos (SA-kuva) are published openly, but verify the licence of the exact photo first.
- **[f541-561 | S14] The "Head lower" drop is small.** The real head barely moves compared with the ghost. Make the drop bigger (about 1.5x) and add the dashed yellow line from the plan. The white sight-line arrow at f553 works.
- **[f397-447 | S11] The scoped rifle appears from nowhere.** We have seen your iron-sight rifle since f1, and "Your scope" has no setup. Show the scoped rifle lying beside you in the S02 wide (f55-63) for 1 s of plant.
- **[f475-480 | S13] Unreadable frames on "So":** the orange strap fills the frame, blurred. Start the slide 4 frames later or past the strap.
- **[f105-136 / f292-316 / f448-470] The scope inserts don't escalate.** All three are the same size and pace, so the ladder flattens. Each one should feel more lethal: about 1.2x more magnification each time, a shorter lock (8 → 5 → 3 frames), and a rising heartbeat or trigger creak.
- **[f862-927 | S20] "Shatters your jaw" never shows a consequence.** The wake-up is a lamp seen through eyelids, which is abstract. Add a 10-frame bandaged-jaw beat, a hand rising to the dressing on "wake", or a mirror or window reflection. It stays non-graphic and makes the hospital readable.
- **VO option for a NEXT version only (locked VO is unchanged):** pacing is fine overall, measured at 105 words in 34.7 s = 3.0 words/s. The densest stretch is "fogs in the cold and flashes in the sun. So you aim with" at 4.2 words/s, and the picture carries it. If a v2 VO is ever made, end on "They called you the White Death." It is more quotable and more comment-bait than "deadliest sniper in history".

## Keep
- The ladder logic and the enemy scope-view motif (breath → puff → flash → his flash). The f107-123 crosshair lock on the cloud is a real open loop.
- The calendar flip 8 → 13 with "13 MARCH 1940" on "ends" (f889-913), and the name card landing on "Simo" (f955).
- The loop: f1053 → f1 has a mean difference of 1.22 (seamless), and "...in history. / Minus forty." reads on.
