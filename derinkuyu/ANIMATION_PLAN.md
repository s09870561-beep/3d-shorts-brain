# Derinkuyu: Blender Animation Plan v1.1 (audited against STUDY.md and MEASUREMENTS.md, see section 9a)

- **Audio:** `vo/VO_derinkuyu.wav` (68.04 s), with word timings in `vo/vo_words.json`.
- **Timeline:** 30 fps, frames **1–2088** (69.6 s = voice-over + 1.5 s tail), 1080×1920.
- **Frame for a word:** `round(t × 30) + 1`. Build events start **2 frames before** the word so they land on it.
- **Targets:** from `reference/MEASUREMENTS.md`. The plan should beat the reference on soil/rock detail, lighting, depth of field and characters (CLAUDE.md quality bar).

---

## 1. Concept: one continuous diorama, no cuts

There is one camera and one set: **a cutaway of a Cappadocia hillside**.

- **Top ~25% of the frame:** the surface. Fairy chimneys, a stone village, dry grass and a well.
- **Below:** a sliced face of layered volcanic tuff.
- **Growth:** the underground city is carved into that face over the video, from 1 chamber to about 8 visible levels.
- **Why vertical works:** a 9:16 frame suits a city that grows *down*. The video's main movement is the camera following the city deeper.

### Set dimensions (real metres)

| Element | Size / position |
|---|---|
| Tuff block | 40 m wide × 100 m deep × 20 m thick. The front face (Y = 0) is the cut plane. |
| Surface | Z = 0 |
| Levels | 8 levels at Z −4, −12, −22, −33, −45, −57, −70 and −82 |
| Floor | Z −85, to match the "85 M" label |
| Tunnels | 1.0–1.6 m high (crouch height, which the twist relies on) |
| Rooms | 4–7 m wide, 2.5–3 m high |
| Air shafts | 0.8 m wide, vertical, from the levels to the surface |
| Well | separate vertical shaft from the lowest level, stopping 6 m short of the surface |

### How the carving works

- Every room, tunnel and shaft is a **boolean cutter**: a box or bevelled mesh with a Difference modifier on the tuff block.
- A carve is animated by scaling or extruding the cutter from 0 to full along its dig direction over 8–20 frames, with ease-out. This copies the reference's "holes extrude" build style.
- Each carve emits a dust and chip particle burst, plus a pick-strike sound.
- For performance, apply finished cutters into baked versions per level after the draft review.

---

## 2. Look: lighting and colour (numeric targets)

**Overall targets** (reference range in brackets):

| Item | Target |
|---|---|
| Luma mean | 65–75 [65.7–72.6] |
| In-frame contrast (luma std) | 26–41 |
| Darkest 5% of pixels | 15–40 |
| Brightest 5% of pixels | 117–140 |
| Saturation | 46–51% |
| Pixels below 64 | 40–60% |
| Crushed (< 8) | < 2% |
| Clipped (> 250) | < 0.2% |
| Centre − edge luma | +5 to +25 for underground shots (the dark-rock "frame" around lit rooms, as in the cave video) |

**Exposure rule (from the audit, section 10):**
- Sunlit rock must sit at **luma 150–180**, never above 192.
- At most 3% of pixels above 192.
- 40–60% of pixels below 64. Unlit rock around the lit rooms supplies the darks.

**Palette:**

| Element | Colours |
|---|---|
| Tuff face | **#D8A878 → #C98A4E → #A8643A** (warm peach-ochre layers, about 45–60% saturated) |

The tuff was originally cream #D9C3A0, but that is only 26% saturated and too bright. It would miss the 46–51% saturation target and the R − B warmth of +36 to +47.
| Deep rock shadow | **#2A1A12** |
| Lamp light | **#FF9A3C**, 2,200 K |
| Sky | **#8DB8E0** |
| Water | **#BFE3FF** |
| Poison | **#7FBF3F**, muted, not neon |
| Outline highlight | **#F5B88A** |
| Stat text | **#FFD23F** with a dark stroke |

**Lights:**

- **Sun:** warm, 5,000 K, elevation 50°, from camera-left/back, angle 1.5° for soft shadows. Plus a Poly Haven HDRI (clear sky) for fill and reflections.
- **Oil lamps:** point lights, radius 0.05, 2,200 K, power 15–40 W, in wall niches. A noise driver adds ±8% flicker.
- **Bounce:** the cream tuff naturally bounces warm light into tunnels. Add an AO-like darkening in the tunnel voids, since the dark voids are what make the rooms read.

**Darkness beats:**

