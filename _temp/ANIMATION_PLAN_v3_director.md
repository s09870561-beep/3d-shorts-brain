# Backyard Fallout Shelter: Director's Animation Plan v3

An original shot-by-shot plan. Every camera move and every cut exists for one reason: to make the viewer *feel* the danger and then *feel* each fix win. Nothing here is copied from another channel's numbers.

- **Audio:** master VO = `vo/bunker_vo_LOCKED_v2.wav` (73.03 s, 270 words).
- **Authoring timeline:** the old VO `vo/bunker_vo_LOCKED.wav` (frames 1–2133, 30 fps, `vo/bunker_vo_LOCKED_words.json`). `scripts/b_retime.py` maps keys, NLA strips, particles **and markers** (which means the cuts too) onto v2. All frame numbers below are on the old timeline.
- **Frame for a word:** `round(t × 30) + 1`. Cuts and impacts land on the **stressed syllable**; build events start 2 frames early.
- **Format:** 1080×1920. Quality bar from CLAUDE.md: realistic soil, garden-green grass, cinematic light, depth of field, and downloaded rigged characters.
- **Decisions (approved 2026-11-26):** modern family in today's suburb; a small, distant mushroom cloud (no destruction); a golden retriever or beagle.
- Earlier versions: `_temp/ANIMATION_PLAN_v1.1_backup.md`, `_temp/ANIMATION_PLAN_v2_reference_matched.md`.

---

## 1. The idea in one line

**A family digs down to survive, and the camera digs with them.** The film starts on the bright surface, sinks into the earth as the shelter grows, goes completely black at its lowest point, and in the last shot rises back up out of the ground into a calm dusk. That down-and-back-up arc is the whole film.

---

## 2. Camera language: the rules this film follows

### 2.1 Three camera "voices"
Each shot belongs to exactly one voice, and the viewer learns to read them without being told.

| Voice | Job | How it behaves |
|---|---|---|
| **The Ledger** (objective) | Shows *progress*: what the shelter has now | One fixed hero angle on the cut-away backyard (35 mm, about 20° high, slightly off-centre). It returns after each fix, always from the **same position**, so the viewer sees the shelter grow like a time-lapse diagram. It moves only with slow, calm pushes. |
| **The Body** (subjective) | Makes the viewer *feel* the problem | Inside the trench at eye level or lower. It uses long lenses for claustrophobia and wide lenses for threat, and has the only organic, breathing drift in the film. |
| **The Force-cam** (invisible physics) | Makes *invisible things visible*: radiation, air, dust | Rides alongside a ray, the pipe tip, the airflow or a grain. Speed and direction come from the force itself: rays are fast and straight, air is pulsing, dust is slow and heavy. |

**Rule:** problems are shown in **Body** shots. Fixes are built in **Ledger** or **Force-cam** shots. The cut from Body to Ledger is the "relief" moment of each loop.

### 2.2 Direction means something
- **Looking up from inside** = exposure. The sky is the enemy (S6, S8, S30).
- **Looking down from outside** = being watched or discovered (S31, S33).
- **Camera sinking** = getting safer. **Camera rising** = threat, or final triumph (S49 only).

### 2.3 Lens is pressure
| Lens | Feeling | Used for |
|---|---|---|
| 18–24 mm | Awe, threat, space | Sky from the trench, the ray beam, the opening crane |
| 35 mm | Neutral truth | The Ledger |
| 50 mm | Intimacy | Hands, faces, the flame, the dog |
| 85 mm | Claustrophobia | The packed heat beat |
| 135 mm | Compression | The distant cloud made to feel close |
| 100 mm macro | Wonder | Dust vs sand |

**Depth of field:** the Ledger is deep (f/8) so it reads like a diagram. Body shots are shallow (f/2–2.8). Rack focus is only used to move the viewer's attention between two story points.

### 2.4 Cut grammar
Every cut is one of these six types. There are no "just because" cuts.

