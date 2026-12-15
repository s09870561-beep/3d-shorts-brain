# Backyard Fallout Shelter: Complete Animation Plan (v4)

This is the full build document for the bunker reel: the story, every shot, every camera, every performance, light, effect and sound, the scripts that build them, and the review gates. Everything can be built directly from this file.

Earlier versions are in `_temp/`: `ANIMATION_PLAN_v1.1_backup.md`, `..._v2_reference_matched.md`, `..._v3_director.md`.

---

## 0. Fixed facts

| Item | Value |
|---|---|
| VO master | `vo/bunker_vo_LOCKED_v2.wav`: 73.03 s, 270 words, ends at 71.16 s |
| Authoring timeline | Old VO `vo/bunker_vo_LOCKED.wav`, **frames 1–2133 @ 30 fps**. Every frame number in this file is on this timeline. `scripts/b_retime.py` maps keys, NLA strips, particles and **markers** (that is, the cuts) onto v2, which comes to about 2191 frames. |
| Word → frame | `round(t × 30) + 1`. Impacts, cuts and SFX land on the word's frame; build motion starts 2 frames before it. |
| Output | 1080×1920, full resolution, EEVEE, background `blender -b`, one process per frame (memory: render stability) |
| Units | Metres. The **cut face is the plane Y = 0** (the camera side is −Y). The **lawn is Z = 0**. The trench floor is **Z = −1.9**. |
| Decisions | A modern family in today's suburb; a small, distant mushroom cloud (no destruction); a golden retriever or beagle |

### 0.1 Key word frames (old timeline)
dig 9 · trench 16 · nuclear 56 · shelter 89 · dust 120 · lands 166 · you 190 · doors 222 · pile 258 · one-meter 263/273 · blocks 329 · entrance 390 · straight-in 465/478 · dig 517 · sharp-turn 545/551 · straight-lines 590 · corner 654 · dogleg 689 · family 750 · hot 801 · pipe 854 · up 859 · surface 870 · bend 888 · down 905 · frame 945 · flaps 973 · back-and-forth 986–998 · fresh-air 1024/1034 · no-power 1063/1071 · hand-air-pump 1119/1128/1135 · pitch-black 1166/1175 · batteries 1200 · die 1211 · day-two 1227/1233 · wick 1283 · jar 1299 · oil 1315 · hours 1350 · walking 1381 · see 1409 · hole 1418 · lawn 1434 · hide 1469 · garden-shed 1503/1509 · outside 1542 · water 1558 · pit 1588 · plastic 1612 · fill 1631 · cover 1650 · bent-air-pipe 1677/1683/1689 · mistake 1718 · heavy 1762 · sand 1779 · falls-down 1802/1809 · can't-climb-up 1830/1839/1843 · pipe 1857 · bunk-beds 1875/1881 · shelf 1899 · canned-beans 1910/1916 · dog 1941 · claimed 1967 · bottom-bunk 1981/1988 · Congratulations 2004 · shelter 2072

---

## 1. Story and direction

### 1.1 The idea
**A family digs down to survive, and the camera digs with them.** The film opens on a bright lawn, sinks into the earth as the shelter grows, hits total black at its lowest point, and in the final shot rises back out of the ground into a calm dusk.

