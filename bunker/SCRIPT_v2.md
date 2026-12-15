# Backyard Fallout Shelter: Reel Script v2

Replaces v1 (`SCRIPT.md`). In v1 the fixes were things you buy. In v2 every fix is a cheap, clever, real trick, based on low-tech fallout-shelter methods.

**Title:** How a Backyard Trench Becomes a Fallout Shelter

| Item | Value |
|---|---|
| Words | 270 |
| Clauses | 27 |
| Speech (estimated) | about 68.8 s at 4.0 words/s, plus a 1.5 s tail = 70.3 s |
| Hard cuts | 0 |
| Camera moves | about 5 per 10 s |

All other targets are as in `reference/MEASUREMENTS.md`.

## Voice-over

```
If you dig a trench in your backyard to survive a nuclear bomb,
you have a shelter.
But radioactive dust falls from the sky and lands right on you.
So you lay old doors across the top and pile one meter of dirt on them.
That one meter blocks almost all the radiation.
But the entrance is a straight hole, and radiation shines straight in.
So you dig the entrance with a sharp turn.
Radiation travels in straight lines, so it can't follow you around the corner.
This is a dogleg entrance.
But with your whole family packed inside, the air gets hot and stuffy.
So you run a pipe up to the surface and bend its end down.
Then you swing a wooden frame with plastic flaps back and forth.
It pushes fresh air through the shelter with no power at all.
This is a hand air pump.
But it is pitch black, and the batteries die on day two.
So you push a wick into a jar of cooking oil.
It burns for hours.
But anyone walking past can see the hole in your lawn.
So you hide the entrance under a garden shed.
But you can't go outside for water.
So you dig a pit, line it with plastic, fill it up and cover it.
And that bent air pipe is not a mistake.
Radioactive dust is heavy like sand.
It falls down, so it can't climb up into the pipe.
Add bunk beds, a shelf of canned beans,
and a dog who has already claimed the bottom bunk.
Congratulations, you have built a backyard fallout shelter.
```

## Beat sheet

Times are estimated at 4.0 words/s; re-time to the Whisper word timestamps of the recorded voice-over.

- **Build event:** lands on the **bold** word.
- **Highlight:** a peach outline draws on during "This is a…".
- **Arrows:** white for airflow; dust shown as yellow-grey grains.

| # | Time (s) | Key words | Build event | Camera | Light |
|---|---|---|---|---|---|
| 1 | 0.0–4.3 | **trench**, shelter | Lawn splits and the trench extrudes down; family of 3 (rigged) climbs in. | Frame 1 moving: push-in 8%/s, then tilt down 10%H/s. | Warm sun, sun elevation 45°, garden-green grass; luma about 80. |
| 2 | 4.4–7.4 | radioactive **dust** | Sky dims; yellow-grey grains drift down onto the people. | Pull-out 15%/s to show the sky. | Hazy, cooler; luma about 60. |
| 3 | 7.4–13.5 | old **doors**, **one meter** of dirt | 3 doors slap across the trench, then dirt piles on top. "1 M" yellow stat; grains stop on the dirt. | Push-in 12%/s on the roof, then hold 1.0 s. | — |
| 4 | 13.5–23.4 | **straight** in, **sharp turn**, dogleg | Straight white rays shoot down the entrance; it re-carves into an L and the rays stop at the bend. Outline traces it. | Orbit 12°/s down the entrance, then push-in 20%/s into the corner. | Interior dims; luma about 55. |
| 5 | 23.5–26.7 | **hot** and stuffy | Heat shimmer; people fan themselves. | Slow push-in 6%/s, 3° dutch. | Warm haze, luma about 50. |
| 6 | 26.8–37.9 | **pipe**, **bend**, wooden **frame**, flaps, hand air pump | Pipe extrudes to the surface and bends its end down; a frame with plastic flaps swings like a pendulum; white arrows pulse in sync with each swing. Outline traces the pump. | Tilt up 15%H/s along the pipe, pull-out 15%/s, then push-in 10%/s on the swinging frame. | — |
| 7 | 38.0–44.8 | **pitch black**, **jar**, burns | Flashlight flickers out (black frame for 0.6 s), then a wick in an oil jar ignites and a warm pool of light spreads. | Hold in the dark, then push-in 8%/s toward the flame. | Darkness: luma about 30. Flame reveal: 2,000 K point light; interior luma about 95; centre − edge about +45. |
| 8 | 44.9–48.6 | **walking** past, garden **shed** | Neighbour (rigged) walks past the visible hole; a garden shed drops over the entrance and the neighbour walks on. | Pull-out 20%/s to the surface, then pan right 20%W/s with the walker. | Daylight exterior. |
| 9 | 48.7–54.3 | **water**, **pit**, plastic, cover | Pit extrudes; plastic liner drapes in; water fills (rising level); board covers it. | Pan left 25%W/s, then push-in 10%/s. | — |
| 10 | 54.4–61.7 | bent **pipe**, heavy like **sand**, falls **down** | Close-up on the down-facing pipe end: grains fall past, none rise in; white air arrows flow in cleanly. Outline traces the bend. | **In-camera transition:** the camera flies down inside the air pipe (push-in up to 150%/s, motion blur) into the shelter. | — |
| 11 | 61.7–66.6 | **bunk** beds, **beans**, **dog** | Bunks, shelf and cans pop in; dog jumps onto the bottom bunk. | Push-in 8%/s across the room, then a slight roll. | Warm interior. |
| 12 | 66.7–70.3 | Congratulations | Final cutaway: lawn, shed, bent pipe, glowing shelter below. | Pull-out 25%/s up and back, ease into a 1.5 s hold. | Dusk sky #2B3A55 against warm interior. |

## Facts behind each claim

| Script line | Fact |
|---|---|
| "1 m of dirt blocks almost all" | Packed earth halves gamma radiation every ~9 cm (3.6 in), so 1 m ≈ 11 halvings ≈ about 1/2000. |
| "Radiation travels in straight lines" | Gamma rays travel in straight lines, so a turned entrance cuts what reaches the occupants. |
| "Hand air pump" | Based on the Kearny Air Pump (Cresson Kearny, *Nuclear War Survival Skills*), a swinging frame with plastic flaps. |
| "Radioactive dust is heavy like sand" | Local fallout particles are mostly sand-sized and fall quickly. That's why a down-facing intake is enough. |
| "Wick in cooking oil, burns for hours" | True for a small wick. |