| Cut | When | Examples |
|---|---|---|
| **Cut on the word** | The stressed syllable of a key noun | most cuts |
| **Cut on action** | Mid-movement, so the motion carries across | jumping into the trench, the shed landing |
| **Object wipe** | Something covers the lens, and we cut while it is covered | turf clod (S1), the last door (S8), the pit board (S39) |
| **Smash cut** | Shock: from motion or noise to stillness | "die" → black (S27); warm interior → harsh daylight (S30) |
| **Match cut** | Same shape or motion in a new place | sky rectangle → door rectangle; the swinging frame → pulsing arrows |
| **Reaction cut** | Comedy needs a separate shot for the reaction | the neighbour's shrug (S34), the dog's side-eye (S47) |

- **Sound leads picture.** The next shot's sound starts 4–6 frames before its cut, as a J-cut.

### 2.5 Rhythm curve
| Act | Frames | Average shot length | Feel |
|---|---|---|---|
| I: Threat | 1–375 | about 1.2 s | Fast, jolting, a hook in every second |
| II: Fixes | 376–1150 | about 2.0 s | Problem/fix loops; the Ledger gets room to breathe |
| III: Dark and hidden | 1151–1662 | mixed: 1.3 s of black, a locked time-lapse, a quick-cut montage | The emotional low point, then comedy |
| IV: Reveal and home | 1663–2133 | two long takes as bookends | Release |

- **Contrast rule:** the longest take always follows the fastest cutting. The black hold follows the busy pump; the time-lapse follows the flame; the final crane follows the dog gag.
- **Stillness is rationed:** the film has exactly **one locked-off shot** (S29, the time-lapse) and **one hold on black** (S27). Every other shot breathes or moves.

### 2.6 Colour code
| Colour | Meaning |
|---|---|
| **Yellow-grey** | Danger (grains, rays, haze). Used for nothing else. |
| **Warm orange** | Safety (the flame, the shelter, the glowing doorway at the end) |
| **White → pale blue** | Fresh air |

---

## 3. Shot list

**49 shots.** The voice is marked as **[L]** Ledger, **[B]** Body or **[F]** Force-cam. Captions sit at 52% height, so focal action stays out of the 46–60% band.

### ACT I: THE THREAT (f1–375)

| Shot | Frames | VO / key words | Picture | Camera / lens | Cut out |
|---|---|---|---|---|---|
| **S1** [B] | 1–15 | "If you **dig**@9…" | **Frame 1 is the thumbnail:** grass-level ECU, the shovel blade at the top of its swing against blue sky. On f9 the blade bites the turf and a clod flies straight at the lens. | 24 mm, grass height, slow push; 3-frame shake on the bite | **Object wipe**: the clod hits the lens |
| **S2** [L] | 16–52 | "…a **trench**@16 in your backyard…" | The yard's front slice drops away like a cut cake, revealing the soil layers. The trench extrudes down. The kid is on the swing and the dog digs beside dad, copying him. | Crane up and back from close to the full Ledger frame. This is the first time we see it, while the world is still safe. | Cut on the word |
| **S3** [B] | 53–64 | "…to survive a **nuclear**@56…" | CU on the kid at the top of the swing. Her face turns as a horizon glow washes over it, and the swing loses rhythm. | 50 mm f/2, locked to the swing's arc | Cut on her look |
| **S4** [B] | 65–78 | "…bomb…" | A small mushroom cloud far beyond the rooftops, with the family's house tiny in the foreground. Six frames later a soft shockwave rolls through the trees toward the camera. | **135 mm** compression makes a distant cloud feel close; static frame, and the wave hits the camera with a 2-frame shake | Cut on the wave impact |
| **S5** [L→top] | 79–100 | "…you have a **shelter**@89." | **Top-down:** the family sprints and drops into the trench (cut on action across the jumps). The dog peeks over the edge, then hops in last. | Overhead (the "map" view = vulnerable), slight rotation | Cut on the dog's landing |
| **S6** [B] | 101–150 | "But radioactive **dust**@120 falls from the sky…" | **From the trench floor looking up:** a rectangle of sky framed by the trench walls. It hazes yellow-grey and the grains start drifting down toward the lens. | 18 mm straight up; very slow push toward the sky; the walls loom | Cut on a grain hitting the lens |
| **S7** [B] | 151–200 | "…and **lands**@166 right on **you**@190." | CU on dad's shoulder as the grains land; he brushes and they stick. Rack focus to the dog sniffing a grain, and dad pulls it back by the collar. The kid shrinks. | 50 mm f/2.8, slow lateral drift, one rack | Cut on the word |
| **S8** [B] | 201–240 | "So you lay old **doors**@222 across the top…" | **The same upward view as S6 (match):** the doors slam across the sky one by one (f220, f229, f238). Each slap kills a third of the light, with dust shaking down. | 18 mm up, locked position; a hit-shake on each door | **Object wipe**: the third door closes the frame to black |
| **S9** [L] | 241–302 | "…and **pile**@258 **one meter**@263 of dirt on them." | **Ledger returns:** the mound grows as dirt pours from dad's shovel. A dimension line draws with a **"1 M"** label (f263–330). Grains bounce off the mound. | The Ledger angle, slow push | Cut on the word |
| **S10** [F] | 303–375 | "That one meter **blocks**@329 almost all the radiation." | **Ray-cam:** the camera rides down beside one pale-yellow ray through the soil layers. The ray dims layer by layer and dies before the doors. The camera keeps sinking and settles on the kid looking up, calm. | One vertical descent through the cut face, slowing as the ray dies. This is the first "sinking = safe" move. | Cut on the kid's breath |