### 1.2 Characters and arcs
| Character | Arc |
|---|---|
| **Dad** (the builder) | Every fix comes from his hands. He is calm, always working. |
| **Mom** (the protector) | Always between the danger and the kid |
| **Kid** (the audience's heart) | Frightened by the grains → hides from the beam → wilts in the heat → **first smile at the flame** → laughs at the dog |
| **Dog** (the running gag) | Digs beside dad, copying him → sniffs a grain and gets pulled back → pants → eyes glint in the dark → **steals the bottom bunk** |
| **Neighbour** (the callback) | Peers at the hole → shrugs at the shed → at dusk eyes the shed again; it creaks and they hurry off |

### 1.3 Three camera voices
| Voice | Job | Behaviour |
|---|---|---|
| **Ledger [L]** | Shows progress | A fixed hero angle on the cut-away yard. It returns after every fix from **exactly the same transform**, so the shelter visibly grows. It only makes calm pushes. |
| **Body [B]** | Makes you feel the problem | Inside the trench at eye level or lower; long lens for claustrophobia, wide lens for threat; handheld only in the dark |
| **Force-cam [F]** | Makes physics visible | Rides along with a ray, the pipe tip, the air or a grain. Rays move with *linear, machine* motion; air pulses; dust is slow and heavy. |

**Rule:** problems are shown in Body shots; fixes land in Ledger or Force-cam shots. The cut from Body to Ledger is the relief beat of each loop.

### 1.4 Direction, lens and cuts
- **Direction:** looking **up** from inside = exposed. Looking **down** from outside = being watched. The camera **sinking** = safer. The camera **rising** = threat, except in S49, where it means triumph.
- **Lenses:**

  | Lens | Use |
  |---|---|
  | 18–24 mm | Threat and space |
  | 35 mm | Truth (the Ledger) |
  | 50 mm | Intimacy |
  | 85 mm | Claustrophobia |
  | 135 mm | Compression (the cloud) |
  | 100 mm macro | Wonder |

- **Cuts:** each cut is one of six types:
  - **on the word:** on the key noun
  - **on action:** mid-movement
  - **object wipe:** a clod, door or board covers the lens
  - **smash cut:** to black or to harsh daylight
  - **match cut:** same shape or motion in a new place
  - **reaction cut:** a separate shot for the comedy reaction
- **Sound leads picture:** the incoming shot's audio starts **5 frames early** (a J-cut).
- **Rhythm:**
  - Act I averages about 1.2 s per shot.
  - Act II about 2 s.
  - Act III has the black hold, a locked time-lapse and a quick montage.
  - Act IV is two long takes.
  - The longest take always follows the fastest cutting.
  - The film has **one** locked-off shot (S29) and **one** black hold (S27).
- **Colour code:**

  | Colour | Meaning |
  |---|---|
  | Yellow-grey | Danger, and nothing else |
  | Warm orange | Safety |
  | White → pale blue | Fresh air |

### 1.5 Frame layout (vertical phone)
- **Captions** sit at **72% height** (the lower third, above the Shorts UI), one word at a time.
- **Keep clear:** the 66–78% band (captions) and the bottom 20% (Shorts UI).
- **Focal action** goes in the **12–62% zone**.
- **Ledger composition:** the lawn line at about 33% from the top; the trench at about 33–47%; plain deep soil fills behind the captions, which keeps them very readable.

---

## 2. World

### 2.1 What already exists (`scripts/b_blockout.py` plus layers)
| Object | Position / size |
|---|---|
| `SoilBlock` with `Layer_topsoil` / `Layer_loam` / `Lawn` | x −20..20, y 0..14, z −7..0; Boolean Difference with collection `CUTTERS` |
| `YardSlice` | The front slice that drops away f16–40 |
| `CUT_trench` | x −2.0..2.5, y 0..1.2, z −1.9..0.1; digs f16–50 |
| Straight entrance | The roof gap at x −2.0..−1.2 (no door). `Door_plug` closes it at f538–553; `Mound_plug` f550–566. |
| `CUT_dogleg_shaft` / `CUT_dogleg_passage` | Shaft x −4.5..−3.7 (f517–540); passage x −3.7..−2.0, z −1.9..−0.75 (f538–560) |
| `Door_0..3` | Land at f220/226/232/238 → **retime to 220/229/238** (three slaps plus the 4th door with the 3rd) |
| `Mound` | x −1.5..2.8; grows f256–300 |
| `Pipe_vertical` / `Pipe_bend` / `Pipe_mouth` | x 2.2, y 0.08; extrudes f852–876, bends f886–900; mouth at (2.5, 0.08, 1.55) |
| `Pump_frame` plus 4 flaps | Pivot (1.65, 0.27, −0.05); flies in f940–948, flaps from f973, swings ±25° every 10 frames from f986 |
| `CUT_water_pit`, `Pit_liner`, `Pit_water`, `Pit_board` | x 5..6; dig f1582–1598, liner 1610, water 1630–1646, board 1647–1662 |
| `GardenShed` | x −5.2..−3.0, over the shaft; drops f1495–1514 |
| `BunkBed_lower/upper`, `Shelf`, `BeanCan_0..5`, `Crate`, `OilJar` | Bunks x −1.9..−0.1; jar at (0.6, 0.8, −1.42) |
| Backdrop | House x −12..−3.5, y 9–17; porch; fence at y 20; neighbour's house x 14–24, y 24–32; 5 trees; swing seat at (4.2, 6.45) |
| `MushroomCloud` | At (55, 420); grows f56–120, fades f280–310 |
| Cast (`b_cast.py`) | DAD, MOM, KID, NEIGHBOUR (rigged) and DOG from `assets/bunker/bunker_assets.blend` |
| Look (`b_look.py`) | Layered soil material, Poly Haven grass scatter, HDRI |

### 2.2 Set changes this plan needs (`b_set2.py`, new)
| # | Change | Why |
|---|---|---|
| 1 | Extend `SoilBlock` and the layer skins down to **z −14** | The Ledger's lower frame must never see under the block |
| 2 | **`FACE_CAP`**: a soil slab x −6..7, y −1.2..0, z −2..0, keyed visible only on Body shots inside the trench | Inside shots need a closed fourth wall, e.g. the sky rectangle in S6/S8 |
| 3 | **`Pipe_inner`**: a hollow tube along the pipe path, with an inside surface (dark plastic plus a faint ring texture) | The S43 dive flies inside the pipe |
| 4 | **Distant rooftops**: 6 instanced roofs (reusing the neighbour-house asset) at y 80–140, along the bearing from (4, 6) to the cloud | The S4 foreground for the 135 mm cloud shot |
| 5 | **Power socket** on the house back wall at (−8.0, 9.0, 0.45); **garden tap** at (−5.0, 9.0, 0.5) | S23 and S36 |
| 6 | **Chalk "DAY 2" tally**: a decal on the back trench wall at (−0.6, 1.19, −0.9) | S26 |
| 7 | **Dimension line + "1 M"** on the mound front face at x 2.95, z 0.05..1.05 | S9 |
| 8 | **Moisture darkening, roots and stones** on the cut face (displacement in `b_look.py`) | CLAUDE.md realistic-soil bar |

---

## 3. Cast and clips

### 3.1 Clips already downloaded (`assets/bunker/mixamo/`)
climb_down, cover_to_stand, digging, drink, helping_out, hiding_kid, jumpdown_dad_heavy, jumpdown_female, jumpdown_step, kneel_down, kneel_idle, kneel_work, laugh_kid, look_down, pour, pull_rope, react_look_behind, run_dad_kid, run_mom, run_to_stop, scared_kid, shrugging, sit_chair, sit_floor_kid, sleep, stand_to_sit, sweat, talk_1, talk_2, terrified_mom, walk, yawn.

Already retargeted into the scene: DAD_digging, DAD_climb_down, DAD_cover_to_stand, DAD_helping_out, DAD_react_look_behind, MOM_climb_down, MOM_cover_to_stand, MOM_react_look_behind, MOM_run_mom, MOM_yawn, KID_climb_down, KID_run_dad_kid, KID_scared_kid, KID_sit_chair.

### 3.2 Clips still to get (Mixamo → `b_retarget.py`)
| Role | Clip | Used in |
|---|---|---|
| MOM | fanning / waving hand (with a paper plate parented to the hand) | S18 |
| MOM, DAD | sitting laugh | S48, S49 |
| DAD | holding a flashlight (idle pose plus hand IK) | S26 |
| DAD | strike match / kneel work (`kneel_work` exists; add the match prop) | S28 |
| DAD, MOM | sitting eating; sitting playing cards | S29 time-lapse |
| KID | sitting idle breathing; holding a cup | S24, S35 |
| NEIGHBOUR | walk holding a mug (`walk` + mug IK); `look_down` (have), `shrugging` (have), `drink` (have) | S30–S34, S49 |
| DOG | walk, trot, jump up, dig, sniff, pant idle, circle and lie down, sleep, head-turn (keyed on the bone) | S1, S2, S5, S18, S27, S45, S47, S49. **Check which actions the downloaded dog rig already has.** |

### 3.3 Character positions (trench floor Z −1.9)
| Character | Position |
|---|---|
| Dad | (−1.2, 0.6) |
| Mom | (−0.2, 0.7) |
| Kid | (0.12, 0.6) |
| Dog | (1.2, 0.5) |

Changes from the blockout:
- **S12:** the kid steps to (−0.8, 0.6) at f431, then retreats behind mom to (−0.1, 0.8) at f468–476.
- **S30:** the neighbour stops at (−3.3, 1.5), the shaft edge, instead of (−2.7, 1.7).
- **S17:** the family sits in a row along the back wall facing −Y (toward the camera side).

---

## 4. Camera system (`b_cams.py`, new; replaces the single `Cam` in the blockout)

- **One camera per shot:** `CAM_S01` … `CAM_S49`. Each is switched by a timeline marker `CUT_Sxx` bound to it (`marker.camera`). Continuous shots share a camera: S14+S15, S25+S26, S42+S43+S44.
- **Every camera has its own focus empty** `FOC_Sxx`. Sensor fit is AUTO (36 mm on the 1920 side). Clip start is 0.01 m (0.002 m for S43). Motion blur shutter 0.5.
- **The Ledger** is defined once:
  - `LEDGER` loc (−0.8, −13.5, 2.6), aim (−0.8, 0.6, −2.4), 35 mm, f/8, focus on y = 0.6.
  - `LEDGER_WIDE` loc (0.4, −17.5, 3.2), aim (0.4, 0.6, −2.2), 35 mm, f/8. Used when the pipe or pit must be in frame.
  - Ledger shots copy one of these transforms and add only their own push.
- **Inherited motion:** every camera is already moving on its first frame, except S27 and S29.
- **Handheld** (S26 only): a Noise modifier on location (0.006 m, 0.7 Hz) and rotation (0.4°).
- **Cutaway visibility per shot:** `FACE_CAP` is shown on S6, S8, S12, S14–S15, S17–S18, S20–S21, S24–S28, S35, S44–S48 and hidden everywhere else. It is keyed with `hide_render` at the cut frames.

---

## 5. Complete shot list

**How to read the columns:** **Camera** gives position → target, lens and stop, and the move. **Performance** covers characters and props. **FX / light** covers effects and light. **Sound** lists the cues at that shot (J-cut 5 frames early). **Cut** is how the shot ends.

### ACT I: THE THREAT (f1–375)

**S1 [B] f1–15. "If you dig…"**
- **Camera:** (−1.0, −0.9, 0.12) → aim at the shovel blade (−1.3, 0.55, 0.4); 24 mm f/2.8; push 0.25 m. Shake f9–11 (0.015 m).
- **Performance:** DAD_digging, with the blade at the top of the swing on f1 (**the thumbnail frame**). The bite on f9 throws a turf clod on an arc into the lens (f9–15). The dog digs beside him (DOG dig).
- **FX / light:** clean sun, lens flare off the blade.
- **Sound:** bird ambience; shovel stab (`mixkit-garden-shovel-stab`) on f9.
- **Cut:** object wipe; the clod fills the lens on f15.

**S2 [L] f16–52. "…a trench in your backyard to survive a"**
- **Camera:** crane from (−1.0, −2.5, 0.6), aim (−1.0, 0.6, −0.5), 24 mm, out to the `LEDGER` transform at 35 mm by f52. Bezier, ease-out.
- **Performance:** `YardSlice` drops f16–40 and the trench digs f16–50, with a clod burst. Dad keeps digging, the dog copies him, and the kid swings in the background.
- **FX / light:** dust puffs; sun at 45°.
- **Sound:** a heavy earth crack on f16, a rumble of soil, the swing chain creaking.
- **Cut:** on the word "nuclear" (f53).

**S3 [B] f53–64. "nuclear"**
- **Camera:** (4.6, 4.9, 1.2) → the kid's face; 50 mm f/2. The camera rides the swing arc (Child Of the swing pivot at 0.3 influence).
- **Performance:** the kid at the top of the swing turns her head toward the horizon; the swing loses rhythm (existing seat keys).
- **FX / light:** **horizon glow** f53–55 (a warm key from +Y lifts her face), then a 1-frame darken on f56.
- **Sound:** sucked-out silence of 4 frames, then a distant low **boom** (`explosion-and-rubbledebris`, low-passed).
- **Cut:** on her look.

**S4 [B] f65–78. "bomb"**
- **Camera:** (4.0, 6.0, 1.0) → cloud (55, 420, 28); **135 mm** f/5.6; static. Shake on f74.
- **Performance:** the mushroom cloud rises behind the row of distant rooftops; the trees sway toward the camera.
- **FX / light:** a soft shockwave ring travels across the roofs and reaches the trees by f74; leaves follow 3–8 frames later.
- **Sound:** a rolling rumble arrives; wind gust.
- **Cut:** on the wave hitting.

**S5 [top] f79–100. "you have a shelter"**
- **Camera:** (−0.5, 0.6, 9.0) looking straight down, 28 mm f/5.6, slow 6° rotation about Z.
- **Performance:** MOM_run_mom and KID_run_dad_kid, then jumpdown_female / KID_climb_down into the trench by f93. Dad drops in at f74 (jumpdown_dad_heavy). The dog peeks over at f90 and hops in at f96–102. **"shelter" f89:** everyone ducks.
- **FX / light:** dust kicks on the landings.
- **Sound:** feet on grass (`hiking-boot-footsteps`, EQ'd soft); landing thuds.
- **Cut:** on action, the dog landing.

**S6 [B] f101–150. "But radioactive dust falls from the sky"**
- **Camera:** (0.25, 0.6, −1.75) pointing straight up (+Z), 18 mm f/4, push up 0.3 m. FACE_CAP on.
- **Performance:** the kid's and mom's faces at the frame edge, looking up.
- **FX / light:** the sky rectangle hazes yellow-grey from f105. **"dust" f120:** the grains start falling toward the lens.
- **Sound:** wind drops, a high **fallout hiss** fades in, faint Geiger ticks.
- **Cut:** on a grain hitting the lens (f150).

**S7 [B] f151–200. "and lands right on you"**
- **Camera:** (−0.6, −0.2, −0.55) → dad's shoulder (−1.2, 0.6, −0.45), 50 mm f/2.8. **Rack focus** to the dog at f182 with a 0.3 m pan right.
- **Performance:** **"lands" f166:** grains land on dad's shoulder; he brushes and they stick. The dog sniffs a grain; **"you" f190:** dad pulls it back by the collar (DAD_helping_out). The kid shrinks (KID_scared_kid).
- **FX / light:** grains stick (particle collision, kill = no).
- **Sound:** tiny grain patter; a dog whine.
- **Cut:** on the word.

**S8 [B] f201–240. "So you lay old doors across the top"**
- **Camera:** **match of S6**, with the same transform held locked. Hit-shake on each slap (0.01 m, 3 frames).
- **Performance:** **"doors" f222:** the doors slam across the sky at **f220 / f229 / f238** (the 4th rides with the 3rd). Each one has a 4-frame anticipation tilt and an arc.
- **FX / light:** each slap cuts a third of the sky light, and dust sifts down through the cracks.
- **Sound:** three **door slaps** (`thud_4`), each muffling the outdoor hiss a step more.
- **Cut:** object wipe; the third door closes the frame to black at f240.

**S9 [L] f241–302. "and pile one meter of dirt on them"**
- **Camera:** `LEDGER`, push 1.3 m toward the face over the whole shot.
- **Performance:** **"pile" f258:** dad shovels and dirt pours; `Mound` grows f256–300. **"one meter" f263–273:** the dimension line draws, and the **"1 M"** label pops (f265–330).
- **FX / light:** the grains on top of the mound bounce and stop there.
- **Sound:** dirt pours, shovel scrapes.
- **Cut:** on the word "That" (f303).

**S10 [F] f303–375. "That one meter blocks almost all the radiation"**
- **Camera:** **ray-cam:** (0.4, −1.6, 1.2) aim (0.4, 0.6, 1.0), descending **linearly** to (0.2, −1.4, −1.2) by f350 (the ray's speed), then easing to aim at the kid's face (0.12, 0.6, −1.0) by f375. 35 mm f/4.
- **Performance:** at the end the kid looks up and breathes out; mom's hand on her shoulder.
- **FX / light:** one hero ray falls from a grain on the mound. Its alpha drops at each layer boundary and it **dies before the doors** (**"blocks" f329**). Background rays do the same.
- **Sound:** Geiger ticks thin out layer by layer and stop at f329. Hiss muffled.
- **Cut:** on the kid's breath.

### ACT II: THE FIXES (f376–1150)

**S11 [L] f376–430. "But the entrance is a straight hole"**
- **Camera:** `LEDGER` → (−1.6, −11.5, 2.3), aim (−1.6, 0.6, −1.6).
- **Performance:** **"entrance" f390:** the outline flickers briefly around the open roof gap at x −2.0..−1.2. Dad is near it.
- **FX / light:** the straight opening is bright.
- **Sound:** hiss louder from the opening.
- **Cut:** on the word.

**S12 [B] f431–490. "and radiation shines straight in"**
- **Camera:** (−0.4, 0.3, −1.75) → up the opening (−1.6, 0.6, 0.0); **21 mm** f/4; slow push 0.25 m. FACE_CAP on.
- **Performance:** the kid at (−0.8, 0.6) looks up. **"straight" f465:** the beam hits the floor at her feet; she retreats behind mom (hiding_kid) by f476. Mom shields her (terrified_mom, first 20 frames).
- **FX / light:** a hard **beam of rays** pours straight down the opening f460–490, with a pool of pale-yellow light on the floor.
- **Sound:** Geiger **burst**; low drone.
- **Cut:** on the flinch.

**S13 [F blueprint] f491–562. "So you dig the entrance with a sharp turn"**
- **Camera:** **blueprint view:** square to the face from far, (−4.1, −24, −0.2) aim (−4.1, 0, −0.2), **85 mm** f/11. The camera **follows the dig path**: it trucks down with the shaft cutter (z −0.2 → −1.4, f517–540), then turns and trucks right along the passage (x −4.1 → −2.6, f540–560).
- **Performance:** **"dig" f517:** dad digs sideways (DAD_digging). **"sharp turn" f545:** the passage carves in; `Door_plug` and `Mound_plug` close the old opening.
- **FX / light:** clod bursts at the cutter tips.
- **Sound:** fast shovel rhythm; a dirt thump on the plug at f547.
- **Cut:** on the word.

**S14 [F] f563–620. "Radiation travels in straight lines"**
- **Camera:** **ray-cam:** (−4.1, −1.2, 0.8) → (−4.1, −1.2, −1.4), **LINEAR**, tracking beside the hero ray; 35 mm f/4. FACE_CAP on.
- **Performance:** none.
- **FX / light:** **"straight lines" f590:** the rays draw as perfect straight lines down the shaft.
- **Sound:** Geiger ticks in rhythm with the rays.
- **Cut:** continuous into S15.

**S15 [F→B] f621–662. "so it can't follow you around the corner"**
- **Camera:** **"corner" f654:** the ray hits the bend wall and the camera **stops dead** with it (constant interpolation, 2-frame shake). Then f655–662 it eases a 90° yaw and peeks around the corner to (−3.5, 0.6, −1.3), looking +X.
- **Performance:** at the end the family sits safe in the warm dark beyond.
- **FX / light:** the ray splashes on the wall (a sparkle burst); no light passes the corner.
- **Sound:** the Geiger stops dead on f654. Room tone.
- **Cut:** on the word "This" (f663).

**S16 [L] f663–725. "This is a dogleg entrance"**
- **Camera:** `LEDGER`, slow push 0.8 m.
- **Performance:** none.
- **FX / light:** the peach outline draws around the L from **f669** ("This") and closes on **f689** ("dogleg").
- **Sound:** a soft chime/whoosh on the outline close.
- **Cut:** on the word "But" (f726).

**S17 [B] f726–790. "But with your whole family packed inside"**
- **Camera:** (1.4, −3.2, −1.1) → aim along the row; **85 mm** f/2; truck to x −1.4 by f790. FACE_CAP on.
- **Performance:** **"family" f750:** dad, mom, kid and dog sit shoulder to shoulder against the back wall (sit_floor_kid, stand_to_sit, held). Breathing idles. Mom wipes her brow (sweat) at f780.
- **FX / light:** warm-amber build, heat shimmer starts.
- **Sound:** cramped room tone, a fly buzz.
- **Cut:** on action (the wipe).

**S18 [B] f791–832. "the air gets hot and stuffy"** (4 inserts on one camera, cut by markers)
- **Camera, inserts (50 mm f/2, 0.5 m from each subject):**
  - **a)** f791–803: ECU of the sweat drop on dad's temple
  - **b)** f804–813: mom fans with a paper plate
  - **c)** f814–822: the dog panting
  - **d)** f823–832: the kid wilting
