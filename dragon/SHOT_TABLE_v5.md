# Dragon reel: shot table v5 (NOT approved yet)

Replaces v4. New rigged dragon, same locked voice (`dragon_vo_v2_LOCKED.wav`, 1191 frames, 30 fps, 39.7 s). Numbers in brackets are frames from `dragon_timestamps.json`.

**Idea:** the dragon hovers at dawn and learns to breathe fire by failing. Its body is on screen in every inside shot, so we always know whose chest we are in. One camera, no hard cuts.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| **S01** "You're a dragon... your head explodes" | 1-128 | Dread | 50 | Slow push at the dragon's face as it hovers and glares at us | Constant push; dead still 97-102 | Chest already glowing in frame 1. Cracks climb the neck from "fire" (51). Jaw is forced open and light pours out on "head" (87). Blast on "explodes" (103): 2-frame flash, hard shake, smoke ball where the head was, no gore |
| **S02** "Unless you copy one real animal" | 129-193 | Secret | 50 to 85 | Drop out of the smoke with one falling ember, down to the dragon's claw | Falls 129-158, soft landing 165, hold to 193 | The ember lands and glows. On "animal" (172) something tiny walks in front of it: a black outline only |
| **S03** "Never store fire. Store two liquids..." | 194-308 | Surgeon | 85 to 47 | Time runs backward: rise with the ember to the chest, push in as it opens | Rise 194-214; push 236-266; hold 283-308 | Smoke sucks back in, head is whole again. Belly fire goes out on "fire" (216). Chest opens 220-244. White sac fills on "two" (247), cyan on "liquids" (253). One drop of each meets and flares on "touch" (293) |
| **S04** "But mix them in your mouth? Goodbye, face" | 309-385 | Comedy | 47 to 60 | Follow both liquids up the neck to the face | Fast 309-338; dead still 343-385 | Jaw clamps shut on "mouth" (330). Light leaks between the teeth, smoke from the nostrils on "Goodbye" (350). Pop on "face" (363). Soot-black face; the eyes go out, then switch back on (379) |
| **S05** "So you grow an armored chamber" | 386-458 | Pride | 60 to 50 | Sink from the sooty face into the open chest, short arc round it | Eases out by 440, hold | Bone grows inward from the ribs from "armored" (408); last gap locks on "chest" (440) with a 2-frame overshoot and dust |
| **S06** "But the blast shoots backward, into your fuel" | 459-537 | Panic | 35 | Jump back with the blast, then dive ahead of the fire towards the fuel | Reverses in 6 frames on "backward" (486); everything freezes at 518 | Blast on "blast" (465), dragon's whole body jolts. Fire chases us DOWN both pipes and freezes a hand's width above the fuel |
| **S07** "So add one soft flap... slams its own door shut" | 538-671 | Held breath, then impact | 95 | Slow drift past the frozen fire, then push into the flap | Drift 538-596; push lands on 651; hold 656-671 | Fire slides back up. The flap grows from its hinge (555-575) and trembles on "flap" (575). Time restarts (597). Pressure bends it from "slams" (614) and it seals both pipes on "shut" (651): ripple, shake, silence |
| **S08** "You're safe. For one second. Then you cook" | 672-795 | False calm, then horror | 95 to 47 | Pull back out of the chest until we see the whole dragon | Pull 672-704; still 704-735; slow push 736-795 | It relaxes, a small smoke puff from the nose. On "second" (711) it looks down at its own chest. From "cook" (755) glowing cracks spread from chest to neck to face, eyes widen, wings stutter |
| **S09** "So you pulse. Hundreds of explosions..." | 796-943 | Engine starting | 47 to 75 to 50 | Push to the engine, hold, then widen to engine and head together | Push 796-806; locked 806-882; slow widen to 943 | One slow readable cycle on "pulse" (807): bang, shut, open, fuel. Speeds up from "Hundreds" (826) until the flap blurs and the bangs become one steady hum. Cold fuel floods in on "cold" (883) and the cracks on the body go dark. Glow rises and falls smoothly, no strobe |
| **S10** "Now breathe. One perfect flame" | 944-1027 | Awe | 50 to 24 | Fly up the throat, over the tongue, out between the teeth, then swing round to a low wide | Throat 944-968; out 969-976; swing lands 992; hold 1009-1027 | Chest closes, wings spread, all sound drops out 969-976. On "One" (977) it fires: a straight, steady flame, not a messy ball. On "flame" (1006) it punches a hole in the clouds and sunlight falls through |
| **S11** "And that animal? A beetle..." | 1028-1119 | Punchline set-up | 24 to 80 | One ember leaves the flame; fall with it to the claw, the same fall as S02 | Fast 1028-1056; soft landing on "beetle" (1060) | This time the ember lights the beetle fully. Push to its shell on "fingernail" (1093); the shell glows from inside and shows the same chamber and flap |
| **S12** "It fires boiling chemicals, from its butt" | 1120-1191 | Deadpan | 80 to 50 | Still; then back away through the steam onto the opening shot | Still 1120-1173; pull-back 1174-1191; frame 1191 = frame 1 in position, rotation and lens | The dragon's huge eye moves in behind. Beetle turns its back (1134-1163). Steam jet, never flame, hits the eye on "butt" (1171). Pupil snaps thin. Steam fills the frame and clears on the glaring dragon of frame 1 |

## Rules across the reel
- Up is good, down is danger: fuel low, chamber middle, mouth high, in every inside shot.
- Failure is a round messy ball. Success is one straight line.
- Fuel is white and cyan. Fire is orange. Nothing else is saturated.
- The flap sits on the chamber side, so the blast pushes it shut.
- The two fuels have separate pipes and only touch inside the chamber (and in the S04 mouth gag).
- The beetle is an outline only until frame 1060.
- The dragon always moves: slow wingbeats, neck sway, tail.
- Captions near 70 % height, so they do not cover the engine (project default is 52 %).

## What is proven, what is not
- Proven in stills: dragon, open mouth, fire breath, chest engine, flap, beetle and eye (`previews/stills_v3`).
- Proven in pose tests: jaw, neck, head, wings, tail.
- Not tested yet: the head blast, the chamber growing, the cloud hole, the flight through the mouth, the beetle's see-through shell on the new materials.

## Build order after approval
1. Test the untested items above as single frames.
2. Half-resolution moving preview of the whole reel with voice. User reviews.
3. Full-resolution PNG sequence, then sound, captions, export.

## Measured render time (1080x1920, 24 samples, motion blur on)
Engine wide 57 s, flap close-up 35 s a frame. Outside shots estimated at 10-40 s from their 64-sample times. Whole reel: about 10-14 hours unattended.

## Credits needed in the post (CC-BY)
"Wyvern Fishing" by BenoitGagnier; "Violet Ground Beetle" by sir.noahmiller.