### ACT II: THE FIXES (f376–1150)

| Shot | Frames | VO / key words | Picture | Camera / lens | Cut out |
|---|---|---|---|---|---|
| **S11** [L] | 376–430 | "But the **entrance**@390 is a straight hole…" | The straight entrance shaft digs in at the left end of the trench, with dirt steps. | The Ledger angle, push toward the shaft | Cut on the word |
| **S12** [B] | 431–490 | "…and radiation shines **straight in**@465." | **Low inside the trench, looking up the shaft:** a hard beam of rays pours down like a spotlight and hits the floor at the kid's feet. She hides behind mom. | 21 mm, low angle, so the beam towers. Slow push into the beam. | Cut on the flinch |
| **S13** [F→top] | 491–562 | "So you **dig**@517 the entrance with a **sharp turn**@545." | **Top-down "blueprint" view:** the straight shaft refills and the L carves in. Clods burst. | Overhead. The camera **rotates 90° with the turn**, so the move itself draws the corner. | Cut on the word |
| **S14** [F] | 563–620 | "Radiation travels in **straight lines**@590…" | Low side view: rays streak down the first leg of the L as straight lines. | **Ray-cam** tracking beside one ray at its speed, perfectly straight with no easing (this film's "machine" motion) | Continuous to S15 |
| **S15** [F→B] | 621–662 | "…so it can't follow you around the **corner**@654." | The ray hits the bend wall and splashes. **The camera stops dead with it, then gently peeks around the corner** to find the family safe in the warm dark. | Hard stop on impact, then a soft curved move: the machine motion becomes human motion | Cut on the word |
| **S16** [L] | 663–725 | "This is a **dogleg**@689 entrance." | **Ledger:** the peach outline draws around the L, starting on "This" and completing on "dogleg". | The Ledger angle, slow push | Cut on the word |
| **S17** [B] | 726–790 | "But with your whole **family**@750 packed inside…" | Profile line of faces shoulder to shoulder (dad, mom, kid, dog), compressed. | **85 mm** slow lateral truck across the faces: the walls feel like they are closing in | Cut on action (mom wipes her brow) |
| **S18** [B] | 791–832 | "…the air gets **hot**@801 and stuffy." | ECU: a sweat drop runs down dad's temple, with heat shimmer. Quick inserts: mom fans with a paper plate, the dog's panting tongue, the kid wilting. | 50 mm inserts, 10–14 frames each, **cutting faster and faster** | Cut on the pant |
| **S19** [F] | 833–916 | "So you run a **pipe**@854 up to the **surface**@870 and **bend**@888 its end **down**@905." | **Pipe-cam, one take:** the camera rides up beside the pipe tip as it extrudes through the soil layers, bursts through the lawn into daylight, and arcs over the top as the end curls 180°. It ends looking into the downward mouth. | One rising take; the first upward move that means *hope* rather than threat | Cut on the soil puff |
| **S20** [B] | 917–960 | "Then you swing a wooden **frame**@945…" | Inside, MS: the wooden frame arcs in and hangs from the beam at the pipe end. Dad grabs the cord. | 35 mm, slight push | Cut on the grab |
| **S21** [B] | 961–1005 | "…with plastic **flaps**@973 **back and forth**@986." | The flaps drop in one by one, then dad swings the frame. The flaps fold open and closed. | **Swing-cam:** the camera is mounted on the frame for two swings, so the world rocks | **Match cut**: on the swing's peak, cut to S22 |
| **S22** [L] | 1006–1062 | "It pushes **fresh air**@1024 through the shelter…" | **Ledger, wide:** white arrows stream down the pipe and pulse through the trench **in sync with each swing**, then out the dogleg, fading to pale blue. The shimmer clears. | The Ledger angle, locked framing while the arrows sell the motion; a 1%/s drift | Cut on the word |
| **S23** [B] | 1063–1070 | "…with **no power**@1063…" | Dry gag insert: a dead power socket on the house wall. Nothing happens. | 50 mm, static, 8 frames | Cut on the word |
| **S24** [B] | 1071–1096 | "…at all." | MS: the family is relieved. The kid breathes in the cool air and the dog's tongue goes back in. | 35 mm, slow pull-back | Cut on the exhale |
| **S25** [L hero] | 1097–1150 | "This is a **hand air pump**@1119." | The pump, still swinging; the outline draws around it. | **Low hero angle** (the only low hero shot of an object), slow orbit | Continuous into S26 |

### ACT III: DARK AND HIDDEN (f1151–1662)

| Shot | Frames | VO / key words | Picture | Camera / lens | Cut out |
|---|---|---|---|---|---|
| **S26** [B] | 1151–1210 | "But it is **pitch black**@1166, and the **batteries**@1200…" | Only dad's flashlight lights the trench. The beam flickers from f1200. On the last flicker, a chalk "DAY 2" tally shows on the wall. | 35 mm with **handheld breathing drift**, the only handheld in the film (fear) | **Smash cut on "die"**@1211 |
| **S27** | 1211–1250 | "…**die**@1211 on **day two**@1227." | **Pure black.** At f1225 two tiny catch-lights open: the dog's eyes. The kid whispers "Dad?" under the VO. | No camera. This is the film's lowest point. | Cut on the match-strike sound (J-cut) |
| **S28** [B] | 1251–1323 | "So you push a **wick**@1283 into a **jar**@1299 of cooking **oil**@1315." | Black, then a match flares and lights only the hands pushing a cloth wick through a tin lid and setting the jar down. On "oil" the wick takes, and warm light **blooms across the family's faces**. The kid smiles for the first time. | 50 mm f/2, a slow pull-back that is *revealed by the light itself* | Cut on the bloom peak |
| **S29** [L] | 1324–1365 | "It burns for **hours**@1350." | **The one locked-off shot:** a wide interior time-lapse. The flame stays steady while the family's shadows flicker through eating, sleeping and cards. The oil level drops and the dog changes spot three times. | Locked. Stillness = time passing. | **Smash cut** to harsh daylight |
| **S30** [B] | 1366–1405 | "But anyone **walking**@1381 past…" | **From the open entrance looking up:** bright sky and a fence line; a pair of feet and a coffee mug walk past the edge. | 21 mm looking up; the sky as enemy again | Cut on the stop |
| **S31** [B] | 1406–1442 | "…can **see**@1409 the **hole**@1418 in your lawn." | Over the neighbour's shoulder: they lean over the hole and peer down. Reverse shot (f1430–1442): dad and kid freeze below, looking up. | 50 mm looking down (being watched), then the reverse looking up | Cut on the freeze |
| **S32** [L-ext] | 1443–1497 | "So you **hide**@1469 the entrance under a…" | Exterior at eye level: the neighbour is still peering. A shed's shadow grows over them. | 35 mm, slow pull-back | Cut on action as the shed falls |
| **S33** [top] | 1498–1512 | "…**garden shed**@1503." | **Top-down:** the shed drops into frame onto the entrance. Impact, a dust ring, the door creaks. | Overhead, 3-frame impact shake | Cut on the dust |
| **S34** [B] | 1513–1520 | (tail) | **Reaction:** the neighbour blinks, shrugs, sips coffee and walks out of frame. | 50 mm MCU, static | Cut on the exit |
| **S35** [B] | 1521–1549 | "But you can't go **outside**@1542…" | Inside CU: the kid tips an empty cup, and one last drop falls slowly. | 50 mm f/2 | Cut on the drop |
| **S36** [B] | 1550–1569 | "…for **water**@1558." | Exterior insert: the garden tap stands under falling grains, close but unreachable. | 85 mm, static | Cut on the word |
| **S37** [top] | 1570–1600 | "So you dig a **pit**@1588…" | **Process montage, cut on every verb.** Top-down: the pit carves in on the far right. | Overhead | Cut on the verb |
| **S38** [B] | 1601–1625 | "…line it with **plastic**@1612…" | A blue-grey liner billows and drapes in. | Low, inside the pit looking up | Cut on the verb |
| **S39** [B] | 1626–1662 | "…**fill**@1631 it up, and **cover**@1650 it." | Water-level camera: buckets pour and the water rises to the lens. On "cover" the board slides over the top. | Camera at the water surface | **Object wipe**: the board closes over the lens |

### ACT IV: REVEAL AND HOME (f1663–2133)

| Shot | Frames | VO / key words | Picture | Camera / lens | Cut out |
|---|---|---|---|---|---|
| **S40** [L→F] | 1663–1730 | "And that **bent air pipe**@1677? It's not a **mistake**@1718." | Out of the board's black, the Ledger is wide. **Snap zoom** (the film's only one) onto the pipe bend on "bent", then a slow orbit as the outline traces the bend. | 35 → 85 mm snap over 6 frames; the question mark made visual | Cut on the word |
| **S41** [F] | 1731–1797 | "Radioactive dust is **heavy**@1762, like **sand**@1779." | **Macro slow motion:** dust grains tumble beside a pinch of beach sand. They fall side by side at the same speed. | 100 mm macro, f/2.8, 25% time; slow orbit | Cut on the grains hitting the ground |
| **S42** [F] | 1798–1829 | "It **falls down**@1802, so it can't climb **up**…" | Low under the pipe mouth: grains rain straight past it, none enter, and clean white arrows flow in. | 24 mm looking up at the mouth | Continuous into S43 |
| **S43** [F] | 1830–1872 | "…into the pipe." | **The big transition, one take:** the camera dives into the pipe mouth with the arrows, races down through the dark pipe (motion blur), and bursts out into the warm shelter. | Accelerating push; dark inside, a whip of light on exit | Continuous into S44 |
| **S44** [B] | 1873–1940 | "Add **bunk beds**@1875, a **shelf**@1899 of canned **beans**@1916…" | Bursting out of the pipe, the camera glides through the shelter as bunks arc in and settle and cans pop onto the shelf one by one. | Fluid glide at 35 mm, landing on the bottom bunk | Cut on action (the dog jumping) |
| **S45** [B] | 1941–1980 | "…and a **dog**@1941 who has already **claimed**@1967…" | The dog hops onto the bottom bunk, circles three times and flops. | Dog-height MS, 50 mm, slight push | Cut on the word |
| **S46** [B] | 1981–1988 | "…the **bottom**…" | Dad goes to sit down on the bunk. | 35 mm MS | Cut on action, mid-sit |
| **S47** [B] | 1989–1996 | "…**bunk**." | **Reaction:** CU of the dog, side-eye, not moving. Hold. | 50 mm, static | Cut on the kid's laugh (J-cut) |
| **S48** [B] | 1997–2003 | (laugh) | CU: the kid laughs. Mom laughs. | 50 mm | Cut on the word |
| **S49** [L-final] | 2004–2133 | "**Congratulations**@2004, you have built a backyard fallout shelter." | **The bookend, one long take.** From the laughing family the camera rises **up and out through the cut face**, through the soil layers (the path of S10 in reverse) and up into a calm **dusk**. It settles on **the Ledger angle one last time**, now complete: the shed, the grassed-over mound, the pipe and the shelter glowing orange below. The sod rolls over the mound (f2004–2030). **Callback (f2040–2110):** the neighbour walks past, eyes the shed, its door creaks an inch, and they hurry off. Below, the family laughs and the dog sleeps. | Slow rising crane and pull-out, 50 → 35 mm, with a gentle 5° roll that settles level. Hold the last 1 s on a slow drift. | End. **The last frame is the second thumbnail.** |