- **Performance:** **"hot" f801:** the sweat drop runs down.
- **FX / light:** shimmer at full strength (compositor displace).
- **Sound:** panting, a fan swish. The cuts accelerate.
- **Cut:** on the pant.

**S19 [F] f833–916. "So you run a pipe up to the surface and bend its end down"**
- **Camera:** **pipe-cam:** offset (−0.2, −0.9, −0.1) from the tip of `Pipe_vertical`, rising with it (z −0.05 → 1.85, f852–876). **"surface" f870:** it breaks the lawn into daylight. Then it arcs up and over: (2.0, −0.9, 1.9) → (2.7, −0.7, 2.35), aim at the mouth (2.5, 0.08, 1.55) by f905. 28 mm f/4.
- **Performance:** **"pipe" f854:** the pipe extrudes. **"bend" f888:** the end curls. **"down" f905:** the mouth faces down.
- **FX / light:** a soil puff on f870; sunlight hits the lens.
- **Sound:** a rising metallic scrape, the pop of breaking through, a creak on the bend.
- **Cut:** on the puff settling (f916).

**S20 [B] f917–960. "Then you swing a wooden frame"**
- **Camera:** (1.0, −1.4, −1.0) → pump (1.65, 0.27, −0.5); 35 mm f/2.8; push 0.3 m. FACE_CAP on.
- **Performance:** **"frame" f945:** `Pump_frame` arcs in and hangs (f940–948, settle). Dad grabs the cord (pull_rope, frame 1).
- **FX / light:** none.
- **Sound:** a wooden knock; a rope creak.
- **Cut:** on the grab.

