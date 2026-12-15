# Dragon reel: shot table v4 (NOT approved yet)

Director's rewrite of v3. Timed to `dragon_vo_v2_LOCKED.wav`: 1191 frames, 30 fps, 39.7 s. Bracketed numbers are frames from `dragon_timestamps.json`.

**Idea:** the beetle has been sitting on the dragon's claw since frame 1. The dragon is the student, the beetle is the master.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| **S01** "You're a dragon... head explodes" | 1-128 | Dread | 35 | From claw height, slow push up at the head as it inhales. Beetle is a soft speck on the claw | Constant slow push; dead still 99-102 | Throat lights on "fire" (51). On "head" (87) light leaks between the scales, nostrils and eyes. Blast on "explodes" (103), 2-frame flash. Smoke where the head was, no gore |
| **S02** "Unless you copy one real animal" | 129-193 | Secret | 35 to 85 | Follow one broken horn as it falls to the claw | Lands 151, settles by 165, hold 180-193 | Horn bounces, spins, smokes. A tiny shape walks past its glowing tip on "animal" (172), silhouette only |
| **S03** "Never store fire. Store two liquids..." | 194-308 | Surgeon | 50 to 75 | Time rewinds and the camera rides the horn back up, then pushes into the chest | Rewind 194-212; push 236-266; hold 283-308 | Smoke sucked back, head whole but sooty. Belly fire dies on "fire" (216). Chest scales lift in a wave (220-240). White liquid on "two" (247), cyan on "liquids" (253). Two drops meet and flare on "touch" (293) |
| **S04** "Mix them in your mouth? Goodbye, face" | 309-385 | Comedy | 28 to 65 | Race up the neck with the liquids, out between the teeth, turn to face the dragon | Fast 309-340; dead still 343-362 | It clamps its jaw shut and tries to hold it in: throat bulges, light between the teeth, smoke from the nostrils on "Goodbye" (350). Pop on "face" (365). Soot-black face, two bright eyes, one blink (379) |
| **S05** "So you grow an armored chamber" | 386-458 | Pride | 50 | Sink through its smoke into the chest, quarter orbit | Eases out by 445, hold | Bone GROWS from the ribs and knits shut from "armored" (408). Last gap locks on "chest" (443), 2-frame overshoot, dust |
| **S06** "But the blast shoots backward" | 459-537 | Panic | 24 | Rise with the blast, then fall with it chasing us down | Reverses in 6 frames on "backward" (488); freezes at 521 | Blast on "blast" (466). Fire goes DOWN the frame towards the fuel. Stops a hand's width above it |
| **S07A** "So add one soft flap" | 538-594 | Held breath | 85 | Time frozen, slow drift past the hanging fire | Almost still | A thin wet membrane grows between fire and fuel (554-575), trembles on "flap" (580) |
| **S07B** "The explosion slams its own door shut" | 595-671 | Impact | 100 | Side macro, then push into the flap until it fills the frame | Push ends on 656; dark hold 660-671 | Time restarts (597). Pressure bends the flap from "slams" (614); seals on "shut" (656), ripple through the membrane |
| **S08A** "You're safe. For one second" | 672-735 | False calm | 100 | Match transition: the closed flap becomes a closed eyelid, which opens | Opens 672-684; still | Calm eye fills the frame. On "second" (710) an orange glow appears in its reflection; the pupil tightens |
| **S08B** "Then you cook from the inside" | 736-795 | Claustrophobia | 35 to 24 | Through the pupil into the chamber; walls crowd in | Slow, then faster | Walls go dull red to white from "cook" (757). Bone cracks, liquid boils at the edges on "inside" (772) |
| **S09** "So you pulse... cold fuel rushing in" | 796-943 | Engine starting | 75 to 50 | Locked side view: fuel at the bottom, flap in the middle, throat at the top; slow widen | One slow readable cycle on "pulse" (806-825); speeds up from "Hundreds" (826) | Bang, shut, open, fuel. By 870 the flap is a blur like a plucked string and the bangs merge into one steady hum and glow. White and cyan flood in on "cold" (883); walls cool. No strobe |
| **S10** "Now breathe. One perfect flame" | 944-1027 | Awe | 24 | **The only hard cut.** Wide, low; crane back and tilt up with the flame | Inhale 944-976; hold 1009-1027 | Mist, grass and ash lean towards its mouth. Total silence 967-976. On "One" (977) it fires straight UP: a thin, steady line with bright shock diamonds. On "flame" (1009) it punches a hole in the clouds and sunlight falls through |
| **S11** "And that animal? A beetle..." | 1028-1119 | Punchline set-up | 24 to 100 | One ember falls the full height of the frame; fall with it to the claw | Fast 1028-1057; soft landing on "beetle" (1064) | The ember lights the beetle, sharp at last. We see it stands on the dragon's claw. On "fingernail" (1093) the ember shines through its shell: the same chamber, the same flap |
| **S12** "It fires boiling chemicals, from its butt" | 1120-1191 | Deadpan | 100 to 35 | Still; then pull back inside the steam onto the opening push | Still 1120-1174; frame 1191 = frame 1 in position, rotation, lens AND speed | The dragon lowers its head to look; its shadow covers the light and a huge soft eye fills the background. Beetle turns its back (1134-1165). Steam, never flame, on "butt" (1175). The dragon jerks back and gasps, and that gasp is the inhale in frame 1 |

## Rules across the reel
- **Up is good, down is danger.** Fuel low, chamber middle, mouth high, in every inside shot.
- **Failure is round, success is a line.** Every failed blast is a messy ball; the last flame is one straight line.
- **Fuel is white and cyan. Fire is orange.** Nothing else is saturated.
- **One sunrise.** Misty dawn until the flame opens the clouds. The dragon's own shadow brings the dark back for the loop.
- **Soot stays** on the dragon after each failure.
- **Captions near 70 % height**, so they never cover the flap (project default is 52 %).

## Dragon look work (from the stills in `_temp/dragon_review/sheet.png`)
Brighter skin with colour variation, sharp scale detail, smooth outline, blue spike tips to bone, rebuilt larger eyes with wet cornea, tongue and mouth interior, wings kept clear of the chest in inside shots.

## Build order after approval
1. Look work on the dragon head; test the beetle; test fire methods on this PC.
2. Four test frames: 98 (head about to blow), 656 (flap shut), 1009 (flame), 1165 (beetle and eye). If the head fails in close-up, replace the dragon before animating.
3. Moving preview with voice of S01-S02 and S10 only.
4. Then the rest.

Cast, credits and rejected models: see `SHOT_TABLE_v3.md`.