---

## 4. Light and colour story

| Frames | State | What it means |
|---|---|---|
| f1–55 | Clean sun, garden green, blue sky | Normal life |
| f56–64 | Horizon glow on the kid's face, then a 1-frame darken | The world changes |
| f101–300 | Sky drains to yellow-grey haze | Danger is everywhere |
| f300–720 | Cool, low-key interior with rim light on the faces | Hiding, uncertain |
| f726–832 | Amber, airless; shimmer | Suffocating |
| f1006–1150 | Clears, with a slightly cooler fill | Breathing again |
| f1151–1250 | Flashlight only → **total black** | The lowest point |
| f1251–1365 | **Flame bloom**, warm faces | Hope, home |
| f1366–1569 | Harsh flat daylight outside, warm inside | Exposure vs safety |
| f1873–2003 | Warm oil light, cosy | Home |
| f2004–2133 | **Dusk:** teal-blue sky #2B3A55 over the orange-glowing shelter | Peace: the danger colour is gone from the world |

**Lights:**
- **Sun:** warm afternoon, about 4,300 K, 45°, from camera-left/back, soft shadows.
- **Sky:** Poly Haven HDRI.
- **Inside:** practicals are the key light (flashlight, flame), plus clay bounce and a faint rim, so faces always separate from the soil.