**S21 [B] f961–1005. "with plastic flaps back and forth"**
- **Camera:** **swing-cam:** parented to `Pump_frame` at offset (0, −0.9, −0.3), looking at the flaps; 28 mm.
- **Performance:** **"flaps" f973:** flaps drop in one at a time, 2-frame stagger. **"back and forth" f986:** dad pulls (pull_rope loop); the flaps open on the back-swing and close on the push.
- **FX / light:** none.
- **Sound:** a swish per swing, a flap clap.
- **Cut:** **match cut** on the swing peak at f1005, into S22.

**S22 [L] f1006–1062. "It pushes fresh air through the shelter"**
- **Camera:** `LEDGER_WIDE`, 1%/s drift.
- **Performance:** the pump keeps swinging.
- **FX / light:** **"fresh air" f1024:** white arrows stream into the mouth, down the pipe, through the trench (pulsing on each swing) and out the dogleg. They tint pale blue by f1050. The shimmer clears.
- **Sound:** an airy whoosh pulsing with the swings.
- **Cut:** on the word "no" (f1063).

**S23 [B] f1063–1070. "no power"**
- **Camera:** (−8.0, 8.4, 0.45) → socket; 50 mm f/2.8; static.
- **Performance:** a dead socket on the house wall; nothing happens.
- **FX / light:** flat daylight.
- **Sound:** silence for one beat (comic).
- **Cut:** on the word "power" (f1071).

