# Backyard Fallout Shelter: Blender Animation Plan v1

- **Audio (LOCKED):** `vo/bunker_vo_LOCKED.wav`, 71.10 s; speech runs 0.00–69.44 s. Word timings: `vo/bunker_vo_LOCKED_words.json`.
- **Timeline:** 30 fps, frames **1–2133**, 1080×1920.
- **Frame for a word:** `round(t × 30) + 1`. Build events start **2 frames before** the word so they land on it.
- **Targets:** `reference/MEASUREMENTS.md` and `reference/STUDY.md`. Quality bar from CLAUDE.md:
  - realistic soil
  - garden-green grass
  - cinematic light
  - depth of field
  - keyed camera with tilt
  - every character a downloaded rigged model
- **Pipeline:** reuse the Derinkuyu scripts (`derinkuyu/scripts/`): chunked background renders (`blender -b`, one Blender process per frame, raytracing scale 2), the audio mix, captions and `measure_ref.py`.

- **Decisions (approved 2026-11-26):** modern family in today's suburb; a small, distant mushroom cloud in the hook (no destruction); a golden retriever or beagle, whichever rigged model is best.

---

## 0. Director's pass (v1.1): what makes it feel hand-animated by a veteran

These rules sit above every beat. The blockout is reviewed against them.

### 0.1 Story spine: three characters with arcs, not props with legs
- **The kid is the emotional anchor.** The audience feels the danger through them:
  - B2: frightened by the grains
  - B5: hides behind mom when the rays shine in
  - B9: wilting in the heat
  - B15: face lit by the flame, first smile
  - B24: laughs at the dog
- **The dog is the running gag.** It pays off on "bottom bunk":
  - B1: digs beside dad, copying him
  - B2: sniffs a grain, and dad pulls it back by the collar
  - B9: pants in the heat
  - B14: only its eyes glint in the dark
  - B24: claims the bunk
- **The neighbour is the callback.** They peer at the hole (B17), shrug at the shed (B18), and come back at dusk in B25: they eye the shed once more, the shed door creaks, and they hurry off. This gives the final chuckle under "Congratulations".

### 0.2 Visual grammar: the colour tells the story
| Colour | Meaning |
|---|---|
| **Yellow-grey grains and pale-yellow rays** | Danger, always this colour, never used for anything else |
| **Warm orange light** | Safety: inside the shelter, the flame, the final glow |
| **White → pale-blue arrows** | Fresh air |

**Colour script over time:**
1. Sunny green (f1–55)
2. Sickly yellow haze (f56–300)
3. Cool interior (f300–720)
4. Amber heat (f730–1000)
5. Fresh (f1000–1150)
6. Black (f1151–1256)
7. Orange flame (f1256–1365)
8. Hazy day (f1366–1663)
9. Warm, cosy shelter (f1871–2000)
10. Dusk: teal sky against an orange shelter (f2004–2133)

### 0.3 Animation principles: applied to every event
| Principle | Rule |
|---|---|
| **Anticipation** | Every prop entrance gets 3–6 frames of wind-up (a door tilts back before it flies; the shed hangs and wobbles before it drops) |
| **Overshoot and settle** | Landings overshoot about 5% and settle in 4–6 frames; heavy things (doors, shed) bounce once, light things (cans) twice |
| **Overlapping action** | The pump flaps lag the frame by 2 frames, one after another; grass and leaves follow the blast by 3–8 frames; the dog's ears and tail lag |
| **Arcs** | Flying props travel on arcs, never in straight lines |
| **Hit the stressed syllable** | The impact frame lands on the stressed syllable's frame from the word timings (for example "DOORS" @f222), not on the start of the word |
| **No dead holds** | Every hold keeps something alive: breathing idles, flame flicker, drifting dust motes, grain fall, a slow camera drift of 1–2%/s |
| **Contact** | Every landing makes a dust puff plus a contact shadow, and a sound on the same frame |
| **Secondary action** | Sweat glints, the kid tugging mom's sleeve, the neighbour sipping coffee, the dog's tail |

### 0.4 Staging and composition
- **One focal point per beat.** The thing being explained is the brightest, sharpest and most saturated area; everything else is calmer.
- **Explaining vs feeling:**
  - **Explaining shots** (doors, dogleg, pump, pit) use a **high 3/4 cutaway view**.
  - **Feeling shots** (heat, darkness, flame, dog) use **eye level** inside the shelter.