---

## 5. Set (unchanged dimensions)

| Element | Size / position |
|---|---|
| Soil block | 18 m (X) × 7 m deep × 10 m; cut plane at Y = 0; lawn at Z = 0 |
| Layers | 0 to −0.3 m: turf and topsoil with roots. −0.3 to −1.5 m: loam with stones. Below that: clay. Moisture darkening and displacement on the cut face. |
| Trench | 4.5 × 1.2 × 1.9 m deep |
| Roof | 3 old doors (teal, red, bare wood) and a 1.0 m mound |
| Entrance | A straight 0.8 m shaft that morphs into an L (1.5 m, then a 90° turn) |
| Air pipe | Ø 0.15 m, 1.4 m above the lawn, with a 180° bent end |
| Pump | 1.0 × 0.7 m frame with 8 flaps, swinging ±25° |
| Pit | 1 m cube, 2.5 m right of the trench; liner and board |
| Shed | about 2.0 × 2.5 m |

**Digging:** boolean cutters, extruded over 8–20 frames, each with a clod burst, a dust puff and a shovel sound. The dogleg is a morph: the straight cutter refills while the L cutter carves in.

---

## 6. Animation acting rules

- **Anticipation:** 3–6 frames before every entrance. **Overshoot:** about 5%, settling in 4–6 frames. **Arcs** for every flying prop.
- **Impact frame = cut frame = sound frame**, on the stressed syllable.
- **Characters always act, never pose:**
  - dad works
  - mom protects the kid
  - the kid reacts (fear → smile → laugh)
  - the dog copies dad, then steals the bunk