**S24 [B] f1071–1096. "at all"**
- **Camera:** (0.3, −1.6, −1.0), pulling back to (0.3, −2.2, −0.9); 35 mm f/2.8.
- **Performance:** the family relaxes. The kid breathes in deeply (sit_floor_kid); the dog's tongue goes back in.
- **FX / light:** a cool fresh fill rises.
- **Sound:** a long exhale.
- **Cut:** on the exhale.

**S25 [L hero] f1097–1150. "This is a hand air pump"**
- **Camera:** **low hero:** (1.65, −0.9, −1.7) aim at the pump (1.65, 0.27, −0.5); 24 mm f/4; orbit 15° about the pump.
- **Performance:** the pump swings.
- **FX / light:** the outline draws from **f1100** to **f1135** around the frame and flaps.
- **Sound:** a chime on the outline close.
- **Cut:** continuous into S26 (the light fades).

### ACT III: DARK AND HIDDEN (f1151–1662)

**S26 [B] f1151–1210. "But it is pitch black, and the batteries"**
- **Camera:** (−0.4, −0.6, −1.1) → dad's flashlight; 35 mm f/2; **handheld noise**. FACE_CAP on.
- **Performance:** **"pitch black" f1166:** all fills off, and dad's flashlight is the only light. **"batteries" f1200:** the beam flickers; the last flicker (f1205–1209) reveals the chalk **"DAY 2"** tally.
- **FX / light:** a spot light (2,700 K) with a noise flicker.
- **Sound:** the flashlight buzz; music drops out.
- **Cut:** **smash cut on "die" (f1211)**.

**S27 [—] f1211–1250. "die on day two"**
- **Camera:** (−0.2, −0.8, −1.3), static, toward the dog.
- **Performance:** **pure black.** At f1225 two catch-lights open: **the dog's eyes** (emissive specks).
- **FX / light:** nothing else is lit.
- **Sound:** **no music**: only room tone, the dog's breathing, and the kid whispering "Dad?" at f1238.
- **Cut:** J-cut on the match-strike sound (f1246), into S28.

**S28 [B] f1251–1323. "So you push a wick into a jar of cooking oil"**
- **Camera:** (0.75, 0.1, −1.25) → the jar (0.6, 0.8, −1.42); 50 mm **f/2**; pull back 0.4 m f1290–1323.
- **Performance:** **f1251:** a match flares and lights only dad's hands (kneel_work). **"wick" f1283:** he pushes the cloth wick through the tin lid. **"jar" f1299:** sets the jar down. **"oil" f1315:** the wick takes and the light **blooms over the family's faces**. **The kid smiles.**
- **FX / light:** a match point light (1,900 K, tiny), then the flame point light (2,000 K) ramping up f1315–1323. Bloom.
- **Sound:** the match strike (the loudest small sound in the film), the hiss of the wick, then the **warm theme** starts.
- **Cut:** on the bloom peak.

