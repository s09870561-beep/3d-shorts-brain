# 04 Visual: "Never Shoot First in a Duel" (visual director / DP, 2026-12-22)

Inputs: `.claude/writers/BRIEF.md` + its ground-truth files (RETENTION 12-22, ANALYSIS 12-21, NEXT6 §1, reference-channel-analytics), `CLAUDE.md`, lookdev / dopamine rules, the bright-world, library-first, sniper, hook-action and review-panel lessons, and `01_topic.md`, `02_hooks.md` (P1 wins), `03_story.md` (Version B wins).

VO this table is timed to: hook P1 (16 words) + body B (85 words) = **101 words, about 36.4 s, 1092 frames at 30 fps** (provisional; it gets re-timed to the locked WAV). Shots marked **[C]** shrink if the showrunner trims to 90-95 words (section 7).

---

## 0. The open risk: when does the gun fire? My call: **fire on frame 1, in extreme slow motion** ("P1-S")

| Option | Frame 1 shows | What the data says | Verdict |
|---|---|---|---|
| **a. P1 as written** (sparks at the lock, shot at ~4 s) | A pistol aimed at you. The sparks cover ~3 % of the frame, so on a phone it reads as "a gun". | That is the **scope** frame (an enemy weapon aimed at you, nothing flying): **76.1 %**. All three hits had the threat already acting on frame 1: the sniper bullet flying (84.4), the splinter snapping in (81.0), the wound ripping (80.0). The swipe happens inside the first second (RETENTION §1), and P1's real event comes at 4 s. | Rejected as the main plan. |
| b. Fire at real speed at ~1 s | A gun, then a blast | A real-speed muzzle blast inside 0-2 s is a luma and motion spike. That is the flop pattern: vest 17.7, Lucas 16.7, against hits at 3.3-7.5 on `hook_motion.py`. | Rejected. |
| c. The ball alone in flight (P3) | A grey sphere | A sphere has no silhouette, so it reads as a marble or pebble (vest lesson: a bullet seen from behind reads as a cork). P3 scored 40/60. | Rejected. |
| **d. P1-S: the shot is already happening on frame 1, at ~1200x slow motion, with the pistol in frame** | The pistol at 64 % of the width. The ball has just left the muzzle (a dark disc against an orange flame) and is crawling at you. | It is the sniper's frame 1 (the projectile already flying at you, camera holding), and the pistol supplies the silhouette the bare ball lacks. Slow motion keeps the first 2 s calm: the flame grows like a flower and the ball creeps a few pixels per frame. | **WINNER** |

**Why d keeps the P1 script unchanged.** "This pistol gets one shot at your heart. And you're going to let him fire first." plays over slow-motion pictures of him firing first. On **"first"** (~4.0 s) time snaps back to real speed: the boom, the ball streaking past the lens, the thud. So the hook's key word still gets the biggest event, and it lands outside the 2-s motion window. Nothing in the VO, captions or hook take changes. Story B5 ("Fire.") becomes the real-speed payoff of this flash-forward, the way the sniper's opening was the payoff of its own story.

**Fallback, same package:** if the slow flame measures > 8 on `hook_motion.py`, or fails the 108 px thumbnail test, shrink the flame to a short glowing tongue and slow the smoke ring further. If it still fails, fall back to P1 as written, using P2's timing (a hammer click at f18), with the blast still on "first".

---

## 1. Frame 1 as a still

**What it is:** Dickinson's flintlock duelling pistol, three-quarter front, **in the act of firing**, frozen at ~1200x slow motion over a clean, bright morning sky. The lead ball sits just in front of the muzzle, a dark disc against the opening orange flame, heading at the lens.