- **Overlapping action:** pump flaps staggered by 2 frames; the dog's ears and tail lag; grass ripples after the shockwave.

---

## 7. Effects and graphics

| Effect | Notes |
|---|---|
| Fallout grains | Emissive yellow-grey particles that stick on contact |
| Radiation rays | Emissive straight lines; they fade through the soil and splash at the bend |
| Air arrows | Thick white bevelled 3D arrows that pulse with the pump and turn pale blue |
| Outline | Peach #F5B88A bevelled curve that draws on from "This is a…" to the named noun |
| "1 M" | A dimension line plus a bold yellow label, the only on-screen number |
| Heat shimmer | Compositor displace, masked to the trench |
| Flame / flashlight | Emissive plus a point/spot light, with noise flicker |
| Water / liner | A rising glossy plane; a baked cloth sim |
| Macro slow motion (S41) | Particle time scale 0.25 for that shot only |
| Snap zoom (S40) | A 6-frame focal-length key, 35 → 85 mm, with a motion-blur spike |
| Pipe dive (S43) | Camera on a curve through the pipe; motion blur; exposure dip inside |

---

## 8. Building the cuts in Blender

- **One camera object per shot** (`CAM_S01` … `CAM_S49`), switched by **timeline markers bound to cameras** (`marker.camera`). `b_retime.py` already remaps markers, so the cuts follow the v2 VO automatically.
- **Continuous shots** share a single camera: S14→S15, S25→S26, S42→S43→S44.
- **Inherited motion:** each new camera starts with its own move already under way, never from rest, except S29 (locked) and the black hold.
- **Repeating the Ledger:** one `CAM_LEDGER` base transform. Ledger shots are copies of it that add only their own small push, so the angle matches exactly every time it returns.
- **Cutaway visibility:** per-camera hide/show for foreground walls is keyed on the cut frames, so the Body shots inside the trench have walls and the Ledger shots show the open slice.