**S29 [L-int] f1324–1365. "It burns for hours"**
- **Camera:** **locked-off** (0.2, −2.6, −0.9) → (0.2, 0.6, −1.3); 24 mm f/5.6. **The only locked shot.**
- **Performance:** **time-lapse:** the family changes pose every 6 frames (eating → cards → sleeping, with sleep and yawn clips). The dog changes spot three times. The flame stays steady and the oil level drops 15%.
- **FX / light:** the flame flicker continues at normal speed (time stands still around it).
- **Sound:** a ticking-clock texture, muffled.
- **Cut:** **smash cut** to harsh daylight.

**S30 [B] f1366–1405. "But anyone walking past"**
- **Camera:** from the shaft bottom (−4.1, 0.5, −1.7) looking up (+Z); 21 mm f/5.6.
- **Performance:** **"walking" f1381:** the neighbour's feet and coffee mug pass the shaft edge (walk + mug), stopping at (−3.3, 1.5) by f1405.
- **FX / light:** a bright, flat sky.
- **Sound:** footsteps on grass, a slurp.
- **Cut:** on the stop.

**S31 [B] f1406–1442. "can see the hole in your lawn"**
- **Camera:**
  - **a)** f1406–1429: over the neighbour's shoulder, (−2.6, 2.4, 1.9) → shaft (−4.1, 0.5, −1.0); 50 mm f/4.
  - **b)** f1430–1442: **reverse**, (−3.0, 0.3, −1.3) → dad and kid (−0.8, 0.6, −0.9); 50 mm f/2.8.
- **Performance:** **"see" f1409:** the neighbour leans in (look_down). **"hole" f1418:** a curious head tilt. Reverse: dad and kid **freeze**, looking up.
- **FX / light:** none.
- **Sound:** a curious "hm?", then the tension sting drops out.
- **Cut:** on the freeze.

**S32 [L-ext] f1443–1497. "So you hide the entrance under a"**
- **Camera:** (−1.0, −4.5, 1.6) → the neighbour (−3.3, 1.5, 1.4); 35 mm f/4; pull back to (−0.6, −6.0, 1.8).
- **Performance:** the neighbour is still peering. A shadow grows over them (the shed hangs above, out of frame, f1495–1497).
- **FX / light:** the sun shadow of the shed.
- **Sound:** a rope creak overhead.
- **Cut:** on action, the shed drop.

**S33 [top] f1498–1512. "garden shed"**
- **Camera:** (−4.1, 1.2, 12.0) looking down; 35 mm f/5.6. 3-frame shake at f1508.
- **Performance:** **"garden" f1503:** the shed falls away from the lens onto the shaft. Bounce at f1511; settles at f1514.
- **FX / light:** a dust ring on f1508.
- **Sound:** a whoosh, a **big thud** (`big-cinematic-impact`, lowered), the door creaking.
- **Cut:** on the dust.

**S34 [B] f1513–1520. (tail)**
- **Camera:** (−1.6, −0.2, 1.6) → the neighbour's head; 50 mm f/2.8; static.
- **Performance:** **reaction:** the neighbour blinks, shrugs, sips (shrugging → drink) and walks out of frame.
- **FX / light:** none.
- **Sound:** a sip; footsteps leaving.
- **Cut:** on the exit.

**S35 [B] f1521–1549. "But you can't go outside"**
- **Camera:** (0.3, −0.3, −1.2) → the kid's hands; 50 mm f/2. FACE_CAP on.
- **Performance:** the kid tips an empty cup; **one last drop** falls in slow motion (f1530–1549).
- **FX / light:** warm interior.
- **Sound:** a single drip, amplified.
- **Cut:** on the drop landing.

**S36 [B] f1550–1569. "for water"**
- **Camera:** (−4.6, 6.5, 0.6) → tap (−5.0, 9.0, 0.5); **85 mm** f/2.8; static.
- **Performance:** the garden tap stands under falling grains, unreachable.
- **FX / light:** the yellow haze; grains in the foreground out of focus.
- **Sound:** fallout hiss.
- **Cut:** on the word "water" (f1558, +11 frames).

**S37 [top] f1570–1600. "So you dig a pit"**
- **Camera:** (5.5, 0.5, 6.0) looking down; 35 mm f/5.6.
- **Performance:** **"pit" f1588:** `CUT_water_pit` digs (f1582–1598), with clods.
- **FX / light:** none.
- **Sound:** shovel stabs on the beat.
- **Cut:** on the verb.

**S38 [B] f1601–1625. "line it with plastic"**
- **Camera:** in the pit, (5.5, 0.5, −0.85) looking up; 18 mm f/4.
- **Performance:** **"plastic" f1612:** the liner billows down toward the lens (baked cloth sim).
- **FX / light:** none.
- **Sound:** a plastic flap.
- **Cut:** on the verb.

**S39 [B] f1626–1662. "fill it up, and cover it"**
- **Camera:** water-level, (5.5, −0.3, −0.9) rising with the water to −0.1. It tilts up f1645–1650.
- **Performance:** **"fill" f1631:** a bucket pours (pour) and the water rises over the lens's lower edge. **"cover" f1650:** the board slides across the top (f1647–1656).
- **FX / light:** caustics on the liner.
- **Sound:** water pour; a board **thud** on f1656.
- **Cut:** object wipe; the board covers the lens.

### ACT IV: REVEAL AND HOME (f1663–2133)

**S40 [L→F] f1663–1730. "And that bent air pipe? It's not a mistake."**
- **Camera:** `LEDGER_WIDE`. **"bent" f1677: snap zoom** 35 → 135 mm over 6 frames (f1677–1683), re-aiming at the bend (2.35, 0.08, 1.95), with a motion-blur spike. Then a slow 10° orbit (shift the camera around the bend).
- **Performance:** none.
- **FX / light:** **"mistake" f1718:** the outline traces the bend (f1695–1725).
- **Sound:** a whip-zoom whoosh, a "question" tick.
- **Cut:** on the word "Radioactive" (f1731).

