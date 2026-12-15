# Dragon reel: shot table v2 (NOT approved yet)

v2 = v1 adjusted to the tested dragon model. Frames are unchanged.

Timed to `dragon_vo_LOCKED.wav`: 1137 frames, 30 fps, 37.9 s. Numbers in brackets are frames from `dragon_timestamps.json`.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| **S01** "You're a dragon... head explodes" | 1-111 | Dread: too close to something huge | 35 | Low push towards the jaws as it inhales | Already moving at frame 1; stops dead at 86 | Throat glows on "fire" (42), overfills on "head" (75); blast on "-plodes" (90), 2-frame flash, hard shake; smoke clears on a sooty neck, no gore |
| **S02** "Unless you copy one real animal" | 112-179 | Secret: look closer | 100 | Hard cut to macro, slow slide through falling ash | Hold 166-179 | A tiny dark shape crosses the lens on "animal" (158), too blurred to name |
| **S03** "Never store fire. Store two liquids" | 180-286 | Surgeon | 50 to 75 | Dragon whole again; push through the opening chest | Opens 180-198; push 217-245; hold 262-286 | Belly fire snuffed on "fire" (199); blue sac fills on "two" (226), amber on "liquids" (232); two drops meet and flare on "touch" (269) |
| **S04** "Mix them in your mouth? Goodbye, face" | 287-356 | Comedy: we know before the dragon does | 28 to 65 | Ride the liquids up the neck, pop out facing the dragon | Fast rise 287-316; dead still 318-337 | Lids snap wide and both eyes roll down to its own glowing mouth on "Goodbye" (325), three-quarter view because the eyes sit on the sides of the head; fireball on "face" (338) |
| **S05** "So you grow an armored chamber" | 357-429 | Pride | 50 | Smoke wipe into the chest, quarter orbit | Ease out by 412, hold | Plates slam in from "armored" (380), last one locks on "chest" (410) with a 2-frame overshoot |
| **S06** "But the blast shoots backward" | 430-504 | Panic | 24 | Follow the blast forward, then get chased by it | Reverses in 6 frames on "backward" (456); fire stops one step from the sac at 490 | Blast on "blast" (436); daylight drains away; shake grows until the freeze |
| **S07A** "So add one soft flap" | 505-559 | Held breath | 85 | Time frozen, slow drift past the hanging fire | Almost still | Flap unfolds on "one soft" (518-527), wobbles on "flap" (538) |
| **S07B** "The explosion slams its own door shut" | 560-628 | Impact | 100 | Macro side view of the flap | Locked from 600; hold 614-628 | Time restarts (562); pressure bends the flap (579); seals on "shut" (611); daylight returns |
| **S08A** "You're safe. For one second" | 629-690 | False calm | 65 | Cut outside, level and still | Full hold | Dragon relaxes, one slow blink; first orange glow between the ribs on "second" (668) |
| **S08B** "Then you cook from the inside" | 691-745 | Claustrophobia | 35 to 24 | Pull back inside the chamber as the walls close in | Slow, then faster | Walls go red to white from "cook" (708); heat spreads along the ribs on "inside" (723); haze |
| **S09** "So you pulse... cold fuel rushing in" | 746-889 | Engine starting | 75 to 50 | Side view of the whole system, slowly widening | One slow cycle 756-775, then faster and faster | Blast, flap shut, flap open, fuel in; on "cold" (830) blue fuel floods through and the walls cool. Flashes stay small: no full-screen strobe |
| **S10** "Now breathe. One perfect flame" | 890-973 | Awe | 24 | Cut wide and low, crane back as the fire passes overhead | Inhale 890-921; fire leaves on "One" (922); hold 950-973 | Widest, brightest shot in the reel; fire lights the whole valley, full length on "flame" (950) |
| **S11** "And that animal? A beetle" | 974-1059 | Punchline set-up | 24 to 100 | One ember falls from the flame; follow it down to a fingertip | Fast drop 974-1000, soft landing on "beetle" (1005) | Same dark shape as S02, now sharp; cutaway shows the same chamber and flap on "fingernail" (1034) |
| **S12** "It fires boiling chemicals, from its butt" | 1060-1137 | Deadpan | 100 to 35 | Still; then steam covers the lens and hides the return to the start | Still 1062-1117; frame 1137 = frame 1 position, rotation and lens | Beetle turns its back on us (1074-1108); fires steam, never flame, on "butt" (1118); the steam becomes the dragon's breath in frame 1 |

## Rules across the reel
- **Colour:** blue and amber are fuel, orange-white is fire. Nothing else uses those colours.
- **Light:** daylight means safe. It drains when a fix fails and returns when one works.
- **Three blasts, three scales:** head (S01), face (S04), chamber (S06). Each looks and sounds different.

## Cast
- **Dragon (tested 2026-12-07):** "European Dragon" by ReginaCachoa, Sketchfab 82f393a2e6c048ad80c171ce3b3a7b87, CC Attribution. 42k faces, 169 bones, clips Idle Stand, Idle Sit, Walk, Run, Fly. Jaw opens wide without tearing; eye, iris and eyelid bones present. Saved in `assets/dragon/`.
  - To fix: skin is too dark, blue spikes break the "blue = fuel" rule (recolour to bone), skin texture is soft in close-up (add scale detail), no tongue.
- **Beetle (not tested yet):** "Violet Ground Beetle" by sir.noahmiller, 242c16726ae84926958b1669e4d56835, CC Attribution, recoloured as a bombardier beetle. Backup: CC0 ground beetle scan 8fd4b595f9284ae3af8ed947c81f4b92.
- **Rejected:** both "Bombardier Beetle" models (tagged or matching the game Grounded), "Red Dragon" by GadgetHamster (D&D design), "dragon rigged" by empire2ofearth (looks like a re-upload of a non-commercial model).

## Hard cuts
Three, each on a story turn: S02 (secret), S08A (false calm), S10 (the flame). Everything else is one flowing move.

## Build order after approval
1. Fix the dragon's look; import and test the beetle.
2. Three test frames: 1 (hook), 611 (flap shut), 950 (the flame).
3. Only then animate.