- **Depth:** on cutaway shots, keep out-of-focus grass blades, roots and soil clods in the near foreground.
- **Scale cue:** a person is always in frame next to the thing being built.
- **Captions:** keep the 46–60% height band clear of focal action.
- **Thumbnail frames:** frame 1 (shovel mid-swing against the sky) and the last frame (the backyard sliced like a cake at dusk, glowing shelter below) must each work as a still image.

---

## 1. Concept: one continuous backyard cutaway, no cuts

There is one camera and one set: **a suburban backyard sliced open like a cake**.

**Frame layout:**
- **Top ~35% of the frame:** the surface. A garden-green lawn, the family house (back porch) on the left, a wooden fence with the neighbour's yard behind it, and trees and sky.
- **Below:** a cut face of layered soil. The shelter is dug into that face, so the audience always sees the inside and the surface at the same time.

**How the story fills the frame:**
- **Left half of the cut:** the trench and its turned entrance.
- **Right:** the air pipe.
- **Far right:** the water pit.
- **The bent air pipe** is the hero object. It appears at f854, gets explained at f1677, and the camera flies through it at f1830.

### Set dimensions (real metres; based on Kearny's door-covered trench shelter)

| Element | Size / position |
|---|---|
| Soil block | 18 m wide (X) × 7 m deep (Z) × 10 m thick (Y). The front face Y = 0 is the cut plane. Lawn surface at Z = 0. |
| Soil layers | 0 to −0.3 m turf and topsoil (dark, roots); −0.3 to −1.5 m brown loam with stones; −1.5 to −7 m ochre clay subsoil |
| Main trench | 4.5 m long (X) × 1.2 m wide × 1.9 m deep; floor at Z −1.9 |
| Roof | 3 old doors across the top (2.0 × 0.8 m each), then an earth mound **1.0 m** thick over the doors, grassed over at the end |
| Entrance v1 (straight) | 0.8 m wide shaft with dirt steps, straight down at the left end of the trench |
| Entrance v2 (dogleg) | Same opening, but the steps run 1.5 m and then turn 90° into the trench. The cut face shows the L clearly. |
| Air pipe | Ø 0.15 m, from the trench's right end up to 1.4 m above the lawn, ending in a 180° bend (inverted J) |
| Air pump | Wooden frame 1.0 × 0.7 m hung from the ceiling at the pipe end, with 8 plastic flaps; swings ±25° |
| Water pit | 1.0 × 1.0 × 1.0 m, 2.5 m right of the trench, lined with blue-grey plastic and covered with a board |
| Garden shed | about 2.0 × 2.5 m, dropped over the entrance at f1503 |

### How the building works

**Digging:** the trench, entrance and pit are **boolean cutters** (Difference modifier on the soil block). Each one is animated by extruding the cutter along its dig direction over 8–20 frames, with ease-out. Every dig also gets:
- a soil chunk burst (40–80 clods, layer-coloured)
- a dust puff
- a shovel sound

**Dogleg:** the straight entrance cutter is swapped for the L-shaped cutter. The new soil "refills" the straight part (cutter scales out) while the turn carves in. This makes one clear morph on "sharp turn".

**Performance:** apply finished cutters once each beat has passed, then bake per chunk, as on Derinkuyu.

---

## 2. Look: light and colour (numeric targets, same as Derinkuyu)

| Item | Target |
|---|---|
| Luma mean | 65–75 |
| Luma std | 26–41 |
| p05 / p95 | 15–40 / 117–140 |
| Saturation | 46–51% |
| Pixels < 64 | 40–60% |
| Pixels > 192 | at most 3% |
| Crushed / clipped | < 2% / < 0.2% |
| R − B | +36 to +47 |
| Centre − edge | +5 to +25 inside the shelter |