| Frames | Event | Luma |
|---|---|---|
| f641–700 | Lamps die | about 30 |
| f1840–1920 | City forgotten | about 30 |

**Final look:** the end is golden hour, with the sun lowered to 15°, plus a warm-lit city below.

---

## 3. Camera rules (from the measurements)

| Rule | Value |
|---|---|
| Hard cuts | 0 |
| Move segments | about 36, so about **5 per 10 s** |
| Typical move | 1.5–1.9 s (median about 1 s) |
| Time moving | at least 85% |
| Holds | at most 2.2 s |
| Easing | ease in/out on every move (Bezier keys) |
| **Camera leads the voice-over** | Reference: only 21–23% of moves start within 0.3 s of a sentence; the camera leads by a median 0.49–0.69 s. So the moves at the start of each beat **begin 12–20 frames before** the first word of the sentence. About half of all moves start mid-sentence, on a key word. |
| **Vertical moves** | Never a plain tilt. Combine each vertical move with a push-in or pull-out, plus 3–8° of roll or orbit, so it reads mostly as a scale change, as in the reference. Plain-tilt time: at most 1.5 s in total. |
| **Rotation** | Total orbit/roll time of **6–10 s**, between the reference's 4.3 s and 11.9 s. Add a 3–8° dutch roll on fast transitions and orbits at B4, B13, B17, B20 and B22. |
| **Pass-through** | At least one move goes through the rock face into a room (signature move in both reference videos): B8, at f574–620. |
| Lens | 28 mm wide, 35 mm medium, 50 mm for the goat and defender close-ups |
| Depth of field | on, f/5.6–8 on wide shots, f/2.8–4 on push-ins (beats the reference, which has none) |
| Motion blur | on, shutter 0.5 |
| In-camera transition | one: the **dive down the well shaft** (f922–990), up to 150%/s image scale, with motion blur |
| Speeds | push-in/out 6–30%/s; fast reveals up to 150%/s; pans 15–30% of frame width per second; orbit 8–15°/s |

---

## 4. Beat sheet: frame-locked to the final voice-over

Key words are shown as **word @ frame**.