**S41 [F] f1731–1797. "Radioactive dust is heavy, like sand"**
- **Camera:** **macro**, 100 mm f/2.8, 0.6 m from grains at the pipe mouth area; slow orbit 20°.
- **Performance:** **"heavy" f1762:** grains tumble in slow motion. **"sand" f1779:** a pinch of beach sand falls beside them at the same speed.
- **FX / light:** particle time scale 0.25 in this shot only.
- **Sound:** a slowed granular sand-pour texture.
- **Cut:** on the grains hitting the ground.

**S42 [F] f1798–1829. "It falls down, so it"**
- **Camera:** under the mouth, (2.7, −0.6, 0.25) → mouth (2.5, 0.08, 1.55); 24 mm f/4; slow push toward it.
- **Performance:** **"falls down" f1802:** grains rain straight past the downward mouth; none enter. White arrows flow in cleanly.
- **FX / light:** none.
- **Sound:** a hiss outside, a clean airy tone into the pipe.
- **Cut:** continuous into S43.

**S43 [F] f1830–1872. "can't climb up into the pipe"**
- **Camera:** **the dive**, on a follow-path curve with eased acceleration. The path: (2.6, −0.5, 0.6) → mouth (2.5, 0.08, 1.4) → up inside `Pipe_inner` → around the bend → down the riser → **burst out of the ceiling** at (2.0, 0.2, −0.4) by f1872.
- **Performance:** none.
- **FX / light:**
  - f1830–1838: white arrows fill the frame.
  - f1845–1860: the dark pipe interior, with ring texture streaking by.
  - f1870–1871: a 2-frame light whip into the warm shelter.
- **Sound:** a rising whoosh, a tube resonance, a pop.
- **Cut:** continuous into S44.

**S44 [B] f1873–1940. "Add bunk beds, a shelf of canned beans"**
- **Camera:** a glide from (2.0, 0.2, −0.4) → (−0.9, −0.8, −1.2), aim at the bottom bunk (−1.0, 0.8, −1.5); 35 mm f/2.8.
- **Performance:** **"bunk beds" f1875:** bunks arc in and settle (f1865–1884). **"shelf" f1899:** the shelf pops in. **"canned beans" f1906–1916:** cans pop in one by one.
- **FX / light:** warm oil light, dust motes.
- **Sound:** wood knocks, can clinks.
- **Cut:** on action, the dog jumping.

**S45 [B] f1941–1980. "and a dog who has already claimed"**
- **Camera:** dog height, (−0.9, −0.6, −1.45) → the bunk; 50 mm f/2.8; slight push.
- **Performance:** **"dog" f1941:** the dog jumps onto the bottom bunk. **"claimed" f1967:** it circles three times and flops.
- **FX / light:** none.
- **Sound:** a jump thump, a contented huff.
- **Cut:** on the word.

**S46 [B] f1981–1988. "the bottom"**
- **Camera:** (−0.5, −1.6, −1.0); 35 mm MS.
- **Performance:** dad goes to sit on the bunk (stand_to_sit, frames 1–12).
- **FX / light:** none.
- **Sound:** a creak.
- **Cut:** on action, mid-sit.

**S47 [B] f1989–1996. "bunk"**
- **Camera:** (−0.75, 0.1, −1.35) → the dog's face; 50 mm f/2; static.
- **Performance:** **reaction:** the dog's eyes slide to dad (head-bone turn) and hold, motionless.
- **FX / light:** none.
- **Sound:** silence, then a tiny low "boof".
- **Cut:** J-cut on the kid's laugh.

**S48 [B] f1997–2003. (laugh)**
- **Camera:** (0.8, −0.2, −1.2) → the kid's face; 50 mm f/2.
- **Performance:** the kid laughs (laugh_kid); mom laughs behind.
- **FX / light:** none.
- **Sound:** laughter.
- **Cut:** on the word "Congratulations" (f2004).

**S49 [L-final] f2004–2133. "Congratulations, you have built a backyard fallout shelter."**
- **Camera:** **one long take.** It starts at (0.2, −0.9, −1.2) on the laughing family, 50 mm. It rises and pulls out **through the cut face**, along the reverse of S10's path, up through the soil layers into dusk, and arrives at the `LEDGER_WIDE` transform at 35 mm by **f2105**, with a 5° roll that settles level. Hold-drift 1%/s to f2133.
- **Performance:**
  - The sod rolls over the mound f2004–2030.
  - **Callback f2040–2110:** the neighbour walks past, eyes the shed, the door creaks an inch, and they hurry off.
  - Below, the family laughs; the dog sleeps on the bunk.
- **FX / light:** dusk: sun at 8°, sky #2B3A55, the shelter glows orange through the cut face.
- **Sound:** the full warm theme, crickets, a door creak, hurried footsteps.
- **Cut:** end. **The last frame is the second thumbnail.**

**Total:** 49 shots plus inserts.

---

## 6. Light plan (`b_light2.py`, new; replaces the single colour script)

| Frames | Sun | World / HDRI | Interior | Notes |
|---|---|---|---|---|
| 1–52 | 4,300 K, 45°, strength 4, angle 1.5° | HDRI 1.0, clear | — | Clean afternoon |
| 53–56 | +warm horizon key from +Y (S3) | — | — | 1-frame darken on f56 (exposure −0.4) |
| 57–300 | → 3,800 K, strength 2.5 | HDRI tint → yellow-grey #C9BC8A ×0.35, fog volume | cool fill 4,000 K at 0.3 | Haze |
| 300–725 | haze | haze | cool fill plus clay bounce; rim on faces | Hiding |
| 726–1005 | haze | haze | **amber** fill 2,600 K at 0.6, shimmer | Heat |
| 1006–1150 | haze | haze | cool fill 6,000 K at 0.4 | Fresh air |
| 1151–1210 | (no exterior shots) | — | all fills 0; flashlight spot 2,700 K | Dark |
| 1211–1250 | — | — | **everything 0**; dog-eye emissive 2.0 | Black |
| 1251–1365 | — | — | match (1,900 K) → flame point 2,000 K, power 25 W, flicker ±12% | Flame bloom |
| 1366–1569 | haze, harsh flat (strength 3.5, angle 3°) | haze | flame | Exposure vs safety |
| 1570–1872 | haze | haze | flame plus a cool water bounce near the pit | — |
| 1873–2003 | — | — | flame plus 2 practical jar lamps on the shelf | Home |
| 2004–2133 | 3,200 K, **8°**, strength 1.2 | sky #2B3A55, stars faint | interior flames glow through the cut face | Orange vs teal |

