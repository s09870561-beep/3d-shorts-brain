# Backyard Bunker: Reel Script v1

**Title:** How a Backyard Hole Becomes a Bunker
**Format:** 1080×1920, 30 fps render (60 fps delivery optional), 70.0 s total. Voice-over 0.0–68.4 s, then a 1.5 s tail.

**Targets, measured from the reference videos** (`reference/MEASUREMENTS.md`):

| Item | Target |
|---|---|
| Words | 266 (reference: 268 / 278) |
| Speaking rate | 3.9–4.0 words/s |
| Clauses | 29, about 2.1–2.4 s each |
| Gaps between words | ≤ 0.25 s, with at most 11 gaps longer than that |
| Hard cuts | 0, one continuous camera. One in-camera transition at most (the fly-through in beat 10). |
| Camera moves | about 35–38 in total, 5 per 10 s, mean 1.5–1.9 s each. Camera moving 80–95% of the time; holds ≤ 2.2 s. |
| Move mix | push-in about 45% of the time, pull-out about 25%, pan/truck about 10%, orbit/roll about 10%, holds about 10% |
| Brightness (luma, 0–255) | mean 65–73; 5th percentile 17–39; 95th percentile 117–136; in-frame std 26–41 |
| Saturation | 46–51% |
| Loudness | voice-over −16 LUFS, final mix −15.5 LUFS integrated, loudness range ≤ 2 LU, no silence below −40 dB |

---

## Voice-over (clean read)

```
If you dig a hole in your backyard to hide from a disaster,
you have a shelter.
But the dirt walls start to crumble on top of you.
So you pour thick concrete walls and a roof,
with an entrance that turns a corner.
This is a bunker shell.
But rainwater soaks through the soil and floods the floor.
So you wrap it in a waterproof sheet
and lay a gravel pipe around the base that carries the water away.
This is a French drain.
But with the hatch shut, the air turns stale and you start to feel dizzy.
So you run a pipe up to the surface and add a hand-cranked fan.
This is an air vent.
But the fan also sucks in dust and smoke from outside.
So you add a filter that cleans the air before you breathe it.
But you can't go outside for water.
So you bury a big tank next to the bunker and add a hand pump.
This is a water cistern.
But down there it is pitch black.
So you hide a solar panel in the bushes and run a cable down to a battery.
But radiation can still pass through the roof.
So you pile one meter of soil on top.
That one meter blocks almost all of it.
And that crooked entrance is not a mistake.
Radiation travels in straight lines,
so the corner stops it before it reaches you.
Add bunk beds, a shelf of canned beans,
and a dog who has already claimed the bottom bunk.
Congratulations, you have built a backyard bunker.
```

---

## Beat sheet

Times are estimates at 4.0 words/s. Re-time against the recorded voice-over with Whisper word timestamps.