| # | Frames | Voice-over | Build events (key word @ frame) | Camera | Light |
|---|---|---|---|---|---|
| B1 | 1–102 | If you dig into soft volcanic rock to hide from raiders, you have a hideout. | **HOOK v2** (`scripts/d_hook.py`). **f1:** an *intact* green hillside seen high 3/4: family on top, fairy chimneys, **6 raiders with flaming torches on the ridge**. **dig @f10:** pick strike with sparks, chips and a 3-frame camera shake. **f11–34: the front wedge of the hill drops away** in a 26-puff dust burst, revealing the cross-section (the reference's "explosion" is at f22). **f20–60:** the tunnel bores in with a chip stream (second strike @f42). **raiders @f62–80:** a volley of 5 flaming arrows arcs in, with spark hits; **rack focus** from the family to the raiders at f/2.8. **hideout @f91:** the family dives in and the lamp flares warm. | Frame 1 moving: high 3/4 view (pitch 26°, H 27 m), shake at f11–15, follow the collapse (H 21), drift toward the ridge for the rack focus, push into the hideout (H 9.6) | Sun plus torch and arrow fire lights; chamber flare at f91 |
| B2 | 104–157 | But the raiders simply walk in after you. | **walk @f131:** raiders come down the ramp; **their torches throw long moving shadows into the chamber**; the family backs into the dark. | Push with a 3.5° dutch tilt | Torch light about 300–420 W, warm orange |
| B3 | 163–253 | So you carve a giant stone wheel that rolls across the tunnel. | **carve @f175**: a disc is cut out of the side wall (chips). **wheel @f207**: a 1.5 m disc stands in its niche. **rolls @f221**: it rolls across the tunnel (f221–250). Rotation = distance ÷ radius, so no sliding. | Push-in 20%/s toward the door (f163–220), then follow the roll | First oil lamp lit, inside |
| B4 | 258–366 | It weighs as much as a horse, but one person inside can roll it shut. | **horse @f289**: a translucent white horse silhouette pops in beside the disc for scale (f289–330). **one person @f307**: a villager pushes the disc alone (f320–358). **shut @f360**: it seats with a thud and a dust puff. | Orbit 12°/s around the door (f258–330), then hold (f330–366) | — |
| B5 | 368–421 | It can only be moved from the inside. | A raider on the outside shoves and strikes; the disc doesn't move. | Truck to the outside, 15%W/s | Outside side colder (less lamp) |
| B6 | 425–465 | This is a rolling stone door. | Peach outline traces the disc (f425–445) | Push-in 6%/s, then hold | — |
| B7 | 474–569 | Every level gets its own, so raiders must break through again and again. | **level @f481**: the levels below show as dim carved voids. Door discs flash on, one per level, every 10 frames (f490–560). **again @f547 / f555**: last two doors slam with a thud. | Fast pull-out 25%/s (f474–530), then pedestal down 15%H/s | Each door gets a small lamp pool |
| B8 | 560–654 | But deep in the rock the air runs out and your lamps die. | **air @f603**: lamp flames shrink and flicker, murky haze. **die @f641**: all lamps out, with a smoke wisp from each. | **Pass-through:** starting early at f560, the camera pushes down at 25%/s with a 5° roll *through the rock face* into a deep chamber (f560–620). Then a slow push-in at 6%/s. | **Darkness**: luma 70 → 30 |
| B9 | 658–720 | So you carve a shaft straight up to the surface. | **shaft @f680**: the shaft carves upward from the chamber. **surface @f709**: it breaks through, with a dust puff and a daylight beam shining down the shaft. | Tilt up 20%H/s, following the cutting edge to the sky | Beam is a volumetric spot, 5,000 K |
| B10 | 725–755 | This is an air shaft. | Outline traces the shaft; white 3D arrows flow down it; lamps relight one by one. | Hold, then a gentle pull-out 8%/s | Luma back to about 70 |
| B11 | 765–860 | You carve more than fifty of them, and the air stays cool all year. | **fifty @f791**: about 20 visible shafts pop in across the cutaway, staggered 2 frames apart; **"50+"** yellow stat at top-centre with a scale-pop (f791–850). **cool @f834**: the arrows tint pale blue. | Pull-out 20%/s to wide (f765–830), hold (f830–860) | — |
| B12 | 864–922 | But raiders could poison your well from above. | Surface well with a bucket. **poison @f886**: a raider tips a pot and green liquid pours in (f890–920). | Pedestal up 25%H/s to the surface (f864–885), then push-in 15%/s on the well | Surface sun |
| B13 | 922–1045 | So you dig the well from inside, deep down, and never let it reach the surface. | **Transition:** the camera dives down alongside the cutaway (f922–990, motion blur) to the lowest level. **dig @f937**. **deep down @f977**: a well shaft carves upward from the bottom level. **never let it reach @f998**: it stops 6 m short of the surface, and pale-blue groundwater rises in it (f1000–1045). | Dive: image-scale push-in up to 150%/s, with a −20%H/s pedestal down. Ease out at the bottom. | Cool reflection off the water |
| B14 | 1051–1096 | Now they cannot touch your water. | A villager lifts a clean bucket. The green poison is visible stuck in the separate surface well, with solid rock between the two. | Pull-out 10%/s so both wells are in frame | — |
| B15 | 1099–1150 | But your animals are still outside. | Goats and a donkey stand at the surface; a raider looks at them. | Pedestal up 25%H/s to the surface (f1099–1125), then hold | — |
| B16 | 1156–1239 | So you carve stables on the top level and bring them down with you. | **stables @f1174**: a stable room carves into level 1; hay, trough and posts pop in. **bring @f1210**: a villager leads the goats and donkey down the ramp (f1190–1239). | Pan left 25%W/s with the animals | Stable lamp |
| B17 | 1246–1481 | Then you dig deeper, level after level, with kitchens, wine presses and a chapel, until the city is eighty-five meters deep and twenty thousand people can hide inside. | **level @f1281, f1294**: levels 3–8 carve in sequence. **kitchens @f1309**: hearth glow, pots. **wine @f1330**: a press and jars. **chapel @f1357**: a cross-shaped room with an arch and a warm lamp. **eighty-five meters @f1395**: dimension line down the right edge plus an **"85 M"** stat. **twenty thousand @f1433**: rooms fill with a tiny instanced crowd, plus a **"20,000"** stat. | **Longest move:** continuous pull-out about 15%/s with a pedestal down (f1246–1440), then a 1.3 s hold (f1440–1481) | Every room has its own lamp pool; frame darker with depth; centre − edge about +25 |
| B18 | 1492–1569 | And those tunnels are not narrow and low by mistake. | Outline traces a crouch-height connecting tunnel (f1500–1560). | Push-in 25%/s into the tunnel mouth | — |
| B19 | 1574–1676 | Raiders have to crawl in one at a time, bent over, straight toward you. | **crawl @f1591**: a raider crawls in, bent over, while a second waits behind. **toward you @f1660**: a defender with a spear waits at the end, lit by a single lamp. No violence is shown. | Low glide at raider eye level, push-in 30%/s (f1574–1645), then hold on the defender (f1645–1676). 35 mm, f/2.8. | One lamp; strongest contrast in the video |
| B20 | 1681–1812 | Add a tunnel to the next city, eight kilometers away, and a goat who refuses to go down the stairs. | **tunnel @f1689**: a long tunnel draws off the right edge of the frame, with an **"8 KM"** label (f1700–1760). **goat @f1764**: at the top stairs the goat plants its feet while a villager tugs the rope. **refuses @f1775**: the goat bleats (f1790). | Pull-out 20%/s (f1681–1740), pan right with the tunnel, then a quick push-in 30%/s to the goat (f1750–1775). 50 mm. | — |
| B21 | 1820–1964 | Then everyone leaves, and the city is forgotten for centuries, until a man knocks down a wall in his house. | **leaves @f1835**: people walk out; lamps go out level by level (f1840–1880). **forgotten @f1869**: surface time-lapse, with the sky cycling day and night ×3 and the village becoming modern houses (f1869–1905). **man @f1918**: a modern man in a house cellar. **knocks @f1922, wall @f1943**: two hammer swings, the wall breaks (cell fracture), and a beam of daylight spills into the dark tunnel. | Slow push-in 10%/s toward the house cellar; small shake on the wall break | **Darkness** about 30; the beam is the only light |
| B22 | 1980–2088 | Congratulations, you have built Derinkuyu. | **Congratulations @f1980**: every lamp in the city lights up, level by level (f1980–2020). | Big pull-out 25%/s to the full cutaway (f1980–2040), then ease into a 1.6 s hold (f2040–2088) | Golden hour: sun at 15°, warm city below, sky #2B3A55 at the top |

**Count:** 22 beats and about 36 camera moves. Moves overlap sentence boundaries and lead the voice-over by 12–20 frames, as in the reference.

---

## 5. Assets

Download following CLAUDE.md: search → import → customise. Save under `assets/derinkuyu/`.

| Asset | Source to try | Notes |
|---|---|---|
| Fairy chimneys / Cappadocia rocks | Sketchfab | Surface backdrop |
| Tuff / sandstone rock textures | Poly Haven | Layered cut face; use triplanar on the boolean faces |
| Dry grass, shrubs | Poly Haven | Surface scatter |
| Villagers ×3, period clothing, **rigged** | Sketchfab (rigged medieval peasant) + Mixamo clips | Dig, walk, push, pull-rope, crouch |
| Raiders ×3, **rigged** | Sketchfab (rigged medieval soldier) + Mixamo | Walk, crawl, strike, pour |
| Goat, donkey, **rigged** | Sketchfab | Walk, stubborn idle |
| Horse silhouette | Sketchfab or Poly Pizza | Static is fine; shown as a translucent white "ghost" for scale |
| Modern man, **rigged** | Mixamo character | Hammer-swing clip |
| Oil lamps, pots, jars, wine press, trough, hay, bucket, well, hammer | Poly Haven / Sketchfab / Poly Pizza | |
| Modern houses | Sketchfab | For the time-lapse |
| Font | **Fredoka Bold** (Google Fonts, OFL) | Captions and stats |

**Hand-built (allowed exceptions):**
- tuff block and cutters
- shafts and tunnels
- water surfaces
- arrows, outlines, dimension line, stat text

---

## 6. Effects

| Effect | How |
|---|---|
| Carve dust and chips | Particle burst on each cutter (40–80 chips, tuff colour), plus a small volumetric dust puff |
| Lamp flame | Emissive teardrop with a noise-driven scale flicker; the point light's strength is driven by the same noise |
| Lamp death | Flame scales down over 12 frames, light strength goes to 0, and a grey smoke wisp rises |
| Air arrows | White 3D arrows (bevelled, soft shading) animated along curves with a follow-path offset; pale-blue tint on "cool" |
| Daylight beam | Spot light plus a volume cube in the shaft, density 0.02 |
| Water | Pale-blue glossy plane; the level is keyframed rising, with a slight ripple normal map |
| Poison | Green liquid stream (a simple fluid sim or an animated mesh) |
| Outline highlight | Curve with a 2 cm bevel, emissive #F5B88A; animate Bevel End 0 → 1 over 20 frames |
| Stat text | Fredoka 3D text or post overlay, #FFD23F with a dark stroke. Scale 0 → 1.1 → 1.0 over 8 frames; shrink off over 6 frames |
| Wall break | Cell fracture with a rigid-body or keyed fall, plus a dust burst |
| Crowd | Low-poly people instanced on the room floors, scale-in staggered |
| **Prop entrances** (STUDY §6) | Mix four styles instead of only scale-pops: **fly in on an arc and settle** with a small bounce (jars, hay, pots, bunks); **drop in** (the door discs); **extrude/grow** (carving, water rising, tunnel line); **slide** (the horse ghost). Each takes 8–14 frames, ease-out with 5% overshoot. |

---

## 7. Render

- **Engine:** **EEVEE** (raytracing, soft shadows, volumetrics, bloom/glare). This PC has a Quadro M1200 with 4 GB, so Cycles at 1080×1920 would take roughly 1–3 min/frame, which is 35–100 hours for 2,088 frames. The reference look is also EEVEE-class.
- **Colour:** AgX, "Medium High Contrast" look. Motion blur on. Film filter 1.5 px.
- **Output:** PNG 16-bit sequence to `renders/final/`, then encoded in post.
- **Before the full render**, render 6 test frames (f60, f640, f760, f1440, f1660, f2060) and run `_temp/measure_ref.py`-style stats on them. The luma, contrast, saturation and centre − edge figures must fall in the section 2 ranges.

---

## 8. Post

1. **Captions:** from `vo/VO_derinkuyu_words.srt`. One word at a time, Fredoka Bold, white, dark stroke and soft shadow, centred at 52% height, hard swap.
2. **Sound design:** pick strikes, stone rumble and thud, lamp sputter, wind in the shaft, water, goat bleat, hammer, wall crumble, and a low ambient music bed. There must be no silent stretch.
3. **Mix:** voice-over −16 LUFS; final mix −15.5 LUFS integrated, loudness range ≤ 2 LU.
4. **Encode:** H.264 1080×1920, 30 fps, 20 Mbps, AAC 320 kbps.
5. **Final check:** run `_temp/measure_ref.py` on our render and compare it against `reference/MEASUREMENTS.md`.

---

## 9a. Audit against STUDY.md and MEASUREMENTS.md, and the fixes made

| Item | Reference | Plan v1 | Fix in v1.1 |
|---|---|---|---|
| Cuts, time moving, number and length of moves, push/pull, pan | see MEASUREMENTS | within range | — |
| Plain-tilt time | 1.2 / 0 s | 6.4 s | Combine with push/pull and roll; cap at 1.5 s. Affects B1, B7, B9, B12, B15. |
| Rotation time | 4.3 / 11.9 s | 2.4 s | 6–10 s: roll on transitions and orbits at B4, B13, B17, B20, B22 |
| Moves starting with a sentence | 21–23%, camera leads by 0.5–0.7 s | about 63% | Beat-start moves begin 12–20 frames early; about half start on a key word mid-sentence |
| Saturation | 46–51% | about 26% (cream tuff) | Peach-ochre tuff palette, 45–60% saturated |
| Pixels > 192 | 0.5–3.1% | sunlit cream about 197 | Sunlit rock at luma 150–180 |
| Pixels < 64 | 40–63% | risk | Unlit rock frames the rooms; darkness beats |
| R − B warmth | +36 to +47 | risk | Warm palette, 2,200 K lamps, 5,000 K sun |
| Camera through the rock face | in both videos | missing | B8, f574–620 |
| Arc-and-settle prop entrances | stones, logs, lid | missing | Section 6, "Prop entrances" |
| Orange-and-teal ending | cave video | partial | B22: dusk sky #2B3A55 at the top against the warm lamp-lit city |
| Captions at 52% height | both videos | yes | Also keep focal actions out of the 46–60% band, so the word never covers the action |

**Re-check after rendering:** run `_temp/measure_ref.py` on the blockout preview (camera stats) and on the final (colour). The numbers must land within the reference range.

## 9. Build order

| Step | Work | Review |
|---|---|---|
| 1 | **Blockout**: tuff block, cutters, primitive stand-ins for characters and props, camera fully keyed to this beat sheet, voice-over on the timeline. Render a 540×960 EEVEE preview. | **You review the timing.** |
| 2 | Assets: import, scale, customise; Mixamo animation. | — |
| 3 | Look dev: materials, lights, test frames checked against the numbers. | — |
| 4 | Effects: dust, lamps, arrows, water, outlines, stats. | — |
| 5 | Final render (EEVEE), then post. | — |
