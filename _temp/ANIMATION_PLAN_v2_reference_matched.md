# Backyard Fallout Shelter: Blender Animation Plan v2

Rewritten 2026-11-27 so every target comes from **`reference/MEASUREMENTS.md`** (numbers) and **`reference/STUDY.md`** (rules). Each rule cites its source, as **[M]** for MEASUREMENTS or **[S §n]** for a STUDY section. Where we go beyond the reference on purpose (because of CLAUDE.md's quality bar or a locked decision), §1.3 lists it. The previous plan is saved at `_temp/ANIMATION_PLAN_v1.1_backup.md`.

- **Audio:** master VO = `vo/bunker_vo_LOCKED_v2.wav` (73.03 s; speech 0.00–71.16 s; 270 words; `vo/bunker_vo_LOCKED_v2_words.json`).
- **Authoring timeline:** all frames in this plan are on the **old VO** `vo/bunker_vo_LOCKED.wav` (71.10 s, frames **1–2133**, word timings `vo/bunker_vo_LOCKED_words.json`). `scripts/b_retime.py` maps every key onto v2 through the 270 word anchors, which gives about 2191 frames. Never hand-key on the v2 timeline.
- **Format:** 1080×1920, 30 fps (the reference was analysed at 30 fps [M]; see §1.3).
- **Frame for a word:** `round(t × 30) + 1` (old timeline). Build events start **2 frames before** the word, so the impact lands on its stressed syllable [S §3].
- **Pipeline:** layered build `scripts/b_blockout.py` → b_look, b_props, b_cast, b_chunk*, b_polish* → `b_retime.py`; background `blender -b`, one process per frame, raytracing scale 2, full resolution.
- **Decisions (approved 2026-11-26):** a modern family in today's suburb; a small, distant mushroom cloud in the hook (no destruction); a golden retriever or beagle, whichever rigged model is best.

---

## 1. Reference targets

### 1.1 Format rules from STUDY

| Rule | Reference | Bunker |
|---|---|---|
| One continuous camera, **0 hard cuts** [M][S §3] | 0 cuts in both | 0 cuts |
| In-camera transitions [M] | Cu Chi only: smoke fills frame, dip to dark, 2-frame whip out | One: the **pipe dive** (B23), built with the same luma signature (§3.4) |
| One cutaway diorama that grows [S §1, §10.3] | Cu Chi jungle slice, cave slice | Backyard sliced like a cake |
| A new event every 1–2 s; the build lands on the key noun [S §3, §9] | ✓ | §4 beat sheet |
| Named term → peach outline on "This is a ___" [S §2.3, §6] | 3–4 per video | dogleg entrance (B8), hand air pump (B13), plus the bent pipe on "not a mistake" (B21) |
| Late twist re-explains an earlier element [S §2.3] | tiny tunnels / vent gap | the bent pipe: dust is heavy and falls down |
| Charm gag before "Congratulations" [S §2.3] | frog / bat | dog on the bottom bunk |
| Real thing named only in the last line [S §2.3] | ✓ | "backyard fallout shelter" in B25 only |
| Characters rigged, with walk/run/climb cycles [S §6] | low-poly | downloaded rigged models (CLAUDE.md) |

### 1.2 Numeric targets: every render is measured against these

Run `_temp/measure_ref.py` on every preview and test-frame set (§9). A metric outside its **pass band** has to be fixed before moving on.

| Metric | Cu Chi | Cave | **Pass band** |
|---|---|---|---|
| Duration | 70.43 s | 70.43 s | 65–72 s [S §10.1], currently 73.0 s (see §1.3) |
| Hard cuts | 0 | 0 | **0** |
| Frames moving | 80.5% | 94.4% | **80–94%** |
| Move segments | 38 | 35 | **35–38** |
| Moves per 10 s | 5.4 | 5.0 | **5.0–5.4** |
| Move duration mean / median | 1.49 / 0.90 s | 1.92 / 1.27 s | **1.5–1.9 s / 0.9–1.3 s** |
| Holds / longest hold | 12 / 2.17 s | 5 / 1.5 s | **5–12 / ≤ 2.17 s** |
| Mean abs pan | 16.6 %W/s | 17.7 %W/s | **16–18 %W/s** |
| Mean abs tilt | 6.4 %H/s | 2.3 %H/s | **2–6.5 %H/s** |
| Mean abs scale | 24.1 %/s | 17.6 %/s | **17–24 %/s** |
| Mean abs rot | 2.96 °/s | 5.23 °/s | **3–5.2 °/s** |
| Push-in count / time | 9 / 16.5 s | 11 / 39.8 s | **9–11 / 16–40 s** |
| Pull-out count / time | 13 / 27.6 s | 6 / 9.8 s | **6–13 / 10–28 s** |
| Pan/truck count / time | 9 / 7.1 s | 5 / 5.9 s | **5–9 / 6–7 s** |
| Tilt count / time | 2 / 1.2 s | 0 | **0–2 / ≤ 1.2 s** |
| Rotation count / time | 5 / 4.3 s | 13 / 11.9 s | **5–13 / 4–12 s** |
| Fastest move | push 295 %/s, pan 178 %W/s | pan 162 %W/s, push 157 %/s | one push ≥ 150 %/s; one pan ≥ 150 %W/s |
| Longest single move | pull 11.5 s @ 15.8 %/s | push 9.3 s @ 9.2 %/s | **≥ 7 s at 9–16 %/s** |
| Move starts ≤ 0.3 s from a clause start | 21% | 23% | **~20–25%** (moves are *not* locked to sentence onsets) |
| Luma mean | 72.6 | 65.7 | **65–75** |
| Luma p05 / p50 / p95 | 38.5 / 69.0 / 117.3 | 17.1 / 59.3 / 136.1 | **17–39 / 59–69 / 117–136** |
| Luma std | 26.0 | 41.0 | **26–41** |
| Pixels < 64 | 40.1% | 63.2% | **40–63%** |
| Pixels > 192 | 0.5% | 3.1% | **≤ 3.1%** |
| Crushed < 8 / clipped > 250 | 0.48 / 0.11% | 1.83 / 0.14% | **< 2% / < 0.15%** |
| Saturation (HSV mean) | 50.9% | 46.1% | **46–51%** |
| CCT (median) | 3,148 K | 3,877 K | **3,100–3,900 K** |
| R − B | +47.2 | +36.0 | **+36 to +47** |
| Centre − edge luma | +0.5 | +26.8 | **0 to +27** (whole video) |
| Frame-mean luma range over time | 24.9–148.5 | 23.8–135.8 | **no frame mean below 24 or above 149** |
| Words / words per second | 278 / 4.04 | 268 / 3.89 | 270 / 3.79 (v2, locked) |
| Gaps > 0.25 s / max gap | 7 / 0.40 s | 11 / 0.50 s | v2 has 29 / 0.54 s (locked; cover them with motion and SFX) |
| Tail after last word | 1.57 s | 1.57 s | v2: 1.87 s |
| Loudness / LRA | −15.6 LUFS / 1.9 LU | −15.3 LUFS / 1.6 LU | **−15.5 ± 0.3 LUFS / ≤ 2 LU** |
| Sections < −40 dB (> 0.15 s) | 0 | 1 | **0** |

### 1.3 Deliberate departures from the reference

| Departure | Why |
|---|---|
| **Garden-green lawn** (the reference palette has no saturated green) | CLAUDE.md quality bar. To keep it in budget: lawn ≤ 12% of pixels in any frame, and the overall saturation still has to pass 46–51%. |
| **Depth of field on push-ins** (the reference DoF is minimal [S §4]) | CLAUDE.md quality bar and STUDY §9 ("subtle DoF on push-ins"). It stays subtle: the focal object and the cutaway always stay readable. |
| **Soil strata, roots, stones, displacement** (the reference soil is a flat slab [S §9]) | STUDY §9 "weak spots we can beat". |
| **30 fps delivery** (the reference ships at 60 fps [S]) | Render cost on the 4 GB GPU at full resolution. All measurement is done at 30 fps, so the numbers compare directly. Can be revisited. |
| **73.0 s length, 29 pauses > 0.25 s** | The v2 VO was locked by ear (memory: pick VO by ear). No pause may be silent or static: the camera keeps moving and the bed keeps playing. |

---

## 2. Director's pass: story, colour, animation principles

### 2.1 Story spine: three characters with arcs
- **The kid is the emotional anchor:**
  - B2: frightened by the grains
  - B5: hides behind mom when the rays shine in
  - B9: wilting in the heat
  - B15: face lit by the flame, first smile
  - B24: laughs at the dog
- **The dog is the running gag** [S §2.3 charm beat]. It pays off on "bottom bunk":
  - B1: digs beside dad, copying him
  - B2: sniffs a grain, and dad pulls it back by the collar
  - B9: pants in the heat
  - B14: only its eyes glint in the dark
  - B24: claims the bunk
- **The neighbour is the callback.** They peer at the hole (B17), shrug at the shed (B18), and come back at dusk (B25): they eye the shed, it creaks, and they hurry off.

### 2.2 Visual grammar
| Colour | Meaning |
|---|---|
| **Yellow-grey grains, pale-yellow rays** | Danger, and used for nothing else |
| **Warm orange light** | Safety: the shelter, the flame, the final glow [S §5: practical lights are the key underground] |
| **White → pale-blue 3D arrows** | Fresh, cool air [S §6] |

**Colour script.** Each frame range is shown with the reference 5-second bin it follows [M].

| Frames | Look | Frame-mean luma | Reference bin |
|---|---|---|---|
| f1–55 | Sunny green | ~80 | Cu Chi 0–5 s: 81 |
| f56–300 | Sickly yellow haze | ~60–70 | Cu Chi 25–30 s: 71 |
| f300–720 | Cool interior | ~55–65 | Cave 40–50 s: 51–58 |
| f730–1000 | Amber heat | ~50 | Cave 30–35 s: 63 |
| f1000–1150 | Fresh | ~65 | — |
| f1151–1256 | **Black** | **24–35, never below 24** | Cu Chi night 20–25 s: 41; darkest frame 23.8 |
| f1256–1365 | Orange flame reveal | ~95–104; centre − edge +45 to +74 | Cave 25–30 s: 104 / +74 |
| f1366–1663 | Hazy day | ~70–80 | Cu Chi 40–45 s: 78 |
| f1871–2000 | Warm, cosy shelter | ~70 | Cave 60–65 s: 72, sat 71% |
| f2004–2133 | Dusk: teal sky against the orange shelter | ~35–70 | Cave 65–70 s: 34 [S §5 orange-teal finish] |

This curve gives a frame-mean luma range of about 24–104, inside the reference range of 24–149.

### 2.3 Animation principles: applied to every event
| Principle | Rule |
|---|---|
| **Anticipation** | Each prop entrance gets 3–6 frames of wind-up |
| **Overshoot and settle** | About 5% overshoot, settling in 4–6 frames. Heavy props bounce once, light props twice. |
| **Overlapping action** | Pump flaps are staggered by 2 frames; grass follows the blast by 3–8 frames; the dog's ears and tail lag |
| **Arcs** | Flying props move on arcs [S §6 "fly in on arcs and settle"] |
| **Hit the stressed syllable** | The impact frame is the stressed syllable from the word timings [S §3] |
| **No dead holds** | Holds drift 1–2 %/s and something is always alive: flicker, motes, breathing [S §4] |
| **Contact** | Every landing makes a dust puff and a contact shadow, with a sound on the same frame [S §5 shadows, §8 SFX] |
| **Secondary action** | Sweat glints, sleeve tugs, coffee sips, the dog's tail |

### 2.4 Staging and composition
- **One focal point per beat.** It is the brightest, sharpest and most saturated area [S §9 "clarity"].
- **Camera height** is eye level to slightly high [S §4]:
  - **Explaining shots** (doors, dogleg, pump, pit) look 15–25° down onto the cut face.
  - **Feeling shots** (heat, dark, flame, dog) are at eye level inside the shelter.
- **Scale cue:** a person is always next to the thing being built.
- **Captions** sit at 52% height. Keep the **46–60% band** clear of focal action [S §7].
- **Thumbnails:** both frame 1 and the last frame must work as stills.

---

## 3. Concept, set and camera system

### 3.1 One continuous backyard cutaway
- **The set** is a suburban backyard sliced open like a cake [S §1]:
  - **Top ~30% of the frame:** the surface (lawn, back porch, fence, neighbour's yard, trees, sky).
  - **Below:** the layered soil face with the shelter cut into it.
- **Left to right in the cut:**
  - trench and dogleg entrance
  - air pipe (the hero object: it appears at f854, is explained at f1677, and the camera dives into it at f1830)
  - water pit on the far right
- **Pixel budget for a typical cutaway frame**, to hit the measured palette:
  - warm soil and shadow ≥ 55%
  - lawn ≤ 12%
  - sky ≤ 10% (blue sky only in the wide shots [S §5])

### 3.2 Set dimensions (real metres; Kearny's door-covered trench)

| Element | Size / position |
|---|---|
| Soil block | 18 m (X) × 7 m deep (Z) × 10 m (Y). The cut plane is Y = 0; the lawn is at Z = 0. |
| Soil layers | 0 to −0.3 m: turf and topsoil with roots. −0.3 to −1.5 m: loam with stones. −1.5 to −7 m: clay subsoil. |
| Main trench | 4.5 m × 1.2 m × 1.9 m deep; floor at Z −1.9 |
| Roof | 3 old doors (2.0 × 0.8 m each), then **1.0 m** of earth mound, grassed over at the end |
| Entrance v1 → v2 | A straight 0.8 m shaft with steps at the left end, which morphs into an L: 1.5 m of steps, then a 90° turn |
| Air pipe | Ø 0.15 m, from the trench's right end to 1.4 m above the lawn; the end bends 180° (an inverted J) |
| Air pump | 1.0 × 0.7 m wooden frame with 8 plastic flaps, swinging ±25° |
| Water pit | 1.0 m cube, 2.5 m right of the trench, lined with blue-grey plastic and covered with a board |
| Garden shed | about 2.0 × 2.5 m, dropped over the entrance at f1503 |

**How the building works:**
- **Digging:** boolean cutters (Difference modifier) extrude over 8–20 frames with ease-out. Each dig also gets a clod burst (40–80 clods, layer-coloured), a dust puff and a shovel sound [S §6 "extrude/grow"].
- **Dogleg:** the straight cutter refills (scales out) while the L cutter carves in, as one morph on "sharp turn".
- **Performance:** apply each cutter once its beat has passed, then bake per chunk.

### 3.3 Camera rules [M], [S §3–4]
- **Cuts:** 0 hard cuts; one camera; eased Bezier keys; no handheld shake, except a 2–3 frame impact shake.
- **Every sentence gets at least one new move** [S §3]. However, **only about 22% of moves start within 0.3 s of a clause onset** [M]. The rest begin about 0.5–0.7 s off it, either leading into the sentence or starting mid-sentence on a key word. Don't stamp a move on every sentence start.
- **Move mix:** must match the §1.2 pass bands. The move list in §4 tallies to: push 11 / 20.1 s, pull 11 / 24.0 s, pan/truck 5 / 7.1 s, tilt 2 / 1.2 s, rotation 7 / 10.7 s. That is **36 moves, 63.1 s moving (88.7%)**, mean 1.75 s, 5.1 per 10 s, longest hold 1.0 s.
- **Speeds:**
  - Short push/pull moves run **25–40 %/s**, and the two long moves run **9–16 %/s**. Together these give the measured 17–24 %/s mean.
  - Every push or pull carries a **lateral truck of 10–20 %W/s** and a small pedestal. The reference's 16–18 %W/s mean pan comes mostly from these secondary components, not from pure pans.
  - Rotation moves (an orbit plus a 3–8° dutch roll) run **10–15 °/s**.
- **Vertical moves:** a plain tilt never runs over 0.6 s, and the total is ≤ 1.2 s [M: tilt 0–2 / 1.2 s]. Otherwise, vertical moves are combined with a push or pull and a roll.
- **Fast moves:**
  - one whip pan with a peak **≥ 150 %W/s** (B20)
  - one push with a peak **150–295 %/s** (the pipe dive, B23)
  - motion blur on both [S §4]
- **Long move:** B24–B25 is a 7.8 s pull-out at about 15 %/s, which echoes Cu Chi's 11.5 s scale-up pull-out. B14–B15 is a 5.7 s creep at about 9 %/s, which echoes the cave's 9.3 s push. The pipe dive pops out at f1872, which caps the long move at 7.8 s.
- **Pass-throughs** [S §4]:
  - B9: into the trench through the cut face
  - B17: up through the mound
  - B24–B25: back out through the cut face
- **Lens:**

  | Lens | Use |
  |---|---|
  | 28 mm | Wide shots |
  | 35 mm | Medium shots |
  | 50 mm | Close-ups (pipe bend, jar, dog) |

- **Depth of field** (subtle, §1.3):

  | Shot | Aperture |
  |---|---|
  | Wide shots | f/8 |
  | Push-ins | f/4 |
  | 50 mm close-ups | f/2.8 |
  | Rack focus | B1 and B11 |

- **Motion blur:** shutter 0.5.

### 3.4 Exposure events (shaped on the measured Cu Chi frames)
| Event | Reference signature [M] (per_frame.csv) | Bunker |
|---|---|---|
| **Blast flash** | At 0.6–0.73 s: about 4 frames of brightening (luma +8, pixels > 192 rise to 8–24%) as the fireball blooms, then a **1-frame dark punch** (−16 / −42 luma), recovering in 2–3 frames | **f52–55:** a glow on the horizon lifts luma about +8 and highlights to about 8%. **f56:** a 1-frame dark punch of about −16 luma (small and distant, so the gentler of the two). **f57–59:** recover. There is **no white frame**. |
| **Transition: fill** | 36.667 s: smoke fills the frame, +23 luma | **f1830–1838:** the white air-arrow stream fills the frame as we enter the pipe mouth (+20 to +25) |
| **Transition: dark** | 38.1 s: dip to dark, −24 luma | **f1845–1860:** inside the pipe (about −24; still ≥ 24 absolute) |
| **Transition: whip out** | 38.80–38.87 s: 2-frame motion-blurred whip, +24 / +37 | **f1870–1871:** a 2-frame blurred whip out into the warm shelter (+24, +37) |

---

## 4. Beat sheet: authored on the old VO timeline (retimed to v2)

Key words are shown as **word @ frame**. Moves are numbered **M1–M36**, with type, frames, duration and mean speed.

| # | Frames | Voice-over | Build events | Camera | Light |
|---|---|---|---|---|---|
| B1 | 1–100 | If you dig a trench in your backyard to survive a nuclear bomb, you have a shelter. | **f1 (thumbnail):** a low angle on the lawn; dad's shovel is at the top of its swing, with blue sky, the house, and the kid on a swing behind. **dig @f9:** the blade bites, a turf clod flies at the lens, and the dog digs beside him. **trench @f16:** the front slice of the yard drops away like a cut cake (f16–40); the trench extrudes down (f16–50). **nuclear @f56:** the blast signature from §3.4; a small, distant mushroom cloud rises behind the rooftops; a soft shockwave ripples the lawn and trees 6 frames later; the swing stops. The family runs and jumps in (f60–92), the kid last; the dog peeks over, then hops in. **shelter @f89:** settle. | **M1** push-in f1–12 (0.4 s, 30 %/s) at grass height; 3-frame shake on f9. **M2** pull-out and crane up f12–55 (1.4 s, 35 %/s, 4° roll, truck 10 %W/s) to the slightly high cutaway. **M3** push-in f56–90 (1.1 s, 25 %/s); rack focus to the cloud at f56 (f/2.8), back to the trench at f72. | Sun; luma about 80 |
| B2 | 101–200 | But radioactive dust falls from the sky and lands right on you. | **dust @f120:** the sky hazes and yellow-grey grains drift down across the frame. **lands @f166 / you @f190:** grains pile on the family's shoulders and on the trench floor; dad brushes his sleeve and they stick; dad pulls the dog back by the collar. | **M4** pull-out f92–160 (2.3 s, 30 %/s) with a pedestal up to the sky and 4° roll. **M5** rotation f165–200 (1.2 s, 12 °/s orbit plus a secondary push) back down to the trench. | Haze; luma about 65 |
| B3 | 201–302 | So you lay old doors across the top and pile one meter of dirt on them. | **doors @f222:** three doors arc in and slap across (f220, f229, f238). **pile @f258:** dirt pours and the mound grows (f256–300). **one meter @f263–273:** a dimension line plus the **"1 M"** stat (§6). Grains stop on the mound. | **M6** push-in f205–255 (1.7 s, 30 %/s) on the roof. **M7** orbit f260–302 (1.4 s, 12 °/s) to show the mound's depth. | — |
| B4 | 303–375 | That one meter blocks almost all the radiation. | Pale-yellow rays rain from the grains and fade layer by layer through the soil; they are **gone before the doors**. The family relaxes and the kid looks up. | **M8** push-in f303–350 (1.6 s, 20 %/s) through the mound layers; drift f350–366. | Interior; luma about 55 |
| B5 | 376–490 | But the entrance is a straight hole, and radiation shines straight in. | **entrance @f390:** a straight shaft with dirt steps at the left end. **straight in @f465–478:** rays shoot down the shaft and hit the floor beside the family; they flinch, and the kid hides behind mom. | **M9** orbit f366–430 (2.1 s, 12 °/s) to look down the shaft. **M10** push-in f436–484 (1.6 s, 35 %/s) along the rays. | — |
| B6 | 491–562 | So you dig the entrance with a sharp turn. | **dig @f517:** dad digs sideways. **sharp turn @f545:** the shaft morphs into an L (f540–560) with a clod burst. | **M11** pull-out f485–538 (1.8 s, 30 %/s, 4° roll); drift f538–563. | — |
| B7 | 563–662 | Radiation travels in straight lines, so it can't follow you around the corner. | **straight lines @f590:** rays draw as straight lines down the first leg. **corner @f654:** they hit the wall at the bend and splash; none turn the corner. | **M12** truck right f563–610 (1.6 s, 35 %W/s) along the L. **M13** orbit f620–662 (1.4 s, 15 °/s) around the bend. | — |
| B8 | 663–725 | This is a dogleg entrance. | The **peach outline** starts drawing on "This" and completes on **dogleg @f689** (f665–700) [S §6]. | **M14** pull-out f663–700 (1.2 s, 25 %/s) to frame the whole L; drift f700–716. | — |
| B9 | 726–832 | But with your whole family packed inside, the air gets hot and stuffy. | **family @f750:** mom, dad, kid and dog sit shoulder to shoulder. **hot @f801:** heat shimmer, sweat glints, mom fans herself with a paper plate, the dog pants. | **M15** push-in **pass-through** the cut face f716–770 (1.8 s, 40 %/s, 5° dutch). **M16** truck left f775–826 (1.7 s, 25 %W/s) along the family. | Amber haze; luma about 50 |
| B10 | 833–916 | So you run a pipe up to the surface and bend its end down. | **pipe @f854:** a pipe extrudes up through the mound. **surface @f870:** it breaks the lawn with a puff. **bend @f888 / down @f905:** the end curls into an inverted J. | **M17** tilt/pedestal up f826–845 (0.6 s) following the tip, plus a secondary push and 4° roll. **M18** push-in f845–890 (1.5 s, 30 %/s) on the bend; drift f890–912. | Surface haze |
| B11 | 917–1005 | Then you swing a wooden frame with plastic flaps back and forth. | **frame @f945:** a frame arcs in and hangs at the pipe end. **flaps @f973:** flaps drop in, 2-frame stagger. **back and forth @f986–998:** dad pulls the cord; the flaps open on the back-swing and close on the push. | **M19** pull-out f912–950 (1.3 s, 35 %/s) with a pedestal down through the mound. **M20** push-in f950–1005 (1.8 s, 25 %/s); rack focus dad → flaps. | Interior |
| B12 | 1006–1096 | It pushes fresh air through the shelter with no power at all. | **fresh air @f1024–1034:** white arrows stream in through the pipe and pulse through the trench **in sync with each swing**, then out the dogleg; they turn pale blue. Sweat stops and the shimmer clears. **no power @f1063:** a dead socket on the house wall (4-frame glance). | **M21** pull-out f1006–1060 (1.8 s, 30 %/s) to show the whole loop. **M22** truck left f1060–1096 (1.2 s, 30 %W/s) along the arrows. | Clears; luma about 65 |
| B13 | 1097–1150 | This is a hand air pump. | The outline draws from "This" to **hand air pump @f1119** around the frame and flaps. | **M23** orbit f1097–1125 (0.9 s, 15 °/s) around the frame; drift f1125–1145. | — |
| B14 | 1151–1250 | But it is pitch black, and the batteries die on day two. | **pitch black @f1166:** the only light is dad's flashlight. **batteries @f1200:** the beam flickers. **die @f1211:** out. **day two @f1227–1233:** a chalk "DAY 2" tally on the wall, seen in the last flicker. Only the **dog's eyes glint** (f1215–1250); the kid whispers "Dad?" (SFX). | **M24** (long creep, 1 of 2) push-in f1145–1315 (5.7 s, 9 %/s): starting on the flashlight, through the dark, onto the jar (50 mm, f/2.8 by f1245). No locked hold in the dark. | **Dark: 24–35 luma, never below 24** |
| B15 | 1251–1323 | So you push a wick into a jar of cooking oil. | **wick @f1283:** hands push a cloth wick through a tin lid, lit by the match about to strike. **jar @f1299.** **oil @f1315:** the match strikes and the wick lights; a warm pool spreads over the faces, and the kid smiles. | (M24 continues.) | Flame 2,000 K; luma about 95–104; centre − edge +45 to +74 |
| B16 | 1324–1365 | It burns for hours. | Time-lapse: a steady flame while the family's shadows shift (eat, sleep, play cards); the oil drops a little; a clock-hand shadow sweeps. | **M25** pull-out f1315–1356 (1.4 s, 25 %/s) with an 8 °/s orbit as the light spreads. | Warm |
| B17 | 1366–1442 | But anyone walking past can see the hole in your lawn. | **walking @f1381:** a neighbour with a coffee mug walks along the fence. **see @f1409 / hole @f1418:** they lean and peer at the entrance. | **M26** pull-out **pass-through** up the mound f1356–1395 (1.3 s, 35 %/s, 4° roll). **M27** pan right f1395–1440 (1.5 s, 25 %W/s) with the walker. | Day haze; luma about 75 |
| B18 | 1443–1520 | So you hide the entrance under a garden shed. | **garden shed @f1503:** the shed drops over the entrance with a bounce, a dust ring and a door creak (f1498–1512). The neighbour blinks, shrugs and walks on. | **M28** pull-out f1440–1500 (2.0 s, 25 %/s) up and back; 2-frame shake at f1503; drift f1500–1516. | — |
| B19 | 1521–1569 | But you can't go outside for water. | Below: the kid tips an empty cup, and a single drop falls. Above: the garden tap sits under falling grains. | **M29** rotation f1516–1560 (1.5 s, 12 °/s roll/orbit with a pedestal down and push) to the kid. | Warm interior |
| B20 | 1570–1662 | So you dig a pit, line it with plastic, fill it up, and cover it. | **pit @f1588:** a pit cutter digs in on the far right. **plastic @f1612:** a liner drapes in (cloth sim). **fill @f1631:** buckets pour and the level rises. **cover @f1650:** a board slides over with a thud. | **M30** **whip pan** right f1562–1595 (1.1 s, mean 45 %W/s, **peak ≥ 150 %W/s**, motion blur). **M31** pull-out f1600–1650 (1.7 s, 20 %/s): the pit beside the shelter. | Cool reflections off the water |
| B21 | 1663–1730 | And that bent air pipe? It's not a mistake. | **bent air pipe @f1677:** the camera whips back to the bend. **mistake @f1718:** the outline traces the bend (f1695–1725). | **M32** whip push-in f1655–1700 (1.5 s, mean 45 %/s, peak about 100 %/s), 50 mm; hold f1700–1730 (1.0 s, drift). | — |
| B22 | 1731–1797 | Radioactive dust is heavy, like sand. | **heavy @f1762 / sand @f1779:** slow-motion grains fall beside a pinch of beach sand, at the same speed. | **M33** orbit f1731–1797 (2.2 s, 10 °/s). | — |
| B23 | 1798–1870 | It falls down, so it can't climb up into the pipe. | **falls down @f1802–1809:** grains rain past the downward-facing mouth. **can't climb up @f1830–1848:** none enter, while white arrows flow in. **Transition** per §3.4 (fill → dark → 2-frame whip out, f1830–1872). | **M34** tilt/pedestal down f1800–1818 (0.6 s) with the grains. **M35** **pipe dive** push-in f1830–1872 (1.4 s, **peak 150–295 %/s**, motion blur). | Fill +23, dark −24, whip +24/+37 |
| B24 | 1871–2000 | Add bunk beds, a shelf of canned beans, and a dog who has already claimed the bottom bunk. | Staged in the centre of a widening frame. **bunk beds @f1875:** bunks arc in. **shelf / beans @f1899–1916:** cans pop in one by one (2-frame stagger). **dog @f1941:** the dog hops onto the bottom bunk. **claimed @f1967:** it circles and flops. **bottom bunk @f1981–1988:** dad goes to sit, and the dog gives him a look; the kid laughs. | **M36** (long move, 2 of 2) pull-out f1872–2105 (**7.8 s, 15 %/s**, 5° roll out). It starts 50 mm-close on the bottom bunk, **passes back out through the cut face**, and rises to the full cutaway at dusk. | Warm oil light; luma about 70 |
| B25 | 2001–2133 | Congratulations, you have built a backyard fallout shelter. | **Congratulations @f2004:** the shed, mound and pipe on a peaceful lawn at dusk; the shelter glows below. Sod rolls over the mound (f2004–2030). **Callback (f2040–2110):** the neighbour eyes the shed, its door creaks an inch, and they hurry off; below, the family laughs and the dog sleeps. | (M36 continues), then a hold-drift f2105–2133 (0.9 s, 1–2 %/s). | Dusk sky #2B3A55 against the orange interior (orange and teal) |

**Tally:** 36 moves. Push 11 (20.1 s), pull 11 (24.0 s), pan/truck 5 (7.1 s), tilt 2 (1.2 s), rotation 7 (10.7 s). 88.7% of the time is moving and the longest hold is 1.0 s. Retiming to v2 stretches durations by about 2.7%, so measure **after** `b_retime.py`.

---

## 5. Look: palette and light [M colour], [S §5]

### 5.1 Palette: anchored on the measured k-means clusters
| Element | Colour | Reference cluster |
|---|---|---|
| Clay subsoil (dominant) | **#6F3A25 / #7E4A33**; dark streaks **#582A19** | Cu Chi 27.4% / 13.1% / 12.2% |
| Sunlit clay on the cut face | **#B47C48 → #C8A382** | Cave 6.7% / 5.6% |
| Topsoil | **#2A1A12 → #3A2618** with root hairs | Cu Chi #2A1A12, 11.4% |
| Loam | **#635547 / #544F3C** with stones | Cave #635547; Cu Chi #544F3C |
| Deep shadow / voids | **#170F0A → #291F16** (AO in the cut voids [S §5]) | Cave 18.3% / 30.9% |
| Olive midtones (shrubs, fence shade) | **#353529** | Cu Chi 11.1% |
| Haze sky / grey | **#919597 / #5E6569** | Cu Chi 4.9% / 3.9% |
| Highlights (flame-lit faces, smoke) | **#D0C5B8 → #EDD7C4** | Cu Chi 1.1%, Cave 2.9% |
| Lawn (departure, §1.3) | **#5C9A35 / #3F7426**, ≤ 12% of pixels | — |
| Old doors | teal **#2F6F73**, red **#8E2F25**, bare wood | accents |
| Fallout grains | yellow-grey **#C9BC8A**, slightly emissive | danger code |
| Radiation rays | **#FFF2B0**, emissive, semi-transparent | danger code |
| Air arrows | **#FFFFFF** → pale blue **#BFE3FF** | [S §6] |
| Oil flame | **#FF9A3C**, 2,000 K | [S §5] |
| Outline | **#F5B88A** | [S §6] |
| Stat text | **#FFD23F** with a dark stroke | [S §6] |
| Dusk sky | **#2B3A55** | [S §5] |

### 5.2 Lights
- **Sun:** **4,300 K** (warm afternoon), elevation 45°, from camera-left/back, angle 1.5°, soft shadows [S §5]. Warmer than the old 5,200 K, so the frame median lands at **3,100–3,900 K** and R − B lands at +36 to +47.
- **HDRI:** Poly Haven, hazy rather than deep blue [S §5: blue sky shows only in the wide shots].
- **Underground:** practicals are the key (flashlight, oil flame) [S §5, §10.5]. Add a bounce from the clay and a soft fill card, plus AO in the voids.
- **Night/dark beat** in the middle (B14) is the same set relit, not a new set [S §5].
- **Finish** on orange and teal (B25) [S §5].
- **Sunlit grass** stays at luma 120–160, never above 192.

---

## 6. Effects and graphics [S §6]

| Effect | How |
|---|---|
| Dig clods and dust | A particle burst per cutter in the layer colours, plus a volumetric puff |
| Blast | The §3.4 signature: a horizon glow, the small distant cloud (volumetric), and a 1-frame dark punch. No white frame. |
| Fallout grains | Particles from a plane above the frame; emissive yellow-grey; they collide with and stick to the mound, people and lawn |
| Radiation rays | Thin emissive cylinders. Alpha falls with soil depth, so they vanish within 1 m. Full strength down the straight shaft; they splash at the bend. |
| Heat shimmer | Compositor displace, masked to the trench (f780–1040) |
| Air arrows | **Thick white bevelled 3D arrows** sliding along curves; pulse with the pump; tint shifts to pale blue |
| Pump flaps | Hinges driven by the swing angle |
| Flashlight | Spot light plus an emissive lens; noise flicker, then off |
| Oil flame | Emissive teardrop plus a point light with noise flicker; it makes a warm pool with visible falloff [S §5] |
| Water / liner | A glossy rising plane; baked cloth sim |
| **Outline** | A bevelled curve, emissive #F5B88A; Bevel End goes 0 → 1, starting on "This" and completing on the named noun |
| **Stat** | **One** stat only, **"1 M"**: bold yellow #FFD23F, dark outline, **top-centre**, scale-pop on (6 frames, 110% → 100%), shrink off. Shown f265–330. "DAY 2" is chalk on the wall (in the scene), not a stat. |
| Prop entrances | Four styles [S §6]: **arc and settle** (doors, frame, bunks, cans), **drop in** (shed), **extrude/grow** (trench, pipe, pit, water), **slide** (board). Each takes 8–14 frames with about 5% overshoot. |

---

## 7. Assets (CLAUDE.md: search → import → customise; save under `assets/bunker/`)

| Asset | Source to try | Notes |
|---|---|---|
| Dad, mom, kid, **rigged** | Mixamo, then Sketchfab rigged | Clips: dig, walk, terrified, sit idle, crouch idle, pick up item. New clips needed: jump down, rope pull, fanning, sleep, eat. |
| Neighbour, **rigged** | Mixamo | walk, look around, shrug |
| Dog, **rigged** | Sketchfab animated dog | Golden retriever or beagle; walk, idle, jump, lie down |
| House porch, fence, neighbour's house | Sketchfab / BlenderKit | Background, softly out of focus |
| Garden shed, old doors ×3 | Sketchfab / Poly Pizza / Poly Haven | Doors repainted teal, red and bare |
| Shovel, buckets, flashlight, jar, oil bottle, matches | Poly Haven / Sketchfab / Poly Pizza | — |
| Bunk bed, shelf, cans, garden tap, mug, paper plate, cards | Sketchfab / Poly Pizza | Bean can labels customised |
| Mushroom cloud | `generate_3d` or volumetric | Small and distant; no destruction |
| Grass, trees, shrubs, HDRI, soil textures | Poly Haven | Garden-green grass; layered soil |
| Font | Fredoka Bold | Captions and the stat |

**Hand-built (allowed exceptions):**
- soil block, cutters and the dogleg morph
- earth mound
- air pipe
- pump frame, if neither a library nor `generate_3d` gives a usable one
- rays, arrows, outlines, dimension line, "1 M"
- water and liner

---

## 8. Captions, sound and render

### 8.1 Captions [S §7]
- **One word at a time**, hard-swapped exactly on the spoken word, from the **v2** word timings.
- **Font:** Fredoka Bold, white, **Title Case on every word**, **55–60 px cap height**, a thin dark outline plus a soft drop shadow.
- **Position:** centred horizontally at **52% height**, fixed.
- **No** colour emphasis, emoji, pop or bounce.

### 8.2 Sound [M narration], [S §8]
- **VO:** dry and close (locked v2).
- **Bed:** a continuous low music bed plus suburban/wind ambience, wall to wall. **No section below −40 dB.** It must cover the v2 VO's 29 pauses longer than 0.25 s.
- **SFX on every build event:** shovel digs, a soft distant boom, fallout hiss, door slaps, dirt pours, Geiger clicks during the ray beats, a flap swish per swing, flashlight click and buzz, match strike, crackle, footsteps, shed thud and creak, water pour, dog pant and huff.
- **Mix:** VO about −16 LUFS; final **−15.5 ± 0.3 LUFS integrated, LRA ≤ 2 LU** (`derinkuyu/scripts/audio_mix4.py`).

### 8.3 Render
- **Engine:** EEVEE with raytracing, soft shadows, volumetrics and bloom. AgX, "Medium High Contrast". Motion blur on.
- **Process:** background `blender -b`, one process per frame, raytracing scale 2, full 1080×1920 (memory: full resolution only, render stability).
- **Output:** 16-bit PNG to `renders/final/`, in chunks.
- **Encode:** H.264 1080×1920, 30 fps, 20 Mbps, AAC 320 kbps.
- **Credits:** `CREDITS.md` (CC0 / CC-BY only).

---

## 9. Build order and measurement gates

| Step | Work | Gate |
|---|---|---|
| 1 | **Blockout:** soil, cutters, morph, mound, pipe, stand-ins. Camera keyed to M1–M36. Retime to v2; 540×960 preview. | `measure_ref.py` on the preview: **all camera rows of §1.2 inside their pass bands** (cuts, % moving, move counts and times, mean speeds, longest hold, longest move). Then **you review the timing and camera.** |
| 2 | **Assets:** family, neighbour, dog, house, fence, shed, doors and props; retarget the clips. | You approve the picks. |
| 3 | **Look dev:** soil, grass, sky, lights. Test frames: f50, f300, f800, f1220, f1320, f1850, f2100 (old-timeline numbers, retimed). | `measure_ref.py`: **all colour rows of §1.2** (luma, p05/p95, std, < 64, > 192, crushed/clipped, saturation, CCT, R − B, centre − edge), plus each frame against its §2.2 colour-script luma. Lawn ≤ 12% of pixels. |
| 4 | **Effects:** grains, rays, arrows, pump, flame, water, liner, outlines, stat, the §3.4 exposure events. | Check the f52–59 and f1830–1872 luma signatures in `per_frame.csv` against §3.4. |
| 5 | **Hook polish:** f1–100 at full quality. | You approve the hook. |
| 6 | **Render and post:** full render, captions, sound, mix, encode. | Final `measure_ref.py` on the MP4: every §1.2 row, plus loudness. Record the results next to the reference columns in `bunker/MEASURE_RESULT.md`. |