### Composition (1080 × 1920; x from the left, y from the top, in fractions of the frame)
- **Pistol (hero):** box x 0.16-0.80 (**64 % of the width**), y 0.36-0.58. Muzzle crown at (0.27, 0.47). The barrel runs back up-right to the lock at (0.58, 0.42), and the walnut grip curves down to (0.76, 0.56).
- **Axis:** the barrel sits **~25° off the lens axis** (the sniper rule for projectiles is 30-36°; I go 5° tighter so the bore still points at you), with the camera **5° below the barrel line**. At that angle the bore ellipse, the hammer/cock, the frizzen and the grip curve all show in silhouette.
- **Ball:** centre (0.26, 0.49), **9 % of the width** on f1, overlapping the flame. Dull lead with a warm rim and the casting sprue just visible.
- **Flame:** a short cone opening toward lower-left of the lens, x 0.10-0.30, y 0.42-0.55, ≤ 8 % of the frame area. Hot core #FFD08A, edge #FF8A3D. Total emission ≤ 1.5 so AgX doesn't push it pink (dragon lesson).
- **Life on f1:** a pan-smoke curl rising slowly above the lock, 10-15 embers hanging in the air at the pan, and Dickinson's fingers, white linen cuff and tobacco-brown sleeve leaving the right edge (x 0.72-1.0, y 0.46-0.62). The hand sits partly under the Shorts button column, which is fine because it is secondary. **No face.**
- **Background:** sky fills the top ~72 % (pale blue #BFD6EA fading to cream #F2E7D2 at the horizon). A soft horizon at y ≈ 0.72 shows a defocused tulip-poplar treeline (#6E7F70, blue with distance) and a low mist band over a muted meadow (#7F8F5C). Nothing sharp behind the hero.
- **Camera:** 35 mm (Blender: 36 mm sensor, fit Auto, so the 1920 side fits), 0.6 m from the muzzle, **f/8, focus at 0.5 m**. The ball goes slightly soft after ~3.5 s as it nears the lens, which is fine because it reads as speed. No rack focus.

### Light (motivated, warm hero on a cool, clean background)
- **Key/rim:** low sun, **3400 K**, elevation ~12°, behind-left of the pistol (~150° from the camera axis), angle 0.6°. It draws a hot line along the barrel top, the brass furniture, the ball's edge and the cuff.
- **Fill:** a Poly Haven morning HDRI at **0.4-0.5** (cool), plus a 1.5 m area light at **7500 K** front-left at low power, so the lock face and walnut never crush to black.
- **Practical:** a muzzle-flame point light at **2000 K**, radius 0.04 m, animated with the flame bloom. It lights the back of the ball orange and catches the crown.
- **Haze:** a ground mist volume (density 0.006, anisotropy 0.6), only below y 0.75 of the frame.
- **Palette:** 60 % cool, pale sky and mist; 30 % muted meadow and treeline; 10 % warm hero (walnut #6E3F22, brass #B38B45, flame). Luma 65-73, < 1 % crushed blacks.
- **Compositor (CLAUDE.md §5):** Fog Glow at threshold 1.6, mix −0.7 (the flame blooms, the sky doesn't); dispersion 0.004; vignette 12 %; warm mids, cool shadows; motion blur shutter 0.5. Use 8-12 blur steps on the time-ramp frames.

### 9:16 safe zone (sniper typography)
- Top 0-15 % stays clear. The **top stat slot** sits at y 300-398 px (15.6-20.7 %), so the hero stays below 22 %.
- **Captions are fixed at y = 1330 px (69 %).** No key detail in the 66-73 % band.
- Nothing essential in the bottom 25 % or under the right 15 % (the button column).
- **The hero band is y 22-66 %, x 5-85 %.** The ball leaves through the lower-left at the time snap, but only for 1-2 frames.

### Silhouette and thumbnail test (sound off)
At 108 × 192 px: a dark gun shape against pale sky, an orange flame at the muzzle, and a dark dot in front of it. It reads "a gun just fired at me". **This is a gate** before any other shot is built.

---

## 2. 0-5.4 s: one held shot (S01, f1-163)

The camera is locked. It pushes in 1.5 % linearly over f1-118, dips 1.5 % at the impact and is level again by f150, so no axis moves more than 2 %. No cut, no cutaway, no graphic except the yellow stat slot.

**Slow-motion logic:** one "story clock" τ(frame) drives the ball, flame, smoke, embers and recoil together: ~1200x slow until f120, ramping to 1x over f121-124. Build it as `pose(frame)` code, as in skin tag and scope.

| Time / frame | Word | Picture event |
|---|---|---|
| 0.0 s / f1 | "This" | Ball already out at 9 % width, flame opening, embers hanging. Caption "This". |
| 0.35 s / f11 | "pistol" | The muzzle starts its slow flip (0.5°), and a sun glint slides along the barrel's top flat. |
| 0.9 s / f28 | "**one** shot" | The ball's tail clears the crown and the flame closes behind it into a ring. **Yellow "1 SHOT"** pops in the top slot (f28-110). |
| 1.6-1.9 s / f50-57 | "your **heart**" | The ball passes in front of the hottest part of the flame (darkest disc on the brightest orange, the strongest read of the hook). Its spin rolls the sprue into the sun (glint). A single heartbeat thump on the soundtrack. |
| 2.3-3.4 s / f70-102 | "you're going to **let** him" | The black-powder smoke vortex ring rolls off the muzzle and opens **around the ball like a target ring**. The ball grows to ~20 %. |
| 3.4-3.9 s / f103-118 | "fire" | The flame peaks. The pistol's muzzle flip reaches 2°. "1 SHOT" fades out. Music cuts 0.3 s before f121. |
| **4.0 s / f121** | "**first**" | **Time snaps to real speed (f121-124):** a 1-frame streak as the ball leaves lower-left, the full smoke cloud blooms, the real boom, the pistol kicks 10° and settles with a 2 f overshoot. **f125: thud** (it hit you, off screen). Frame dip 1.5 % over f125-131. |
| 4.5 s / f136 | "**Twenty-four**" | **Yellow "24 FT"** pops in the top slot. The smoke drifts right and the pistol hangs smoking. |
| 5.0-5.4 s / f151-163 | "feet." | Level frame, smoke clearing, hold. **First cut at f164 (5.43 s), in the pause before "Two rules".** |

**Motion budget:** in the first 2 s, only the ball (a few px per frame), the slow flame bloom, the drifting embers and a 1.5 % push move. Target **3-7.5 on `hook_motion.py`**, the hits' range. The time snap at 4.0 s falls outside the measured window.

---

## 3. 5.4 s to the end: camera grammar per beat

| Mode | Time | Grammar | Why |
|---|---|---|---|
| A. Slow-shot | 0-5.4 s | Locked-off | Hook rule. |
| B. The rules | 5.4-13.0 s | **Cut** in, then one continuous ground-level crane, then a motivated **whip** | Stays in the real meadow through the 4-8 s cliff (no cutaway until 16.9 s). New threat at 8-10 s: your own second aims at you. |
| C. The draw and the hit | 13.0-20.9 s | Telephoto over-the-shoulder (OTS), then a **cut on impact** to a side-on chest **cutaway window**, then a pull-out | The anatomy stays anchored: coat, arm and sky are in every frame. |
| D. The twist | 20.9-25.3 s | **Whip** off your head turn to an OTS on Dickinson | The rule echo, visually ("RULE 2" returns). |
| E. Misfire and kill | 25.3-29.7 s | **Cut** to a macro, **cut** to the OTS, then a **smoke wipe** | Two short hard beats, then a motivated transition. |
| F. 39 years and the reveal | 29.7-36.4 s | Fly-through into the window, a time-lapse, then a fly-out through the coat into the engraving, then the loop | One continuous move from the story into the $20. |

- **Hard cuts:** f164, f392, f507, f758, f849 = **5 cuts in 31 s (1.6 per 10 s)**. The densest 10 s window has 2. That is inside the ≤ 2.5 the hits show, and 0 before 5 s (`cut_count.py`).
- **Whips:** f297 and f626, each 0.3 s, each motivated by a head turn.
- **Motivated wipes:** smoke (f876-891) and the coat wool turning into the engraving hatch (f991-1010).
- Every gap between new picture events is ≤ 2 s (the shot table lists every event).
- **Face rule:** **Jackson's face is never shown until the engraving.** He appears as OTS, from behind, as a backlit profile at distance, or as a chest crop. The face is the reveal.

---

## 4. Each line gets one picture event on its key word (one FX per meaning)

FX vocabulary, never mixed: **yellow** = numbers (sniper top stat slot, plus the one 3D ground bracket); **peach #F5B88A** = "look at this thing" outline; **pale blue #9FD8FF** = a motion path; the **muzzle flash** = a shot; the **dust puff** = a hit (never the flash, panel rule 3).

| # | Line | Key word, frame | Event | FX |
|---|---|---|---|---|
| H | This pistol gets one shot at your heart. And you're going to let him fire first. | one f28 / heart f53 / let f80 / **first f121** | See section 2 | Yellow "1 SHOT"; real-time snap |
| B1 | Twenty-four feet. Two rules. | Twenty-four f136 / feet f164 / Two f169 | "24 FT" pops, then flies down into a **3D yellow bracket** drawn on the grass from your boot to Dickinson's peg. The two seconds step into frame on "Two". | Yellow |
| B2 | Shoot early, and even your own friend shoots you down. | early f211 / friend f253 / down f289 | Overton's eyes snap to your pistol, his own pistol rises, and his barrel settles **on the lens**. "RULE 1" pops at f197. | Yellow tag; hammer click |
| B3 | Once they say fire, shoot whenever you like. | fire f325 / whenever f358 | Overton's hand rises between the backlit duellists. "**RULE 2 / WHENEVER YOU LIKE**" pops in the top slot. | Yellow + white label |
| B4 | He's a crack shot who never needs to aim. | crack shot f409 / aim f472 | Dickinson's eyes lift to your chest. A **pale-blue swing arrow** draws from his lowered muzzle up to your heart: down to level in one move. | Pale blue |
| B5 | Fire. His bullet cracks your ribs, beside your heart. | Fire f487 / bullet f508 / cracks f540 / heart f585 | Overton's arm drops. Dickinson's arm snaps along the arrow, then the flash. Cut on impact: **dust puff** off your coat. The window opens, a rib cracks, the ball stops beside the beating heart. | Flash; dust; anatomy |
| B6 | You don't fall. | fall f615 | Pull back: you stand straight, left arm pressed across your chest (Parton, LoC). | none |
| B7 | Going second was never a mistake. The rule says whenever you like. | mistake f676 / whenever f727 | **Peach outline** traces Dickinson's empty, smoking pistol. The "RULE 2 / WHENEVER YOU LIKE" graphic **returns** exactly as at B3. Your pistol rises slowly into the foreground. | Peach; yellow echo |
| B8 | Your pistol doesn't fire. You pull the hammer back, and kill him. | fire f790 / back f838 / kill f865 | Finger pulls, **nothing** (no spark, no click). The thumb drags the hammer **into frame from above** and it locks at full cock with a click. Then your flash, and Dickinson drops behind the smoke, soft. | Flash |
| B9 | This bullet stays in your chest for thirty-nine years. | bullet f897 / thirty-nine f949 | Back in the window, heart beating. **Yellow counter 1806 → 1845, landing on "39 YEARS"**. The sky beyond the window time-lapses, and the hair edge at frame top turns white. | Yellow |
| B10 | You're Andrew Jackson. The face on the twenty-dollar bill. | Jackson f1025 / bill f1085 | The coat wool becomes the engraving hatch, and the pull-back reveals the **face**. Then the note in a hand against sky, with the lead ball pressed into the portrait's chest. | none (the face is the payoff) |

**Fact guardrails in the picture (from 03_story):**
- Never show the hammer resting at half-cock, and never show a spark on Jackson's misfire.
- No button and no deflection.
- No wound on Dickinson, and nothing that shows where he was hit.
- Show Jackson's coat hanging loose (the window shows the gap between coat and ribs), but **never outline it** and never imply it was worn on purpose.
- No distance on screen except 24 ft. No calibre, speed or "two inches".
- Period checks: flintlocks only (no percussion caps, which are ~1820s+), no tricorns, no Revolutionary War uniforms, no Western revolvers.

---

## 5. Ending and loop

- **Payoff on the last word:** "bill" (f1085) lands on the full read of the note. The engraved Jackson sits in the oval, the "20" corners read, and the small lead ball is pressed into the engraved coat at the left breast. Last frame f1092, **0.23 s after "bill", with no tail** (brief rule 9: DNA lost 17 points on its tail, the sniper lost 0).
- **Loop lock:** the S12-S13 pull-back ends on the **exact S01 camera transform and 35 mm** (`CAM_RIG_MASTER`). The note set is built 0.28 m in front of the S01 camera, in the meadow. The sky around the note *is* the S01 sky, and the pistol waits hidden behind the note.
- **Match:** on the last frame, the ball on the note sits at the S01 f1 ball's screen spot (0.26, 0.49). The note paper (#E9E6D3) is graded to the f1 horizon cream. At the loop the note vanishes and the same dark ball is now flying at you from a firing pistol. The loop is polish (views per viewer 1.00-1.04), but it costs nothing here.
- **The note is not a copy of real currency:** a one-sided, stylised note built from the public-domain BEP engraved portrait, a generic green guilloche, "20" numerals and "TWENTY DOLLARS". No serial numbers, seals, signatures or real security features. US rules restrict currency reproductions (18 U.S.C. 504); this is not legal advice, so have a human check it before upload.

---

## 6. Asset list (library first; procedural only where marked)

| Need | Used in | Library search terms | Kit / fallback |
|---|---|---|---|
| **Flintlock duelling pistol** (one model as a cased pair; Dickinson's copy gets a wear variant). Cock, frizzen, trigger and pan must be separate objects, or split after import. | S01, S04-S05, S08-S10 | **Sketchfab:** `flintlock pistol`, `dueling pistol`, `duelling pistol`, `Wogdon` (the Hamilton-Burr maker), `Manton pistol`, `Georgian pistol`, `flintlock` (downloadable, CC-BY/CC0). **BlenderKit:** `flintlock pistol`, `dueling pistol`, `antique pistol`, `black powder pistol`. | Fallback: `generate_3d` (Rodin/Hunyuan) from a CC0 Met Museum open-access photo (search the Met collection for `flintlock dueling pistol`). Cleanup: real scale (~0.38-0.40 m long); walnut roughness through Map Range 0.55-0.85; steel bevels 0.008 m. |
| **Lead ball** | Everywhere | none | **Procedural:** a 15 mm sphere with a sprue flat, a faint mould seam, micro dents, and an oxidised lead shader (albedo 0.18-0.25, roughness 0.45-0.6). |
| **Jackson** (tall, gaunt, ~1.85 m) | S02-S10 (never the face) | Body: **Eric Rigged 001** (Renderpeople, Sketchfab, CC BY; already in the DNA and snow sniper kits). | Re-dress (below). Hair: HumGen3D, sandy grey going white in S11. |
| **Dickinson** (26, his own silhouette) | S01 (hand), S02, S04-S05, S08, S10 | Body: Renderpeople **Nathan** (sky-bullet kit). Never clone Eric (panel rule 13). | Tobacco-brown coat, buff waistcoat, short Regency crop. |
| **Overton** (Jackson's second, ~53, grey) | S02-S05 | Body: Renderpeople **Manuel** (sky-bullet kit). | Charcoal coat, grey hair. |
| **Catlett** (Dickinson's second) | S02, S08 (background, soft) | Re-use Manuel or the scope kit's "Animated US Soldier" body, with a different coat and hat. | Background only. |
| **1806 clothing:** long, loose frock coat or tailcoat with a high turned collar, waistcoat, stock/cravat, breeches, top or Hessian boots | All characters | **Sketchfab:** `regency coat`, `tailcoat`, `frock coat`, `18th century coat`, `napoleonic coat`, `redingote`, `greatcoat`, `regency man`, `18th century gentleman rigged`, `colonial gentleman`, `founding father`. **BlenderKit:** `frock coat`, `tailcoat`, `regency`, `waistcoat`, `cravat`, `riding boots`, `hessian boots`, `breeches`. Also look for complete rigged period men (`18th century man rigged`, `regency gentleman`); if one fits, use it for Dickinson or Overton. | Fallback: `generate_3d` coat from a public-domain 1806 fashion plate (search `Costume Parisien 1806` on LACMA/Met), then Data Transfer weights (Lucas lesson). Jackson's coat gets a cloth pass so it **hangs loose**. Characters breathe in every hold (panel rule 4). |
| **Hands** (trigger, thumb, note) | S09, S13 | Reuse `assets/human_base_meshes/hand_rig.blend` (splinter / skin tag kit). | Period cuff and sleeve in S09; a bare modern wrist in S13 (your hand holding your $20). |
| **Rib cage** | S06, S11 | Reuse `assets/vest/bk/skel.blend` (BlenderKit skeleton, vest kit). | One rib gets a crack line plus a chip (procedural). |
| **Heart** (beating) | S06, S11 | **Sketchfab:** `beating heart`, `human heart animated`, `realistic heart`, `anatomical heart`. **BlenderKit:** `human heart`. Optional lungs: Sketchfab `lungs`. | If it is static, animate the beat with shape keys or a lattice at ~70 bpm. |
| **Cutaway window** | S06, S11 | none | **Procedural** boolean iris with the vest / skin tag section shaders (skin edge #E8B9A0, ivory ribs ≤ 0.8 albedo). The coat, arm and sky stay in frame (bright-world lesson). |
| **Field at Harrison's Mill, Red River, Logan County KY** (a poplar river bottom on a bright May morning) | S01-S10 | **Poly Haven HDRI:** search `morning`, `sunrise`, `misty`, `meadow` (candidates `spruit_sunrise`, `kloofendal_misty_morning_puresky`; verify the names). **Trees:** BlenderKit `tulip poplar`, `poplar`, `sycamore`, `cottonwood`; Sketchfab `poplar tree`. **Ground cover:** Poly Haven models `grass_medium`, `dandelion`, `fern`; Poly Haven ground textures `forest ground`, `aerial grass`. | Trees beyond 15 m only, as a soft band (no busy middle). Mist is a procedural volume. |
| **Duel pegs** | S02, S04, S08 | none | **Procedural** wooden stakes with a Poly Haven bark/wood texture. |
| **Muzzle flame, smoke ring, embers** | S01, S05, S10 | `JangaFX free VDB` (snow sniper used JangaFX CC0 clouds), `EmberGen muzzle flash VDB`, `black powder smoke VDB`. | **Slow segment: procedural.** Geometry Nodes / shader volume with animated noise, keyed directly to τ(frame), so the motion budget is controllable. Real-time burst: a Mantaflow or VDB bake. |
| **$20 note** | S12-S13 | **Portrait:** Wikimedia Commons `JACKSON, Andrew-President (BEP engraved portrait).jpg` (US government work, public domain). Reference: Thomas Sully's 1845 portrait (NGA open access) and the 1852 Welch engraving after Sully. | **Procedural** paper plane with a slight bend, plus a composed texture (section 5). Front fill so the engraving reads against the backlight. |
| **Graphics** | All | none | **Procedural:** sniper typography (`overlay_*.py` ASS: captions at y 1330, one top stat slot), the 3D "24 FT" ground bracket, the pale-blue swing arrow (curve), the peach outline (curve or Grease Pencil, above the Fog Glow threshold, screen-size clamped; panel rule 14). |

**Kits to reuse:** Eric/Nathan/Manuel (DNA, snow sniper, sky-bullet), hand rig, vest skeleton, body-cutaway shaders, Poly Haven sky workflow (Lucas, sky-bullet), sniper typography, `whoosh_engine.py`, the `mix_ss.py` template, `path_check.py`, `scrpos.py`, `hook_motion.py`, `cut_count.py`, and the heartbeat recording 428874.

**New SFX to source** (real recordings, CC0): flintlock shot, flint strike, hammer cock click, black-powder boom, morning birds. Reuse the rib-crack snap 388020 and cloth foley 320876.

---

## 7. If the showrunner trims to 90-95 words

| Cut | Words | Shot that shrinks | Frames saved |
|---|---|---|---|
| "Two rules." (first cut, per 03_story) | −2 | **S02 [C]**: the seconds are already standing at the cut, and the RULE 1/RULE 2 tags still carry the count | −25 |
| "even" in B2 | −1 | **S03 [C]** | −4 |
| B4 "who never needs to aim" (the Parton-only claim, the weakest fact) | −5 | **S05 [C]**: drop the swing arrow; the arm snap on "Fire." still shows speed | −50 |
| **Total** | **−8 → 93 words** | | **~1013 frames (33.8 s)** |

Do not trim B7, B8, B9 or B10: they hold the twist, the twist's payoff, the number and the reveal.

---

## 8. Build gates (in this order, before the rest of the reel)
1. A still of frame 1 at full resolution, plus the 108 × 192 thumbnail. The pistol must read; the hero must be ≥ 60 % of the width.
2. A blocking playblast of f1-163 with a temp VO. `hook_motion.py` must give ≤ 8 for 0-2 s, and `cut_count.py` must give 0 cuts before 5 s.
3. FX readability (panel rule 1): the ball must be ≥ 25-40 luma off its background on every frame of S01, and the dust puff, swing arrow and peach outline must be inside the safe zone on their words.
4. Camera path lint: no pass through characters; the whips stay ≤ the designed turn rate; no hidden lens, DoF or exposure switch at the wipes (ramp them over 8-15 f).
5. Gate 2 preview with the graphics and a temp sound bed in it (panel rule 11), then the 15-agent panel.

---

## 9. Shot table (provisional, 30 fps, 101 words ≈ 1092 frames; re-time to the locked VO)

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| S01 | 1-163 | Threat, calm (slow-shot) | 35 (f/8, focus 0.5 m) | Locked-off, 0.6 m off Dickinson's muzzle, barrel ~25° off the lens axis. The pistol fires in ~1200x slow motion and the ball crawls at the lens. Time snaps to real speed on "first". | Linear 1.5 % push f1-118. Time ramp 1200x → 1x over f121-124. Recoil kick and settle f121-140 (2 f overshoot). Dip 1.5 % f125-131, level by f150. Hold f150-163. | No shake. Embers hang; smoke ring frames the ball f70-102. Yellow "1 SHOT" top slot f28-110. Music cut f112. Boom f121, thud f125. Yellow "24 FT" f136. |
| S02 [C] | 164-196 | Ground truth (the rules) | 24 | **CUT.** Boot-level low wide down the 24 ft line: your left boot in the foreground, Dickinson at the far peg, backlit poplars and mist. | Ease-out push 0.6 m f164-196 | The "24 FT" label flies from the top slot into a 3D yellow bracket drawn on the grass from your boot to his peg (f164-180). The two seconds step in on "Two" (f169-190). Soft whoosh. |
| S03 [C] | 197-296 | Betrayal | 24 → 35 (eased inside the crane) | Same camera, no cut. Crane up 0.7 m and pan left 35° to Overton beside you; dolly to a medium as he raises his pistol at the lens. | Bezier crane f190-215. 8 f hold after the head snap on "early" (f211). Pistol raise f245-262. Settles on the lens f289 with a 2 f overshoot. | Yellow "RULE 1" f197. Hammer click f253. 1.5 % push-kick f289. No shake. |
| S04 | 297-391 | The race (rule 2) | 85 | **WHIP**-pan right, motivated by Overton turning to the field. Lands on the classic side profile: both duellists backlit, pistols pointing down, Overton between and behind them. | Whip f297-306 (0.3 s, 8-12 blur steps), 3 f settle. Linear lateral truck 0.4 m f306-391. | Overton's hand rises on "fire" (f325). Yellow "RULE 2" plus a white "WHENEVER YOU LIKE" label in the top slot (f358). Sun rim on both silhouettes. Whoosh from the camera path. |
| S05 [C] | 392-506 | Hunter's eye | 100 (f/4) | **CUT.** OTS over your right shoulder (face hidden) on Dickinson 7.3 m away; Overton soft in the background left. | Ease-in push 3 % f392-470. 15 f hold. His arm snap f487-495. | Pale-blue swing arrow from his lowered muzzle up to your chest (f455-475). The arrow dissolves as his arm follows it. Overton's arm drops on "Fire" (f487). Muzzle flash f496 (leading shutter). Real shot SFX. |
| S06 | 507-596 | Surgeon (cutaway window) | 50 | **CUT on impact.** Side profile of your chest from the left at chest height, sky behind. A round cutaway window irises open at the hit point. | Impact jolt 3 cm f508-514, 2 f overshoot. Iris f520-530. Slow push 3 % f530-596. | Dust puff off the coat (f508; its own FX, not the flash). Slow-motion replay inside the window: the ball goes through the coat layers, then a white rib crack line plus a chip (f540, 1 % camera micro-kick, snap SFX). The ball stops beside the heart; the heart pounds once on "heart" (f585). The loose coat's gap is visible but has no outline. |
| S07 | 597-625 | Stoic | 50 → 35 | Same camera, no cut. The window irises shut; pull back and crane down to a low-angle medium-full of you from behind-left. | Ease-out pull f597-625 (0.95 s) | Left arm presses across the chest on "fall" (f615). Coat settles 2-4 f later. Body straight, boots and grass in frame. Breathing hold. |
| S08 | 626-757 | Twist (rule 2 payoff) | 85 (f/4) | **WHIP**-pan right off your head turn to an OTS on Dickinson stuck at his peg; your pistol rises into the soft foreground. | Whip f626-635, 3 f settle, 12 f hold. Pistol rise f700-750 (ease in-out). | Catlett waves Dickinson back to the peg (f640-665). Peach outline draws on his empty, smoking pistol (f676-722). "RULE 2 / WHENEVER YOU LIKE" returns in the top slot, the same graphic as S04 (f727). |
| S09 | 758-848 | Mechanic (macro) | 100 macro (f/4, focus on the trigger) | **CUT.** Side-on macro of your lock, trigger and finger. The frame top crops the hammer's starting position. | Locked with a 1 % breathing drift. Finger squeeze f785-795. Thumb drags the hammer into frame f826-840; it locks at f840. | No spark and no click on the failed pull (silence plus a cloth/finger creak). Hard click at full cock (f840). Cuff and navy sleeve in frame; meadow and sky soft behind. |
| S10 | 849-891 | Verdict | 85 | **CUT.** Tighter OTS, your muzzle in the foreground. | Hold. Recoil kick 4 f (f865-869) plus a settle. | Your muzzle flash (f865; same FX object as Dickinson's: "a shot"). The smoke blooms right. Dickinson drops behind the smoke, soft, no wound (f866-880). The smoke fills the frame f876-891 (wipe). |
| S11 | 892-990 | Time (39 years) | 50 | Motivated fly-through: out of the smoke into the chest window, three-quarter front-left; coat rim and sky around it. | Ease-out arrival f892-915. Slow push 2 % to f990. | The heart beats steadily. Yellow counter "1806 → 1845" (f949-975), landing on "39 YEARS" (f975). The sky beyond the window rim time-lapses (clouds stream, the sun arcs; minimum luma 80, no night, no shadow edge faster than 6 f). The hair edge at frame top turns white. |
| S12 | 991-1040 | Reveal | 50 | Fly-out: pull back through the coat hole into macro wool. The wool hatch crossfades (6 f) into the engraving hatch of the portrait's coat, then pull back to reveal the engraved face. | Ease in-out f991-1033. 8 f hold on the face (f1025-1033). | Paper grain. The face lands on "Jackson" (f1025). No outline: the face is the reveal. Music lift. |
| S13 | 1041-1092 | Loop | 50 → 35 (eased f1041-1086) | Same camera: pull back to the stylised $20 in a hand against the pale morning sky. It ends on the exact S01 camera transform. | Ease-out pull. The final 6 f are locked and equal the S01 f1 transform (`CAM_RIG_MASTER`, 35 mm). | The lead ball pressed into the portrait's chest sits at the S01 f1 ball's screen spot. The "20" corners read on "bill" (f1085). Music lands on its final note on "bill". End at f1092 (≤ 0.3 s after "bill"); no tail. |

*Reply 'Approved' to build this in Blender via MCP, or tell me which shots to adjust.*

---

## Sources
- Duel facts, rules (24 ft, the seconds' pledge, "as soon as they please"), half-cock dispute, Parton details: see `03_story.md` §2 fact table ([Papers of Andrew Jackson Vol. II](https://trace.tennessee.edu/utk_jackson/5/), [Parton 1860](https://archive.org/details/lifeofandrewjack01partuoft), [LoC Law blog](https://blogs.loc.gov/law/2015/04/frontier-racing-and-injured-pride-the-duel-between-andrew-jackson-and-charles-dickinson/), [History.com](https://www.history.com/this-day-in-history/may-30/andrew-jackson-kills-charles-dickinson-in-duel)).
- Duel site, Harrison's Mill on the Red River, Logan County KY: [Wikipedia, Charles Dickinson](https://en.wikipedia.org/wiki/Charles_Dickinson_(attorney_and_duelist)). Not re-checked in a primary source.
- The $20 portrait comes from Thomas Sully's Jackson portraits; sources differ on the exact intermediate work: [U.S. Senate, Welch engraving after Sully](https://www.senate.gov/art-artifacts/historical-images/prints-engravings/38_00963.htm), [Historic New Orleans Collection](https://hnoc.org/node/1501), [NGA, Sully 1845](https://www.nga.gov/artworks/1128-andrew-jackson), [Wikimedia Commons, BEP engraved portrait](https://en.wikipedia.com/wiki/File:JACKSON,_Andrew-President_(BEP_engraved_portrait).jpg).
- Channel data: `reference/channel_analytics/RETENTION_2026-12-22.md`, `ANALYSIS_2026-12-21.md`, `NEXT6_2026-12-21.md` §1 (hook_motion: hits 3.3-7.5, flops 10-19; scope 76.1 %); sniper picture analysis in `.claude/lessons/project-sniper-pipeline.md`.
- Unverified, so not used on screen: the ball's calibre and speed (the 1200x slow-motion factor is a picture choice, not a claim), the exact pistol make, the coat colours (period-plausible picks).