---

## 9. Assets (CLAUDE.md: search → import → customise; save to `assets/bunker/`)

- **Rigged characters:**
  - **Family:** dad, mom and kid, from Mixamo or Sketchfab rigged.
  - **Clips:** dig, walk, run, jump down, sit, fan, rope-pull, flinch, laugh, sleep, eat.
  - **Neighbour:** rigged, with walk, lean and peer, shrug, sip.
  - **Dog:** a rigged golden retriever or beagle, with walk, jump, dig, circle, lie down and pant.
- **Props:** house porch, fence, shed, 3 old doors, shovel, buckets, flashlight, jar, matches, bunk bed, shelf, cans, garden tap, coffee mug, paper plate, cards, power socket.
- **Nature:** Poly Haven grass scatter, trees, shrubs, HDRI and soil textures; the cloud from a volumetric sim or `generate_3d`.
- **Hand-built (allowed):** soil block and cutters, mound, pipe, rays, arrows, outlines, the "1 M" label, water and liner.

---

## 10. Sound (it carries half the storytelling)

- **J-cuts everywhere:** the next shot's sound arrives 4–6 frames before the picture.
- **Silence as a weapon:** the music bed drops out on the black hold (S27), leaving only room tone, the dog's breathing and the kid's whisper. The match strike is the loudest small sound in the film.
- **SFX on every impact:**
  - shovel bite and the turf clod hitting the lens
  - a distant low boom
  - fallout hiss
  - three door slaps, each muffling the outside a step more
  - Geiger clicks during the ray shots, stopping dead at the bend
  - a flap swish per swing
  - flashlight buzz, click
  - match strike, flame crackle
  - footsteps on grass
  - shed thud and door creak
  - water pour
  - dog pant and huff
- **Music:**
  - tense and sparse in Act I
  - building rhythmically through the fixes (Act II)
  - gone in the dark
  - warm theme from the flame onward
  - full but gentle under the final crane
- **Mix:** VO on top and always clear; final about −15.5 LUFS integrated, narrow loudness range (`derinkuyu/scripts/audio_mix4.py`).
- **Captions:** one word at a time, hard swap on each word, Fredoka Bold white with a dark outline, centred at 52% height.

---

## 11. Render

- **Engine:** EEVEE with raytracing, soft shadows, volumetrics and bloom. AgX, "Medium High Contrast". Motion blur on.
- **Process:** background `blender -b`, one process per frame, raytracing scale 2, **full 1080×1920 always**.
- **Output:** 16-bit PNG in chunks; encode to H.264 30 fps, 20 Mbps, AAC 320 kbps.
- **Credits:** `CREDITS.md`, CC0 / CC-BY only.

---

## 12. Build order and reviews

| Step | Work | Review |
|---|---|---|
| 1 | **Animatic:** grey stand-ins, all 49 cameras and their markers, retimed to v2, with VO. 540×960 EEVEE preview. | **You review the story, cuts and rhythm.** This is where the film is made. |
| 2 | **Assets:** characters, dog, props; retarget the clips. | You approve the picks. |
| 3 | **Acting pass:** character performances for every Body shot. | You review the performances. |
| 4 | **Look dev:** soil, grass, sky, lights; test one frame from each act. | You review the look. |
| 5 | **Effects:** grains, rays, arrows, flame, water, outlines, transitions. | — |
| 6 | **Hook polish:** S1–S5 at full quality. | You approve the hook. |
| 7 | **Render and post:** full render, sound design, mix, captions, encode. | Final watch on a phone. |
