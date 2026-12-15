# Dragon reel: shot table v3 (NOT approved yet)

v3 = v2 re-timed to the new voice-over. Same shots, same cast; only the frames changed.

Timed to `dragon_vo_v2_LOCKED.wav`: 1191 frames, 30 fps, 39.7 s. Numbers in brackets are frames from `dragon_timestamps.json` (word starts, or the loud part of the word for impacts).

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| **S01** "You're a dragon... head explodes" | 1-128 | Dread: too close to something huge | 35 | Low push towards the jaws as it inhales | Already moving at frame 1; stops dead at 99 | Throat glows on "fire" (51), overfills on "head" (87); blast on "-plodes" (103), 2-frame flash, hard shake; smoke clears on a sooty neck, no gore |
| **S02** "Unless you copy one real animal" | 129-193 | Secret: look closer | 100 | Hard cut to macro, slow slide through falling ash | Hold 180-193 | A tiny dark shape crosses the lens on "animal" (172), too blurred to name |
| **S03** "Never store fire. Store two liquids" | 194-308 | Surgeon | 50 to 75 | Dragon whole again; push through the opening chest | Opens 194-215; push 236-266; hold 283-308 | Belly fire snuffed on "fire" (216); blue sac fills on "two" (247), amber on "liquids" (253); two drops meet and flare on "touch" (293) |
| **S04** "Mix them in your mouth? Goodbye, face" | 309-385 | Comedy: we know before the dragon does | 28 to 65 | Ride the liquids up the neck, pop out facing the dragon | Fast rise 309-340; dead still 342-362 | Lids snap wide and both eyes roll down to its own glowing mouth on "Goodbye" (350), three-quarter view because the eyes sit on the sides of the head; fireball on "face" (365) |
| **S05** "So you grow an armored chamber" | 386-458 | Pride | 50 | Smoke wipe into the chest, quarter orbit | Ease out by 445, hold | Plates slam in from "armored" (408), last one locks on "chest" (443) with a 2-frame overshoot |
| **S06** "But the blast shoots backward" | 459-537 | Panic | 24 | Follow the blast forward, then get chased by it | Reverses in 6 frames on "backward" (488); fire stops one step from the sac at 521 | Blast on "blast" (466); daylight drains away; shake grows until the freeze |
| **S07A** "So add one soft flap" | 538-594 | Held breath | 85 | Time frozen, slow drift past the hanging fire | Almost still | Flap unfolds on "one soft" (554-565), wobbles on "flap" (580) |
| **S07B** "The explosion slams its own door shut" | 595-671 | Impact | 100 | Macro side view of the flap | Locked from 640; hold 660-671 | Time restarts (597); pressure bends the flap on "slams" (614); seals on "shut" (656); daylight returns |
| **S08A** "You're safe. For one second" | 672-735 | False calm | 65 | Cut outside, level and still | Full hold | Dragon relaxes, one slow blink; first orange glow between the ribs on "second" (710) |
| **S08B** "Then you cook from the inside" | 736-795 | Claustrophobia | 35 to 24 | Pull back inside the chamber as the walls close in | Slow, then faster | Walls go red to white from "cook" (757); heat spreads along the ribs on "inside" (772); haze |
| **S09** "So you pulse... cold fuel rushing in" | 796-943 | Engine starting | 75 to 50 | Side view of the whole system, slowly widening | One slow cycle 806-825 on "pulse", then faster and faster from "Hundreds" (826) | Blast, flap shut, flap open, fuel in; on "cold" (883) blue fuel floods through and the walls cool. Flashes stay small: no full-screen strobe |
| **S10** "Now breathe. One perfect flame" | 944-1027 | Awe | 24 | Cut wide and low, crane back as the fire passes overhead | Inhale 944-976; fire leaves on "One" (977); hold 1009-1027 | Widest, brightest shot in the reel; fire lights the whole valley, full length on "flame" (1009) |
| **S11** "And that animal? A beetle" | 1028-1119 | Punchline set-up | 24 to 100 | One ember falls from the flame; follow it down to a fingertip | Fast drop 1028-1057, soft landing on "beetle" (1064) | Same dark shape as S02, now sharp; cutaway shows the same chamber and flap on "fingernail" (1093) |
| **S12** "It fires boiling chemicals, from its butt" | 1120-1191 | Deadpan | 100 to 35 | Still; then steam covers the lens and hides the return to the start | Still 1121-1174; frame 1191 = frame 1 position, rotation and lens | Beetle turns its back on us (1134-1165); fires steam, never flame, on "butt" (1175); the steam becomes the dragon's breath in frame 1 |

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
2. Three test frames: 1 (hook), 656 (flap shut), 1009 (the flame).
3. Only then animate.