---

## 7. Effects specs (`b_fx2.py`)

| Effect | Spec |
|---|---|
| Fallout grains | Particles from `Fallout_emitter`, size 6–10 mm, emissive #C9BC8A 1.5, gravity 0.4, collision stick on the mound, people and lawn; baked |
| Radiation rays | Emissive #FFF2B0 cylinders r 0.012. Through soil: alpha × 0.35 per layer, dead within 1 m. Straight opening: full strength. Bend: a splash sprite. **Linear motion only.** |
| Clod bursts | 40–80 clods per dig in the layer colours, plus a volumetric puff |
| Heat shimmer | Compositor displace with animated noise, masked to the trench, f780–1040 |
| Air arrows | Thick bevelled 3D arrows on curves (follow-path offset), speed pulsing with the pump swing, white → #BFE3FF |
| Outline | Bevel curve, emissive #F5B88A, Bevel End 0 → 1 over 20 frames: dogleg f669–689, pump f1100–1135, bend f1695–1718 |
| "1 M" | Dimension line plus yellow #FFD23F label with a dark stroke; scale-pop f265, off f330 |
| Flashlight / match / flame | Spot, point and point lights with noise flicker; flame is an emissive teardrop plus bloom |
| Water / liner | A rising glossy plane with caustics; baked cloth liner |
| Shock ring (S4) | An expanding transparent distortion ring across the roofs, f66–74 |
| Macro dust (S41) | A separate particle system, time scale 0.25, plus a sand system with the same gravity |
| Snap zoom (S40) | Lens keys 35 → 135 over 6 frames, motion blur shutter 1.0 for those frames |
| Pipe dive (S43) | `Pipe_inner` ring texture; exposure dip in the compositor at f1845–1860 |

---

## 8. Sound cue sheet

- **Existing files** (`assets/bunker/audio/sfx/`): garden-shovel-stab, hard-shovel-stab, thud_4, explosion-and-rubbledebris, big-cinematic-impact, hiking-boot-footsteps.
- **To get (CC0):**
  - match strike, flame crackle, flashlight click and buzz
  - Geiger clicks, fallout hiss
  - wood creak, rope creak, plastic flap, air whoosh
  - water pour, drip, can clinks
  - dog pant, huff, whine, boof
  - kid whisper ("Dad?"), kid laugh
  - crickets, birds, slurp
- **Music:**

  | Act | Music |
  |---|---|
  | Act I | Sparse low pulse |
  | Act II | Rhythmic build (the pump swing sets the tempo) |
  | f1166–1315 | **Silence** |
  | f1315 onward | Warm theme |
  | S49 | Full but gentle |

- **Mix:** VO on top and always intelligible; ducking 6 dB under the VO; final about −15.5 LUFS integrated, narrow loudness range (`derinkuyu/scripts/audio_mix4.py`). Every SFX sits on the frame of its impact.

---

## 9. Captions
- One word at a time, hard swap on each word from the **v2** word timings.
- **Font:** Fredoka Bold, white, Title Case, cap height 60 px, dark outline 6 px plus a soft shadow.
- **Position:** centred at **72% height**.

---

## 10. Production: scripts, chunks and gates

The build order is `b_blockout.py` → layers (env `LAYERS`) → `b_retime.py` (always last). The old single-camera `Cam` and the v1 chunk keys are replaced by:

| Order | Script | Status | Builds |
|---|---|---|---|
| 1 | `b_look.py` | exists | soil, grass, HDRI (add §2.2 #8) |
| 2 | `b_props.py` | exists | houses, fence, swing, shovel |
| 3 | `b_cast.py` | exists | rigged cast and helpers |
| 4 | **`b_set2.py`** | new | §2.2 changes 1–7 |
| 5 | **`b_cams.py`** | new | 49 cameras, focus empties, `CUT_Sxx` markers, FACE_CAP keys |
| 6 | `b_chunk1.py` | **revise** | Act I performance S1–S10 (it currently follows the v1 one-camera plan) |
| 7 | **`b_chunk2.py`** | new | Act II performance S11–S25 |
| 8 | **`b_chunk3.py`** | new | Act III performance S26–S39 |
| 9 | **`b_chunk4.py`** | new | Act IV performance S40–S49 |
| 10 | **`b_light2.py`** | new | §6 |
| 11 | **`b_fx2.py`** | new | §7 |
| 12 | `b_polish*.py` | per review | review fixes |
| 13 | `b_retime.py` | exists | map onto the v2 VO |

| Gate | Deliverable | Who approves |
|---|---|---|
| **G1: Animatic** | All 49 cameras and cuts with stand-ins plus the v2 VO, 540×960 preview (`c1_preview_settings.py`) | **You:** story, cuts and rhythm |
| **G2: Cast and clips** | The missing clips from §3.2, plus the dog actions | You: performances look right |
| **G3: Act I final** | S1–S10 at full quality (the hook) | You |
| G4 | Act II full quality | You |
| G5 | Act III full quality | You |
| G6 | Act IV full quality | You |
| **G7: Final** | Full render, sound, captions, encode; watched on a phone | You |

### 10.1 Definition of done (every shot)
- [ ] The cut type matches §5, and the cut frame sits on its word or action
- [ ] The focal action is inside the 12–62% zone; the caption band is clear
- [ ] Every impact has a contact shadow, a dust puff and an SFX on the same frame
- [ ] No character is frozen: breathing idles at minimum
- [ ] Anticipation, overshoot and arcs on every prop entrance
- [ ] FACE_CAP is visible or hidden correctly for this shot
- [ ] The light state matches §6

---

## 11. Render and delivery
- **Engine:** EEVEE with raytracing, soft shadows, volumetrics and bloom. AgX, "Medium High Contrast". Motion blur on.
- **Process:** background `blender -b`, one process per frame, raytracing scale 2, **full 1080×1920 always**. Render chunks follow the acts (`scripts/render_range.sh`).
- **Output:** 16-bit PNG to `renders/final/`.
- **Encode:** H.264 1080×1920 30 fps, 20 Mbps, AAC 320 kbps.
- **Credits:** `CREDITS.md`, CC0 / CC-BY only.