- **Build event:** lands on the **bold** word.
- **Camera speeds:** push-in / pull-out in % image scale per second, pan in % of frame width per second, orbit in degrees per second.
- **Highlight:** a peach outline (#F5B88A) draws on over 0.4 s on "This is a…".
- **Arrows:** white 3D flow arrows; pale blue (#BFE3FF) for water and cold air.

| # | Time (s) | Voice-over | Build event | Camera | Light / colour | FX / graphics / SFX |
|---|---|---|---|---|---|---|
| 1 | 0.00–4.30 | If you dig a hole in your backyard… you have a shelter. | Lawn opens and the hole extrudes downward on **dig**; dirt pile appears beside it. | Frame 1 already moving: push-in 8%/s toward the cutaway, then tilt down 10%H/s following the hole. | Warm afternoon sun, sun elevation 40–50°, soft shadows; garden-green grass; luma about 80. | Shovel thuds ×3, birds plus suburban ambience bed. |
| 2 | 4.35–7.10 | But the dirt walls start to **crumble** on top of you. | Soil chunks slough off the cut walls into the hole. | Short push-in 15%/s plus orbit 10°/s. | Same light. | Dirt-slide SFX, dust puff particles. |
| 3 | 7.15–12.50 | So you pour thick **concrete** walls and a roof, with an **entrance** that turns a corner. This is a bunker shell. | Concrete walls rise from the floor (0.8 s), roof slab drops in, then an L-shaped stair entrance extrudes. Outline traces the shell on "This is". | Pull-out 20%/s to reveal the whole cutaway, then hold 1.0 s. | Concrete is grey #9A9A95 against red-brown soil. | Pour slosh, slab thump. |
| 4 | 12.55–15.05 | But rainwater **soaks** through the soil and floods the floor. | Rain starts; soil darkens from top down (wet roughness); water pools on the bunker floor. | Push-in 12%/s on the floor. | Sky goes overcast and the exposure drops to luma about 60; cooler, R−B down about 15. | Rain bed, drip plinks; pale-blue arrows heading down through the soil. |
| 5 | 15.10–21.70 | So you wrap it in a waterproof **sheet** and lay a gravel **pipe**… This is a French drain. | Black membrane wraps the shell (0.6 s); gravel trench with a perforated pipe snakes around the base; floor water drains away. Outline traces the drain. | Orbit 15°/s around the corner of the shell, then pan right 20%W/s following the pipe. | Rain eases; light returns to luma about 75. | Pale-blue arrows flow into the pipe and away. |
| 6 | 21.75–25.50 | But with the hatch shut, the air turns **stale**… feel dizzy. | Hatch slams; the interior haze turns murky green-grey. | Slow push-in 6%/s toward the character inside, plus a 3° dutch roll. | Interior dim; luma about 50. | Hatch clang, muffled heartbeat. |
| 7 | 25.55–30.35 | So you run a **pipe** up to the surface and add a hand-cranked **fan**. This is an air vent. | Vent pipe extrudes up through the soil to a mushroom cap; fan housing pops in (scale 0→1, 0.3 s). Outline traces it. | Tilt up 15%H/s following the pipe to the surface, then pull-out 15%/s. | — | White arrows flow down the pipe; crank ratchet SFX. |
| 8 | 30.40–36.45 | But the fan also sucks in **dust** and smoke… So you add a **filter**… | Brown dust particles follow the arrows into the room, then a filter canister snaps onto the pipe and the arrows past it turn clean white. | Push-in 25%/s on the filter, then hold 0.8 s. | — | Whoosh, filter click. |
| 9 | 36.50–43.35 | But you can't go outside for **water**. So you bury a big **tank**… hand **pump**. This is a water cistern. | Tank drops in beside the bunker (downloaded asset) and fills with water (rising level); hand pump appears on the interior wall. Outline traces the tank. | Pull-out 18%/s, then pan left 25%W/s to the tank, then push-in 10%/s to the pump. | — | Water glug, pump squeak ×2. |
| 10 | 43.40–49.45 | But down there it is **pitch black**. So you hide a solar **panel**… down to a **battery**. | All lights die. The solar panel appears in the bushes, the cable glows as it routes underground, and the battery LED then lamps turn on, light flooding the room. | **In-camera transition:** the camera flies down along the cable through the soil (push-in up to 150%/s, motion blur) and arrives inside as the lamps switch on. | Darkness beat: luma about 35 (5th percentile about 7). Lamp reveal: warm 2,700 K point lights, interior luma about 100, centre − edge about +50. | Power-down thunk, then electric hum and click-on. |
| 11 | 49.50–55.85 | But **radiation** can still pass through the roof. So you pile **one meter** of soil on top. That one meter blocks almost all of it. | Faint yellow wavy rays pass down through the roof slab. Soil layer piles onto the roof; a "1 m" dimension label with arrows pops in; rays stop at the soil. | Pull-out 20%/s to wide, then hold 1.2 s. | Back to daylight exterior; luma about 80. | Big stat text **"1 M"**, yellow, top-centre, scale-pop. Geiger crackle that fades out. |
| 12 | 55.90–62.00 | And that crooked entrance is not a **mistake**. Radiation travels in **straight lines**, so the **corner** stops it… | Straight white arrows shoot into the stairwell and stop at the turn. Outline traces the L-bend. | Orbit 12°/s down the stairwell, then push-in 20%/s into the corner. | — | Whoosh, then a hard stop thud. |
| 13 | 62.05–66.60 | Add bunk **beds**, a shelf of canned **beans**, and a **dog**… bottom bunk. | Bunks, shelf and cans pop in; dog (rigged, downloaded) jumps onto the bottom bunk and lies down. | Push-in 8%/s across the room, then a slight roll. | Warm interior. | Pop ×3, dog huff. |
| 14 | 66.65–70.00 | Congratulations, you have built a backyard bunker. | Final cutaway: lawn, hidden hatch, vent cap, solar panel; dusk sky. | Pull-out 25%/s up and back to a wide, then ease to a 1.5 s hold. | Dusk: sky blue #2B3A55 against warm lit interior; centre − edge about +25. | Music resolves; ambience tail 1.5 s. |

---

## Captions

- One word at a time, white, heavy rounded sans (Fredoka/Baloo), Title Case.
- Dark outline plus soft shadow, centred at 52% of frame height.
- Hard-swap on each word using the Whisper word timestamps.
- The only other text is "1 M" (beat 11).

## Assets to download (per CLAUDE.md)

Rigged adult and dog, water tank, hand pump, solar panel, bunk beds, canned food, shovel, garden shrubs, grass, fence.

Hand-build only these:
- soil cross-section
- concrete shell
- arrows and outlines
- "1 m" label