**Sunlit grass:** must sit at luma **120–160**, never above 192. Saturated green (#4E8A2E → #6FA83A) is fine, because the dark soil below supplies the shadows.

**Palette:**

| Element | Colours |
|---|---|
| Lawn | **#5C9A35 / #3F7426** (garden green, Poly Haven grass scatter) |
| Topsoil | **#3A2618**, with root hairs |
| Loam | **#6E4A2E** |
| Clay subsoil | **#A8643A → #C98A4E** (warm, matches the reference's #6F3A25 / #7E4A33 family) |
| Deep shadow | **#2A1A12** |
| Old doors | flaking paint; one teal **#2F6F73**, one red **#8E2F25**, one bare wood (saturated accents) |
| Fallout grains | yellow-grey **#C9BC8A**, slightly emissive so they read against the sky |
| Radiation rays | pale yellow-white **#FFF2B0**, emissive, semi-transparent |
| Air arrows | white **#FFFFFF**; turn pale blue **#BFE3FF** when the air is fresh |
| Oil flame | **#FF9A3C**, 2,000 K |
| Outline | **#F5B88A** (house style) |
| Stat text | **#FFD23F** with a dark stroke |
| Dusk sky (end) | **#2B3A55** |

**Lights:**
- **Sun:** 5,200 K, elevation 45°, from camera-left/back, angle 1.5°.
- **Fill and reflections:** Poly Haven HDRI (suburban garden or clear sky).
- **Interior:** one bounce card inside the trench; the deep shadow at the doors' edges keeps the room readable.

**Light beats:**

| Frames | Event | Luma |
|---|---|---|
| f1–100 | Sunny day, then a 1-frame white **exposure flash at f56** ("nuclear"; Cu Chi has the same flash) | ~80 |
| f105–200 | The sky hazes over, yellow-grey | ~60 |
| f730–830 | Hot interior, amber haze | ~50 |
| f1151–1256 | **Darkness:** flashlight dies at f1211 | ~30 |
| f1315–1361 | Oil flame reveal; interior lifts | ~95; centre − edge +45 |
| f2004–2133 | **Dusk:** sun at 8°, sky #2B3A55, warm glowing shelter below (orange and teal) | — |

---

## 3. Camera rules (from MEASUREMENTS.md, same as Derinkuyu v1.1)

- **Cuts:** 0 hard cuts.
- **Moves:** about **36 move segments**, about 5 per 10 s, 1–2 s each. At least 85% of the time is moving; no hold longer than 2.2 s.
- **Easing:** eased Bezier keys on every move.
- **Leading:** the camera **leads the voice-over**. Moves at the start of a beat begin **12–20 frames before** the first word, and about half of all moves start on a key word mid-sentence.
- **Vertical moves:** never a plain tilt. Combine them with a push or pull and 3–8° of roll or orbit. Plain-tilt time: at most 1.5 s.
- **Rotation:** 6–10 s of orbit or roll in total.
- **Pass-through:** at least one move goes through the cut face or the ground: B8 (into the stuffy trench) and B19 (down the air pipe).
- **In-camera transition:** one, the **fly-down inside the air pipe** at f1830–1880, at up to 150%/s, with motion blur.
- **Lens:**

  | Lens | Use |
  |---|---|
  | 28 mm | Wide shots |
  | 35 mm | Medium shots |
  | 50 mm | Close-ups (pipe bend, oil jar, dog) |

- **Depth of field:**

  | Shot | Aperture |
  |---|---|
  | Wide shots | f/5.6–8 |
  | Push-ins | f/2.8–4 |
  | Rack focus | B1 and B11 |

- **Motion blur:** shutter 0.5.
- **Captions** sit at 52% height. Keep focal actions out of the 46–60% band.

---

## 4. Beat sheet: frame-locked to `bunker_vo_LOCKED.wav`

Key words are shown as **word @ frame**.

| # | Frames | Voice-over | Build events | Camera | Light |
|---|---|---|---|---|---|
| B1 | 1–100 | If you dig a trench in your backyard to survive a nuclear bomb, you have a shelter. | **f1 (thumbnail frame):** a low angle on the lawn; the shovel blade is at the top of dad's swing (anticipation), with blue sky, the house, and the kid on a swing behind. **dig @f9:** the blade bites, a turf clod flies at the lens, and the dog starts digging beside him. **trench @f16:** the camera rises and pulls back, and **the front slice of the yard drops away** like a cut cake (f16–40), revealing the soil cross-section as the trench extrudes down (f16–50). **nuclear @f56:** a 1-frame white flash; a small, distant mushroom cloud rises behind the rooftops; a soft shockwave ripples across the lawn and trees 6 frames later, and the kid's swing stops. The family runs and jumps in (f60–92); the kid is last, and the dog peeks over the edge, then hops in. **shelter @f89:** settle. | Frame 1 moving: low dolly in at grass height (f1–12), shake at f9 (3 frames), crane up and pull back 20%/s with a 4° roll to the high 3/4 cutaway view (f12–55), rack focus to the cloud at f56 (f/2.8), then back to the trench at f72 | Sun, luma 80; flash at f56 |
| B2 | 101–200 | But radioactive dust falls from the sky and lands right on you. | **dust @f120:** the sky hazes and yellow-grey grains drift down (a particle sheet across the whole frame). **lands @f166 / you @f190:** grains pile on the family's shoulders and on the trench floor; dad brushes his sleeve and the grains stick. | Starts early at f92: pull-out 15%/s with a 4° roll, then a pedestal up to show the sky (f120–160). Push back in to the trench f165–200. | Haze, luma 60 |
| B3 | 201–302 | So you lay old doors across the top and pile one meter of dirt on them. | **doors @f222:** three doors fly in on arcs and slap across the trench (f220, f229, f238; bounce and settle). **pile @f258:** dirt pours from the shovel and the mound grows (f256–300). **one meter @f263–273:** a dimension line plus a **"1 M"** stat (f265–330). The grains stop on top of the mound. | Push-in 12%/s on the roof (f196–260), then a 6°/s orbit to show the mound's depth (f260–302) | — |
| B4 | 303–375 | That one meter blocks almost all the radiation. | Pale-yellow **radiation rays** rain from the grains on the mound. In the soil they fade layer by layer and are **gone before the doors** (each ray's alpha falls over 1 m). The family underneath relaxes; the kid looks up. | Slow push-in 6%/s through the mound layers (f303–350), hold 0.8 s | Interior luma 55 |
| B5 | 376–490 | But the entrance is a straight hole, and radiation shines straight in. | **entrance @f390:** a straight entrance shaft at the left end (dirt steps). **straight in @f465–478:** rays shoot straight down the shaft and hit the trench floor next to the family, who flinch and shuffle away. | Starts early at f366: orbit 12°/s to look down the shaft (f366–430), then push-in 20%/s along the rays (f436–490) | — |
| B6 | 491–562 | So you dig the entrance with a sharp turn. | **dig @f517:** dad digs sideways. **sharp turn @f545:** the shaft morphs into an L (the straight part refills, the turn carves in, f540–560) with a clod burst. | Pull-out 15%/s with a 4° roll (f485–540), then a small push-in (f540–562) | — |
| B7 | 563–662 | Radiation travels in straight lines, so it can't follow you around the corner. | **straight lines @f590:** the rays draw as straight lines down the first leg. **corner @f654:** they hit the back wall at the bend and splatter out; none turn the corner. The family is safe in the glow-free trench. | Truck right 15%W/s along the L (f563–620), push-in 10%/s on the bend (f620–662) | — |
| B8 | 663–725 | This is a dogleg entrance. | **dogleg @f689:** the peach outline traces the L (f670–700). | Push-in 6%/s, then a 1.0 s hold | — |
| B9 | 726–832 | But with your whole family packed inside, the air gets hot and stuffy. | **family @f750:** mom, dad and kid sit shoulder to shoulder, plus the dog. **hot @f801:** heat shimmer (a compositor distortion pass), sweat glints, mom fans herself with a paper plate, the dog pants. | **Pass-through:** starting early at f716, the camera pushes through the cut face into the trench at 25%/s with a 5° dutch (f716–770), then a slow push-in 6%/s | Amber haze, luma 50 |
| B10 | 833–916 | So you run a pipe up to the surface and bend its end down. | **pipe @f854:** a pipe extrudes up through the roof mound. **surface @f870:** it breaks the lawn with a dirt puff. **bend @f888 / down @f905:** the end curls 180° into an inverted J. | Pedestal up following the pipe tip, combined with a push-in 15%/s and a 4° roll (f826–890), then hold on the bend (f890–916). Plain tilt is kept under 0.6 s. | Surface daylight (haze) |
| B11 | 917–1005 | Then you swing a wooden frame with plastic flaps back and forth. | **frame @f945:** a wooden frame flies in on an arc and hangs from the ceiling beam at the pipe end. **flaps @f973:** plastic flaps drop down into place, one after another (stagger 2 frames). **back and forth @f986–998:** dad pulls the cord and the frame swings; the flaps fold open on the back-swing and close on the push. | Pedestal down through the mound, combined with a pull-out 15%/s (f912–950), then a push-in 10%/s on the frame (f950–1005). Rack focus from dad to the flaps. | Interior |
| B12 | 1006–1096 | It pushes fresh air through the shelter with no power at all. | **fresh air @f1024–1034:** white 3D arrows stream in through the bent pipe, down the pipe, and pulse through the trench **in sync with each swing**, then out the dogleg entrance; the arrows turn pale blue. The family stops sweating and the shimmer clears. **no power @f1063:** a dead power socket on the house wall stays dark (a quick 4-frame glance). | Pull-out 20%/s to show the whole airflow loop (f1006–1060), then truck left 15%W/s along the arrows (f1060–1096) | Haze clears, luma back to 60 |
| B13 | 1097–1150 | This is a hand air pump. | **hand air pump @f1119:** the outline traces the frame and flaps. | Push-in 8%/s, hold 0.8 s | — |
| B14 | 1151–1250 | But it is pitch black, and the batteries die on day two. | **pitch black @f1166:** the camera is inside the shelter; the only light is dad's flashlight. **batteries @f1200:** the beam flickers (f1200–1210). **die @f1211:** the light goes out. **day two @f1227–1233:** a tiny "DAY 2" tally mark appears on the trench wall in chalk (visible in the last flicker). In the black, only the **dog's eyes glint** (two tiny catch-lights, f1215–1250), and the kid whispers "Dad?" (SFX, under the VO). | Slow push-in 5%/s on the flashlight (f1145–1210), hold in the dark (f1211–1250; under 1.5 s with a little drift) | **Darkness:** luma 30, then about 15 |
| B15 | 1251–1323 | So you push a wick into a jar of cooking oil. | **wick @f1283:** in the dark, hands push a cloth wick through a tin lid (lit only by the match about to strike). **jar @f1299**. **oil @f1315:** the match strikes and the wick ignites, and a warm light pool spreads across the trench and the family's faces. | Push-in 8%/s toward the jar, 50 mm f/2.8 (f1245–1315), then a pull-out 10%/s as the light spreads | Flame 2,000 K; interior luma 95; centre − edge +45 |
| B16 | 1324–1365 | It burns for hours. | Time-lapse: the flame stays steady while the shadows of the family shift (they eat, sleep, play cards); the oil level drops a little; a faint clock-hand shadow sweeps on the wall. | Slow orbit 8°/s around the jar | Warm |
| B17 | 1366–1442 | But anyone walking past can see the hole in your lawn. | **walking @f1381:** the camera rises to the lawn; a neighbour (rigged, holding a coffee mug) walks along the fence. **see @f1409 / hole @f1418:** they stop, lean over and peer at the open entrance with a curious head tilt. | **Ground pass-through:** starting early at f1356, the camera rises up through the mound to the surface at 25%/s with a 4° roll (f1356–1395), then pans right 20%W/s with the walker | Day exterior (haze), luma 70 |
| B18 | 1443–1520 | So you hide the entrance under a garden shed. | **garden shed @f1503:** a shed drops from above over the entrance, with a bounce, a dust ring and a door creak (f1498–1512). The neighbour blinks, shrugs, and walks on (f1512–1520). | Pull-out 20%/s up and back (f1440–1500), small shake on the drop | — |
| B19 | 1521–1569 | But you can't go outside for water. | Below: the kid holds an empty cup upside down; a single drop. Above: the garden tap outside sits under falling grains. | Pedestal down plus a push-in to the kid with a 3° roll (f1516–1569) | Warm interior |
| B20 | 1570–1662 | So you dig a pit, line it with plastic, fill it up, and cover it. | **pit @f1588:** a pit cutter digs in on the far right (f1584–1600). **plastic @f1612:** a blue-grey liner drapes in (cloth sim, baked). **fill @f1631:** buckets pour and the water level rises (f1631–1645). **cover @f1650:** a board slides over with a thud. | Pan right 25%W/s to the pit (f1562–1595), then push-in 10%/s | Cool reflections off the water |
| B21 | 1663–1730 | And that bent air pipe? It's not a mistake. | **bent air pipe @f1677:** the camera whips back to the pipe bend. **mistake @f1718:** the outline traces the bend (f1695–1725). | Fast pull-out then push 30%/s to the bend (f1655–1700), 50 mm; hold 1.0 s | — |
| B22 | 1731–1797 | Radioactive dust is heavy, like sand. | **heavy @f1762 / sand @f1779:** single grains fall in slow motion like sand from a hand. A pinch of beach sand drops beside them at the same speed (side by side, a quick comparison). | Slow orbit 10°/s around the falling grains | — |
| B23 | 1798–1870 | It falls down, so it can't climb up into the pipe. | **falls down @f1802–1809:** grains rain straight past the downward-facing mouth. **can't climb up @f1830–1848:** none enter, while white arrows flow in cleanly. **In-camera transition:** at f1830 the camera **dives into the pipe mouth**, flies down inside the pipe at up to 150%/s with motion blur, and pops out into the shelter (f1830–1872). | Pipe dive as described | The pipe interior goes dark, then warm |
| B24 | 1871–2000 | Add bunk beds, a shelf of canned beans, and a dog who has already claimed the bottom bunk. | **bunk beds @f1875:** bunks fly in and settle. **shelf / beans @f1899–1916:** a shelf with cans pops in can by can (stagger 2 frames). **dog @f1941:** the dog hops onto the bottom bunk; **claimed @f1967:** it circles and flops; **bottom bunk @f1981–1988:** dad goes to sit down, and the dog gives him a look. | Truck along the room with a push-in 8%/s (f1871–1940), then a quick push-in 25%/s on the dog, 50 mm (f1940–1990) | Warm oil light |
| B25 | 2001–2133 | Congratulations, you have built a backyard fallout shelter. | **Congratulations @f2004:** the shed, mound and pipe sit on a peaceful lawn at dusk; the glowing shelter below is warm. The sod rolls over the mound (f2004–2030) so the backyard looks normal from above. **Callback (f2040–2110):** the neighbour walks past again, eyes the shed suspiciously, the shed door creaks open an inch, and they hurry off. Below, the family laughs; the dog sleeps on the bunk. | Big pull-out 25%/s up and back to the full cutaway with a 5° roll out (f1995–2080), then ease into a 1.7 s hold (f2080–2133) | Dusk sky #2B3A55 against the warm interior |

**Count:** 25 beats and about 37 camera moves; rotation is about 8 s; there are 2 pass-throughs (B9 into the trench, B17 up through the ground) plus the pipe dive.

---

## 5. Assets (CLAUDE.md: search → import → customise; save under `assets/bunker/`)

| Asset | Source to try | Notes |
|---|---|---|
| Dad, mom, kid (modern casual), **rigged** | Mixamo characters, then Sketchfab rigged | Clips: digging (have), walking (have), terrified (have), sitting idle (have), crouching idle (have), pick up item (have), plus new ones: jump down, pulling a rope, wiping sweat / fanning, sleeping, eating |
| Neighbour, **rigged** | Mixamo | Walking (have), looking around, shrugging (have) |
| Dog, **rigged** | Sketchfab (animated dog: walk, idle, jump, lie down) | Golden retriever or beagle look |
| House back porch, wooden fence, neighbour's house | Sketchfab / BlenderKit | Background, partly out of focus |
| Garden shed | Sketchfab / Poly Pizza | Wooden, painted |
| Old wooden doors ×3 | Sketchfab / Poly Haven | Repainted (teal, red, bare) |
| Shovel, buckets, wheelbarrow | Poly Haven / Sketchfab | — |
| Flashlight, glass jar, cooking oil bottle, matches | Sketchfab / Poly Pizza | — |
| Bunk bed, metal shelf, canned beans | Sketchfab / Poly Pizza | Bean can label customised |
| Garden tap, coffee mug, paper plate, playing cards | Poly Pizza | Small props |
| Mushroom cloud | `generate_3d` or a volumetric sim | Small and distant; stylised, never shows destruction |
| Grass, trees, shrubs, HDRI, soil textures | Poly Haven | Garden-green grass scatter; layered soil on the cut face |
| Font | Fredoka Bold | Captions and stats (same as Derinkuyu) |

**Hand-built (allowed exceptions):**
- soil block, cutters and the dogleg morph
- earth mound
- air pipe (simple bent tube; no download fits the exact J shape)
- Kearny pump frame, if neither a library nor `generate_3d` gives a usable frame
- radiation rays, air arrows, outline, dimension line, stats
- water surface, plastic liner (cloth sim)

---

## 6. Effects

| Effect | How |
|---|---|
| Dig clods and dust | Particle burst per cutter, using layer colours (dark topsoil and ochre clay) plus a volumetric puff (reuse from Derinkuyu) |
| Fallout grains | A particle system emitted from a plane above the frame; small emissive yellow-grey grains with gravity; collision on the mound, people and lawn (they stick) |
| Radiation rays | Thin emissive cylinders launched from grains. **Through soil:** alpha falls with depth, so they vanish within the 1 m of dirt. **Down the straight entrance:** full strength. **At the bend:** they stop at the wall with a small splash. |
| Exposure flash (f56) | Compositor: 1-frame white lift plus a bloom spike, as in the Cu Chi measurements |
| Heat shimmer | Compositor displace with an animated noise, masked to the trench interior (f780–1040) |
| Air arrows | White bevelled 3D arrows on curves (follow-path offset); speed pulses with the pump swing; tint shifts to pale blue (reuse from Derinkuyu) |
| Pump flaps | Shape keys or a short rigid hinge driven by the swing angle (open on the back-swing, closed on the push) |
| Flashlight | Spot light plus an emissive lens; flicker keyed by noise, then off |
| Oil flame | Emissive teardrop plus a point light, with noise flicker (reuse the Derinkuyu lamp) |
| Water | Glossy plane rising inside the liner |
| Liner | Cloth sim, baked |
| Outline | Curve with a bevel, emissive #F5B88A; Bevel End 0 → 1 over 20 frames |
| Stats | **"1 M"**, **"DAY 2"** (chalk on the wall, not a stat) |
| Prop entrances | Mix four styles (STUDY §6): **arc and settle** (doors, frame, bunks, cans), **drop in** (shed), **extrude** (trench, pipe, pit, water), **slide** (board cover). Each takes 8–14 frames, ease-out with 5% overshoot. |

---

## 7. Render

- **Engine:** **EEVEE** with raytracing, soft shadows, volumetrics and bloom/glare.
- **Process:** background `blender -b`, one Blender process per frame, raytracing scale 2, full 1080×1920. No lower resolution (memory: full-resolution-only, render-stability).
- **Colour:** AgX, "Medium High Contrast". Motion blur on.
- **Output:** PNG 16-bit to `renders/final/`, rendered in 6 chunks like Derinkuyu.
- **Test frames first:**
  - **Frames:** f50, f300, f800, f1220, f1320, f1850, f2100.
  - **Check:** run `measure_ref.py`.
  - **Pass condition:** the luma, saturation and centre − edge figures must be inside section 2 before the full render.

## 8. Post

1. **Captions:** one word at a time from the locked word timings. Fredoka Bold, white, dark stroke, centred at 52% height.
2. **Sound design:**
   - **Effects:** shovel digs, distant boom (low and soft), wind and fallout hiss, door slaps, dirt pours, Geiger clicks during the ray beats, flap swish per pump swing, flashlight click and buzz, match strike, flame crackle, footsteps on grass, shed thud and creak, water pour, dog pant and huff.
   - **Music:** a low ambient bed.
   - **Rule:** no silent stretch.
3. **Mix:** voice-over −16 LUFS; final mix −15.5 LUFS integrated, loudness range ≤ 2 LU (reuse `audio_mix4.py`).
4. **Encode:** H.264 1080×1920, 30 fps, 20 Mbps, AAC 320 kbps. Credits go in `CREDITS.md`, with licences checked (CC0 / CC-BY only).

## 9. Build order

| Step | Work | Review |
|---|---|---|
| 1 | **Blockout:** soil block, all cutters, the dogleg morph, the mound, the pipe and primitive stand-ins. Camera fully keyed to section 4. Locked voice-over on the timeline. 540×960 EEVEE preview. | **You review the timing and camera.** |
| 2 | **Assets:** search and import the family, neighbour, dog, house, fence, shed, doors and props; retarget the Mixamo clips. | You approve the character and prop picks. |
| 3 | **Look dev:** soil layers, grass, sky, lights; test frames checked against the numbers. | — |
| 4 | **Effects:** grains, rays, arrows, pump, flame, water, liner, outlines, stats. | — |
| 5 | **Hook polish:** f1–100 rendered first at full quality. | You approve the hook. |
| 6 | **Render and post:** full render (chunked, background), captions, sound design, mix, encode, final measurement. | — |
