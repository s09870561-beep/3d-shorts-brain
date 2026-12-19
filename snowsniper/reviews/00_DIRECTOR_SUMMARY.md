# Director summary: SNOW SNIPER (Simo Häyhä), Gate 2 (preview v2)

**Verdict: FIX THEN SHIP.**

The skeleton is the best we have written:
- a "you" hook with a number;
- a three-rung problem-and-fix ladder;
- an enemy-scope motif that snaps onto each giveaway;
- a hunter-becomes-hunted turn, a famous real name, and a measured-seamless loop (seam 1.22).

The topic sits in the hottest category of the outlier scan (true war stories), and it follows straight on from our 6.9 M sniper reel.

**What is wrong is the picture of the payoffs, not the plan.** Six beats exist only in the voice:
- the hook's "enemy sniper": 4 frames of blank snow;
- the gold breath cloud: grey on white;
- the "blasts" plume: darker than the sky;
- "you fire first": no target, no result;
- "shatters your jaw": the burst sits at the muzzle and he doesn't react;
- the glint plant: off-screen.

Several frames also look broken:
- 2 pure-white frames at f653;
- the camera flies through Simo's head (f695) and through tree crowns (f739, f934);
- night strobes in S18;
- a muddy-dark hospital.

None of this needs a VO or shot-table change. Almost all of it is code in `s_shots.py`, `b7_fx.py`, `post.py`, `assemble.py` and `mix_ss.py`, then one preview v3 (about 2.5 h). The final-render pipeline has one blocker (sub-frame samples leak across cuts) that must be fixed before the 25-36 h render starts.

**Panel scores:** hook 6, story 6, facts 7, camera 5, lens 6, light 6, colour 5, anim 4, composition 5, lookdev 5, vfx 4, sound 6, captions 6, **QC FAIL** (preview passes; the final-render pipeline fails on cut-frame sample leaks), **director 5.5** (about 8 after the must-fix list).

---

## Part 1: whole-reel verdict

**Production value: the 3 things that cheapen it most**
1. **Invisible payoffs.** Every giveaway and FX that carries the story (breath, plume, glints, bullet, impact, scope glass, the S17 result) is either the same luma as its background, off-frame, or under the right-edge button column. A studio's FX are the brightest, warmest thing in frame on the word. Ours are measured 2-11 luma away from their surroundings.
2. **Mannequins.** Both men are frozen: no breathing, blink or reaction to being shot. Simo's hood is a white egg with a moiré weave. The enemy is a grey copy of Simo with a beanie, and his eye floats 6-8 cm below his own scope at the reveal.
3. **Glitch frames.** Blank-snow flips in the hook, flying through a head and two tree crowns, 2 white frames, night frames that drop to luma 26 in 3 frames, and a white → black → lamp strobe into the hospital. There is also no lens FX at all (no bloom, vignette or dispersion; CLAUDE.md §5), so flashes read as stickers.

**Originality.** This is our own direction, not a copy. The enemy-scope crosshair locking onto your breath (f105-123) and onto the puff (f292-316) is new and is the reel's best image. The one image people would share is the iron-sight front post landing on HIS glint (S17), but today it doesn't read. That is the single most valuable fix after the hook.

**Emotional arc.**

| Phase | Frames | State today |
|---|---|---|
| Curiosity | f1-44 | Pretty but static. The danger exists only in the words. |
| Tension | f77-136 | Broken by the blank-snow flips, then recovered by the S04 lock. |
| Clever fix 1 | S05 | White on white, so it doesn't read. |
| Clever fix 2 | S09 | A plastic straw on a grey decal. |
| Fix 3 | S11-S14 | Reads, but the holds are dead. |
| Twist | S15-S17 | **Flat:** the glint is a dot, the glass is a dark void, and the shot has no target. |
| Second twist | S19 | **Flat:** it reads as Simo firing again. |
| Awe | S21 | Static, faceless, the coldest shot in the reel. |

The arc is all there in the VO. The picture drops it at the turn and at the jaw.

**Packaging / frame 1 as the de-facto thumbnail.**
- What works: the frosted face is about 70 % of the width, warm against cool, on your body.
- What fails our own frame-1 rule ("small familiar thing on your body + danger, already happening"):
  - no danger is visible;
  - nothing is happening yet (the frost is already full on f1);
  - the saturated orange stock takes about 25 % of the frame and pulls the eye.
- Fix in WP9.

**Benchmark score.**

| Compared with | Score | Why |
|---|---|---|
| youmadeit3d | 5/10 now, 7.5 after fixes | |
| Zack's best | 5/10 now, 7 after fixes | Zack's clarity of action per beat is higher. |
| Our sniper reel | 5.5 vs about 7 for the sniper | The sniper's hero object (the bullet) was readable in about 65 % of frames. Here the hero objects (cloud, plume, glint, bullet) are readable in well under half of their beats. |

**Honest odds.** No plan guarantees 20 M.
- Our own data: every Short at ≥ 80 % "stayed to watch" broke out (sniper 84.6 % → 6.3 M), and every one under 77 % stalled under about 100 k.
- As it stands, the hook (static face to f44, blank snow at 2.6 s) predicts mid-70s stayed. That is the stall band.
- The hook package (WP1 + WP9 + the hook sound) is what moves it toward 80 %+. That is the difference between ~100 k and a breakout.
- Simo Häyhä is a heavily covered topic, so the reel has to win on execution: the scope motif and the "you" ladder. It can't win on novelty of fact.
- A realistic breakout ceiling is the sniper's range (millions). 20 M would need the topic to travel beyond our feed.

---

## Part 2: merged panel

### Conflicts resolved
| Topic | Reviewers | Decision | Why |
|---|---|---|---|
| S07/S10 plume framing | comp: swing 35-40° to a front 3/4; vfx: shift along the bore + 28 mm; hook: dark trees behind | **Swing about 30-35° toward the muzzle so the spruce wall sits behind the plume. Muzzle at about x 60 % on f246, 28-35 mm. Same camera in S10.** | Dark backing does more for plume legibility than any emission. One framing fixes S07, S10 and the S10 ghost overlay. |
| S07 sky vs plume | colour: repaint the sky gradient | Not needed if the plume sits on trees; **should-fix** only. | Cheaper, and it doesn't touch the S19/S21 skies. |
| S16 end | story: replace with a 4th enemy scope view on your hood; lens/light/comp/colour: fix the glass | **Keep the approved push, stop it at 0.25-0.30 m. GLINT_E flashes on the glass (peak on "you", f639). Comp a bright reflection plate of the clearing in `post.py`.** The 4th scope view goes to next reel. | The approved table plus the f655 centre-match into S17 is the best transition in the reel. |
| S20 eyelids | light: keep black; colour/vfx/camera: warm backlit lids | **Warm backlit lids (luma 30-120), whitein extended to f870, plus a lid flutter landing on "wake".** | The white → black swing (253 → 12 in 7 f) is measured as a strobe by 3 reviewers. |
| S20 exposure | colour: exposure key; light: real lights | **Lights in b15** (window 800-1000 W, ceiling fill 60-80 W 2700 K, calendar key 40 W, bulb emission 9 → 3). | S20 is re-rendered anyway, and lights fix the "grey paper" without a lifted, flat look. |
| S17 sight picture | lens: eye 0.30 m back, f/11; comp: narrow FOV 1.6x, post 4-6 % | **Eye 0.30 m behind the notch, 60 → 85 mm, f/11, eye lowered so the notch fills the bottom ~30 %. The glint is a 3-4 % star sitting just above the post tip (6 o'clock hold).** | The legible target matters more than a big post. Keep the post on the f655 glint screen point. |
| S17 after the shot | story: cut to a 100 mm tele; hook: rack focus | **Rack focus post → tree line f675-690. The star dies on f671-676, and a snow clump (≥ 3 % width) slides off the branch.** | One camera, no new cut (approved table), and it kills the 12 f freeze. |
| S18 counter | captions: drop the "500" caption; hook: re-time the roll; facts: a single slam is less "game score" | **Start the roll at f730, reach 500 by f748, and drop the "500" word caption (f744-763).** | It keeps the scale beat and removes the two-numbers clash. |
| S18 nights | story: one night; light: floor 0.55 + moon; vfx: cap 0.55 and ease | **One night cycle (cycles 1.5 → about 1), night luma 80-95, dusk ≥ 8 f, time-lapse eased in over f702-728, sparkles sun-gated.** | It also fixes the QC strobe at f706-724 (a photosensitivity risk). |
| f993 card | facts: "THE WHITE DEATH"; story: add the nickname at f965 | **Change the f993 card to "THE WHITE DEATH" (same size and timing), and add it to the fact table.** | The VO already says "deadliest". The card adds a new, quotable fact instead of doubling a disputed claim. |
| f16-37 caption | story "-40°"; captions "Forty"; colour: coral on skin | **"Forty" in white.** | Matches the sniper spec (spelled-out numbers). The stat pop carries the digits. |
| Scope views: hood visible | vfx: scope-only berm; comp: tilt the scope cam; anim: drift | **`SCOPE_BERM` with `visible_camera` only in S04/S06/S08/S12.** In S06, start the sweep 0.9 m off the hood. | It doesn't change the approved reticle framings, and it keeps the dark backdrop that makes the cloud read. |
| S19 angle | hook: a new 3/4-rear angle; comp: shift 0.6 m to the stock | **Keep the side angle, but reframe the hood to x 30-40 % and push 50 → 65 mm.** | S07/S10 move to a front 3/4 (above), so S19's side view becomes visibly new for free. |
| Lens FX | lens: Blender compositor | **Do it in `post.py`** (bloom above a threshold, 12 % vignette, 0.4 % radial CA). | CPU-only, tunable without re-render, and it can't bloom the sunlit snow by accident. |

### Cost scale used
Every 3D change is re-rendered in the final anyway, so render cost here means the **preview check**.
- **S** = post, mix, caption or code that is verified without a 3D render.
- **M** = a shot-code change, checked in preview v3 (< 100 frames each).
- **L** = an asset swap or rebuild.

## Must fix before upload (ranked by impact / cost)
| # | Frames/Shot | Problem | Fix | Owner craft | Impact | Cost |
|---|---|---|---|---|---|---|
| 1 | f1-136 hook audio | The hook is 0.7 dB *quieter* than the body. The -40 slam is -14.4 dB under the voice. The frost cracks are masked by 10-12 dB. The user has rejected weak hook sound before. | Slam phone-band body `cue(167080,16,-4,…,bus='hero',lo=150)`, thud sat .5 → 1.2. Cracks f12-21 and the S04 lock on the hero bus. Fx carve 10 → 4 dB inside FR<137. Target: hook non-voice ≥ body +3 dB. | sound | 5 | S |
| 2 | final render, every hard cut | Sub-frame samples render the PREVIOUS shot: a 43-50 % double exposure on f105/197/215/292/372/448/471/565/928. | Clamp the sample times to the shot's own range in `render_final.py` (QC snippet). Use a leading shutter (`lo=f`) on flash frames f233/376/670/833. | QC | 5 | S |
| 3 | f653-654 S16→S17 | 2 pure-white frames: the S17 camera starts inside the GLINT_E card. | `g=0 if f<657`, or scale the card `min(1.8, 0.05*dist)`. Hide any glint closer than 5 m. | vfx/lens | 4 | S |
| 4 | f77-90 S03 | The dash turns 137° in 1 f. f79-82 are blank snow on "enemy", and the enemy first reads at f87. | Drop `keep_in` in S03. Slerp from the S02 f76 direction to the enemy over f77-81, pitch ≥ -15°, path 1.5-2 m. Land on him by f83. Swing to a 3/4-rear-right over-the-shoulder over 8 f (f86-94), with the scope at about 12 % of the width. | camera/hook | 5 | M |
| 5 | f47-78 S02 | The breath is lilac-grey (+11 luma over the snow), not gold, and 0.9 m wide. The glint plant is off-screen (f69-73), with no horizon f63-74. | `MAT_BREATH`: glow 0.25 → 0.8, scatter colour (1, .86, .72), aniso +0.6. Exhale size 1.25 → 0.8, life 64 → 40. Crane: one slerp f58-74, pitch ≥ -35°, `p_top` 1.5 → 1.0 m. Glint retimed to f73-80, peak f76, glow 20+, about 4 % star, projected inside the safe zone (about 280, 567 px). Target: core Y 225-235, ≥ 40 luma over the background. | vfx/colour/camera | 5 | M |
| 6 | f1-44 S01 (and f1053) | Frame 1 has no danger and no event, and nothing new f17-44. | A breath wisp leaving the lips from f1. Light frost on f1, racing to a full crust on f16 (f1053 gets the same light state, since S22's frost "creeps again"). Eyes rotated about 10° downrange, with a saccade toward the trees f16-18. A shiver of ±0.5° roll f16-24. Lip-part on f37. A bokeh glint in the blurred tree band (y 16-24 %, x 65-72 %) blinking f8-12; S22 ends on the same camera function, so loop lock holds. "-40 °C" builds from f2. **Verify f1053 == f1.** | hook/anim | 5 | M |
| 7 | f215-291 S07, f372-394 S10 | The "blasts" plume is invisible: 2.6 luma *darker* than the sky, base off-frame at x 88-100 % under the UI column. On "blasts" nothing is there. | Re-frame per the conflict table (spruce wall behind the plume, muzzle at about x 60 %). Plume at full height by f250, `H` 2.4 → 1.5 m. `MAT_PLUME` aniso .3 → .65, glow .05 → .3, gold emission (1, .58, .28). S10 uses the identical camera. Keep the hood in frame through f291. | vfx/comp/colour | 5 | M |
| 8 | f793-861 S19 | It reads as Simo firing again: no visible bullet, the burst at the muzzle (it reuses `MUZZLE_FLASH`), zero body reaction, and the knock held back to f853. | `impact_point()` 0.2-0.3 m beside the hood at jaw height, camera side. BULLET 2.5-3x with a 0.3-0.4 m heat trail, nose in profile, ≥ 60 % of the width over f806-831. An ice-shard/snow burst (not MUZZLE_FLASH, no muzzle smoke), 35-40 % of the frame, hanging 20-30 f. FLASH_LIGHT 300 → 60 W, 1 f. Flinch f833-836 (roll -10°, yaw +8°, rifle dips 4°), second snap on "jaw" f853. Camera kick 1.2° plus a 50 → 53 mm punch at f833. Hood at x 30-40 %, push 50 → 65 mm. Non-graphic. | vfx/anim/story | 5 | M |
| 9 | f653-690 S17 | The turn has no target and no result. The notch is a 290 px blur over 55 % of the frame, the glint is invisible f659-669, and f679-690 is frozen. | Per the conflict table: eye 0.30 m behind the notch, 85 mm, f/11, eye lowered, glint 3-4 % star above the post tip, GLINT_E 3-4x for f657-670. Star dies f671-676, rack focus to the tree line, a snow clump falls. `FILL_SNOWBOUNCE` 25-40 W 9000 K under the rifle (also S13) so the notch reads as metal (L55-70). | lens/story/comp/light | 5 | M |
| 10 | f105-470 S04/S06/S08/S12 | Your white hood and face sit clearly in every enemy scope view. In S06 the crosshair rests on the hood on "No cloud". | `SCOPE_BERM` (scope-camera-only snow crest 12-15 cm above the mound line, with clumps). Start the S06 sweep 0.9 m off the hood and keep it ≥ 0.4 m away. | vfx/comp | 4 | M |
| 11 | f601-652 S16 | The reveal is broken. The enemy's eye is 6-8 cm below his scope, with his chin on the receiver. The glass is a 15 f dark-blue void (L52, exact repeats). The hat is L32 against trees at L27. A DoF pop at f622. | b8: `RIFLE_E_EYE` = scope eyepiece minus 7.5 cm eye relief, re-pose, chin clearance ≥ 1 cm. Stop the push at 0.25-0.30 m. GLINT_E on f634-646, peak on f639. Comp a bright clearing-reflection plate into the ring (`post.py`), and fade the peach ring by f642. `RIM_ENEMY` 9000 K 40-60 W. DoF on for the whole shot with an f-stop ramp. | anim/lens/light | 4 | M |
| 12 | f574-600 S15 | The callback glint is about 1 % of the width and silent. | Glow 16 → 40 for f573-576 as a star, matching the S11 shape, then settle at 12. Peach circle from f576. Sound: `ping(579,+1,1.1,bus='hero')`, shine lo 5 kHz, WTRIM[574] -12. | vfx/sound | 4 | S |
| 13 | f233/376/670/833, stats, whooshes | Shots and impact are not louder than speech; there is no suck-out before the climax shot. Stat pops are silent on phones (-15 to -17 dB). Whooshes carry the most low end and equal the voice on 7 words (incl. "You" f653). | shot +2/+1.5/+3. A 0.25 s music/wind pocket at f662-669. Impact cues +4. Mid-band slam on each stat pop. Whoosh bus HP 110 Hz plus `carve(...,14,600,5000)`, WTRIM list. Music f1 ride -12 dB blooming by f27. Loop 3-5 ms crossfade. Targets: f670 the loudest M max ≤ -8 LUFS, worst word margin ≥ +3 dB, TP ≤ -1.5. | sound | 4 | S |
| 14 | f691-792 S18, f929-936 S21 | The crane flies backwards through Simo's head (f695 is all hood fabric). It flies through a spruce crown f735-742 (and S21 f929-936). Two nights at L26-45 with 11-18 % crushed, flickering in 3 f. A shadow strobe at f706-724. Two numbers on screen at f744-757. | Spherical exit: rise 0.30-0.45 m before pulling back, ray-cast with 0.15 m clearance. Delete the backdrop trees in a 6 m corridor around both paths (b9/b14), or swing the paths 25°. Time-lapse per the conflict table. Counter per the conflict table. | camera/light/captions | 4 | M |
| 15 | f862-927 S20 | The hospital averages luma 62. The calendar "white" page is L68 against a wall at L65. The lamp is a clipped LED disc. A white → black → lamp strobe. Captions sit on the weekday names. | Lights per the conflict table (targets: page ≥ 170-200, walls 110-150, shot mean 95-120, lamp core ≤ 245). Warm lids plus flutter. Tilt the POV 20-30° so the enamel shade reads. Re-frame the calendar so the weekday line sits at y ≤ 1180. Hold "13 MARCH 1940" to f938. | light/colour/captions | 4 | M |
| 16 | f317-371 S09 | Fix #2 doesn't read. The pour is an opaque straw, the wet patch a grey decal, the ice a matte grey "fried egg", the sparkles confetti. The pouring arm is the enemy's olive green. There is no muzzle in frame. | Arm = white `SIMO_SUIT` sleeve plus white mitten, or crop to the spout only. Look `c.lerp(muzzle_tip,.35)`, rad .62 → .85, 50 → 40 mm, end low and grazing. b12: glass stream tapering 6 → 2 mm with droplets. Wet albedo ×0.55 with the snow normal kept. Ice base (.18,.24,.30), coat 1 / 0.02, ripple normal. Sparkles: Voronoi 450, threshold .985, sun-gated (also stops the S18 night dots). | lookdev/vfx/story/facts | 4 | M |
| 17 | scope inserts + peach rings | The scope grade turns the gold cloud mint and 42 luma darker than the field. The peach ring is Y194 on Y190 snow, so it is invisible. | `post.py scope()`: keep chroma above lum 0.70-0.95 and pull the field ×0.85. `ring()`: a dark under-stroke (#141414 60 %, +3 px), stroke 7 → 12 px, alpha 1.0 for the first 8 f. Size the S08 ring to the plume (about 220 px). Redraw the S10 ghost plume inside the frame from the new S07 plume box, ≥ 10 px. | colour/captions | 3 | S |
| 18 | f709-1047 on-screen facts | A scoped rifle lies beside him in S18-S22 (he refused scopes). "KOLLAA, FINLAND · 1940" is wrong (1939-40). The "DEADLIEST" card doubles a disputed claim. "100 DAYS" drops "under". | Hide `RIFLE_SCOPE` from S18 on. Label "KOLLAA, FINLAND · 1939–40" at fs 84. f993 card "THE WHITE DEATH". "UNDER 100 DAYS". "1905–2002" at fs 84. | facts/captions | 3 | S |
| 19 | final pipeline | (a) drive.py misses A-B-A stale frames (f313 proven) and mid-frame freezes, and deletes real holds as "frozen" (about 1 h of waste). (b) Chunks are counted in frames, not renders. (c) BT.709 primaries/transfer are untagged. (d) No dither, so banding (5 levels over 400 px at f859). (e) Blur K=1 on lost-grid frames. | Hold list into drive.py. Cross-frame plus an md5 duplicate scan after DONE. Chunks by `sum(K) ≤ 24`. `setparams=…bt709`, `-profile:v high`, ≥ 12 Mbps. TPDF dither plus 0.5 % grain in `post.py`, crf 14-16 with aq-mode 3. `blur_table.py` fallback `max(K[f±1])`. Re-render f313 only if the preview is reused. | QC/colour | 4 | S |
| 20 | f705-725, f603-651, many | A suit Wave "weave" moiré (about 2.4 px period at 1080, so it won't go away). Staircase strap/belt edges (8-10 px steps at full res on the enemy reveal). | Delete the Wave bump in MAT_SNOWSUIT, or swap it for a PH fabric normal ≥ 1.5 cm faded by distance. Rebuild the straps as a curve ribbon (40 × 4 mm) shrinkwrapped at +3-4 mm (b10). | lookdev/QC | 3 | M |
| 21 | S16 + S03 enemy costume | The "fur hat" is a smooth dark beanie and the greatcoat a sack: both recoloured copies of Simo's hood and suit. He has Simo's face. | Library first: the already-imported `SRC_RUSSOLDIER` (Chernov-Egor) hat and coat if they fit (then add the CC BY credit), else a Sketchfab CC BY ushanka on the head bone. Minimum: ear and front flaps plus a fur shell, a collar plus a belt. Moustache/stubble card, jaw ×1.06, aiming eye 70 % closed. | lookdev/anim/facts | 3 | L |
| 22 | whole reel (3D) | No lens FX: flashes and glints read as stickers (CLAUDE.md §5). | In `post.py` (3D shots only, not the scope inserts): bloom above about 0.9 linear (tune on f1/f241/f433 so the snow doesn't bloom), 12 % vignette, 0.4 % radial CA. Muzzle flashes: emission 14 → 3, colour (1, .55, .18), soft edges, random roll. | lens/vfx | 3 | S |
| 23 | f399-469 S11/S12 | The flare sits a lens-width off the objective, turning the bell into a milky shell with a dark shard. It clips 5.7 % for 14 f. The S12 glint shows a rectangular card edge. A soft focus on the tube. | Re-anchor GLINT_S on the measured objective centre (b16). Peak f432-434, 30 % by f440, clipping < 3 %, gold halo. MAT_GLINT halo exponent -4 → -10 with an edge smoothstep. Focus on the near tube surface at f/8. Scope glass = MAT_LENS. | vfx/lookdev/lens | 3 | M |

## Work packages (execute in this order)
The GPU stays reserved until WP12. WP1-WP11 are code edits plus CPU checks; then one preview v3.

- **WP1: Camera paths** (#4, #5 crane part, #14 paths, S16 push stop, S17 start, S22 face). Do this first, because FX placement depends on framing.
  - Shots: S02 crane slerp; S03 dash; S18 spherical exit; S18 and S21 tree corridor; S16 push stops at 0.25-0.30 m; S17 starts outside the glint.
  - Should-items while in there: the S22 aim offset `(1-w)**2` so the face stays in frame f1015-1038, the S16 / S22 / S17→S18 DoF ramps, and S05 f145 landing.
  - Add a path checker: ray-cast every camera position against SIMO/ENEMY/TREE meshes (0.15 m clearance), and assert that the subject is in front of the lens (dot > 0) and pitch ≥ -35° on dashes. Run it on CPU from `overlay_state.json` / bpy-less geometry dumps.
  - Files: `scripts/s_shots.py`, `scripts/b9_snowfix.py`, `scripts/b14_wide.py`.
- **WP2: S07/S10 re-frame plus the plume** (#7). Files: `s_shots.py` (s07, s10), `b7_fx.py` (MAT_PLUME, plume()).
- **WP3: FX visibility** (#3, #5 breath + glint, #8 FX part, #12, #22 flash material, #23).
  - Breath: gold, smaller. Glint windows and sizes (S02/S15/S17) plus near-camera hiding.
  - S19 bullet, trail and burst (a new burst object, not MUZZLE_FLASH).
  - S11 flare anchor, MAT_GLINT edge fade, muzzle flash material.
  - Files: `b7_fx.py`, `b16_scopefix.py`, `s_shots.py` (s02, s15, s17, s19, s11).
- **WP4: The turn, S17** (#9). Files: `s_shots.py` (s17, eye_view), a `FILL_SNOWBOUNCE` light (in `b1_world.py`, or a new small builder), keyed in S13/S17.
- **WP5: The reveal, S16 plus the enemy** (#11, #21).
  - Order: re-pose the eye weld first (cheap). Then the costume: library `SRC_RUSSOLDIER` parts, or a Sketchfab ushanka. Then `RIM_ENEMY`.
  - Files: `b8_enemy.py`, `s_shots.py` (s16, s03), `CREDITS.md` (if any new part is shown).
- **WP6: Scope inserts** (#10, #17).
  - `SCOPE_BERM` in `b11_props.py` or `b9_snowfix.py`, plus visibility keys in `s_shots.py` (s04/s06/s08/s12, S06 sweep offset).
  - `post.py` scope() chroma, ring() under-stroke, the S10 ghost redraw.
  - Should-items: a 4 f iris in/out on each insert, and eyepiece-housing fill outside the ring.
- **WP7: S09 water and ice** (#16). Files: `b12_ice.py` (MAT_WETICE, WATER curve, sparkles), `s_shots.py` (s09 camera + arm), and the arm material in `b4_simo_wear.py`/`b11_props.py`.
- **WP8: Light and time** (#14 time-lapse, #15). Files: `s_shots.py` (sun_day, timelapse, s18, s20), `b15_hospital.py` (H_LIGHT_WIN, H_FILL_CEIL, H_KEY_CAL, shade emission, POV tilt), `post.py` (lids colour, whitein, flutter).
- **WP9: Hook face, S01/S22 + S19 reaction** (#6, #8 anim part).
  - Gaze bones, saccade, shiver, frost-race timing, breath wisp, f1 bokeh glint, S19 flinch and snap.
  - Re-verify f1053 == f1 (camera, frost, breath state) with the state dump.
  - Files: `s_shots.py` (s01, s22, s19), `simo_pose.py`, `b6_frost.py` (frost ramp).
- **WP10: Surfaces** (#20). Files: `b10_suit.py` (straps as a curve, MAT_SNOWSUIT weave removal).
  - Should-items while in there: the rifle-stock Hue/Sat (`b3_rifles.py`), mitten wool material, and suit/hood folds via Displace before the Armature (`b4_simo_wear.py`).
- **WP11: Overlays, captions, facts** (#18, plus overlay parts of #15/#17/#22). Files: `post.py` (stat texts, lens FX, dither), `assemble.py`, `s_shots.py`/b3 (hide RIFLE_SCOPE from S18), `SCRIPT.md` fact table ("THE WHITE DEATH", 259 + SMG split, PE not PU).
  - Caption changes: Forty; drop "500" f744-763; labels fs 84; the 1-frame Whisper fixes; ≥ 4 f minimum; repeated-word split; gold keywords ×9.
- **WP12: Render pipeline** (#2, #19). Files: `render_final.py`, `drive.py`, `blur_table.py`, `assemble.py`.
  - Gate: **preview v3 (2.5 h)**. Then re-run the evidence pack and a short re-panel: hook, VFX, camera and QC only.
  - Then 1 full-res hero test per fix: f1, f76, f250, f670, f833.
  - Then the final, 25-36 h.
- **WP13: Sound, after picture lock** (#1, #12 sound part, #13).
  - Re-measure `cam_motion_ss.py` from the new camera paths. Re-run the whoosh engine. Re-level per #1/#13. Phone-band and masking audit.
  - Should-items: duck depth, triangle-motif reuse, shot pre-roll offsets, the S17 lone echo at f686, S06 music thin, S20 drip (and bells only after a licence check).
  - Files: `audio/mix_ss.py`, `audio/whoosh_engine.py`, `audio/cam_motion_ss.py`.

Rough effort: WP1-WP11 is about 2 focused working sessions of code, WP12 is 1 h of code plus the preview, and WP13 is about 2 h. WP5's costume swap is the only open-ended item. If it runs over about 2 h, ship the minimum fallback: flaps, fur shell, collar and belt.

## Should fix if time allows (ranked)
1. **S05 snow-in-mouth readability** (story/anim/lookdev; impact 3, M). Raise the macro camera 10-15 cm so the arm passes under the face. Mitten in warm grey wool (.55,.53,.50) with a thumb bulge. A bluer snow lump with crumbs, and a peach pulse on "snow" f176. Crumbs from f165, plus a snow crust on the lips.
2. **Breathing and idles everywhere** (anim; 3, M). `breathe=0.9*sin(2πf/84)` and head sway in every Simo shot, faded to 0 at f1/f1053 for the loop. Enemy per-frame pose. A POV breath bob in S13/S17. S10 bolt cycle at f382-392. Rotational shake kicks in S07/S10 (0.35°, 6 f).
3. **Dead holds** (camera/hook; 3, S-M):
   - S10 push of about 3 % f372-394, and fix the S10 f373-374 camera so it matches S07;
   - S12 lens 1500 → 1750;
   - S13 lens 55 → 62 plus drift;
   - S21 descent eased to f985 plus an 8° orbit, so the hood turns toward the camera on "Häyhä";
   - S19 creep f836-852.
4. **S21 golden light** (colour; 3, M). Sun 2700 K at about 4° elevation, +30 %, ramped back to S01 values in S22. Target lit snow R-B +35-45, sat ≥ 0.22.
5. **S18 wide reads as a map** (comp/lens/lookdev/QC; 3, M). Pitch -49° → about -35° so the horizon shows. Mist from 400 m. Hide the FOREST_WALL cards above 30 m (covers the QC seam). A peach pin on your mound. Forest cover 60-70 %, plus the frozen river and a zig-zag trench. Mind the device-lost lesson: use `pre_lowshadow` with CHUNK 1.
6. **S14 diagram** (vfx/anim; 2, M). The ghost as a rim-only Fresnel. Ghost moved with `matrix_world` capture so it stays above. Head drop ≥ 25 px. ARROW_DROP 10 mm in front of the face. ARROW_E 12 mm with an outline. Pan 8 % left off the tree trunk.
7. **Transitions** (camera/lens; 2, S). A 4 f iris into and out of every scope insert. S06 → S07 whip in the same direction. S13 slide over 18 f at 35 mm, starting past the strap. S05 f140 ground patch.
8. **Rifle stock** (colour/lookdev; 2, S). Hue/Sat 0.70 / 0.70-0.85, roughness 0.45-0.75, edge wear (b3). It gives the hook's 10 % accent back to the face.
9. **Hero face lighting** (light/lookdev; 2, S). `EYE_CATCH` 2-5 W plus a warm under-chin bounce 5-8 W 4500 K for S01/S22. Check the chin's purple band at full res in the hero gate.
10. **Wide snow darks curve** (colour; 2, S). A `post.py` shadow curve on the 3D wides (p05 about 60-70).
11. **Suit folds and hood seam** (lookdev/anim; 2, M). Displace before the Armature, a crown seam, a drawstring. The left-arm IK anchor 10-12 cm back so the elbow bends.
12. **Captions polish** (2, S). A gold keyword set ×9 (sniper spec). A heavier shadow on frames with a background above 200. Two stat size tiers (160 / 120).
13. **Tree-line edge** (lookdev; 2, M). Clustered heights, snow load on LOD1/2, a drift berm. Sink both snipers 6-10 cm with a berm and a crawl trench.
14. **Enemy scope period accuracy** (facts; 1, M). Lengthen it to PE proportions (about 27 cm) in b16, or at minimum correct the shot table to "PE".

## Next reel / new lessons
Proposed for `.claude/lessons/` (not written by me; the brief keeps reviewers read-only outside `reviews/`):
1. **FX readability gate before any preview.** For each beat whose meaning lives in an FX (breath, plume, glint, impact), dump its screen box from overlay_state and measure it on the 25 % check render. It must be in frame on its word, inside the safe zone, and ≥ 25-40 luma above or below the pixels behind it, with warm against cool. This reel failed it 7 times.
2. **Camera path lint.**
   - `keep_in` / aim clamps must assert that the subject is in front of the lens.
   - Ray-cast every path against characters and tree crowns with ≥ 0.15 m clearance.
   - Never a > 30°/f turn except on a designed whip.
   - Treat these as automatic, not as review findings (S03, S18 and S21 all failed).
3. **One FX object per meaning.** Re-using MUZZLE_FLASH for being hit made the hit read as a shot. A different meaning needs a different shape, colour and position.
4. **Sprite and glint cards hide within 5 m of the camera** (the f653 white frames).
5. **Sub-frame blur samples clamp to the shot range,** and flash frames use a leading shutter. Hold lists go to the driver, with an md5 duplicate scan after DONE.
6. **Time-lapse and night beats:** min luma 80, dusk ≥ 8 f, no shadow edge crossing the hero faster than 6 f (photosensitivity).
7. **The second character needs his own silhouette.** Recoloured copies of the hero's clothes read as the same man in grey. Download a costume or hat first.
8. **No procedural bump under about 1 cm period on cloth** (the Wave weave aliases even at 1080).
9. **Characters breathe by default:** `pose()` applies `breathe` unless a shot opts out. Every hit gets an anticipation, flinch and settle reaction.
10. **Enemy-POV inserts must hide the hero** (a scope-only berm), or the giveaway logic collapses.
11. **Mix defaults:** hits -1 to -5 dB re voice peak with the climax loudest, whoosh bus HP 110 Hz plus a 14 dB voice carve, a mid-band layer on every stat pop, the hook +3 dB over the body, nothing new on the first syllable.
12. **On-screen facts:** a stat label mustn't duplicate a disputed claim, period props must match the story's paradox (no scope beside the man who refused scopes), and check equipment dates (PE vs PU).
13. **Next-reel idea (story):** a 4th enemy-scope view where his crosshair finally finds you, before you fire first. Also, for any future VO v2, end on "They called you the White Death."

## Packaging
**Titles (under 60 characters):**
1. `Why the Deadliest Sniper Ate Snow` (33 characters; the script title, curiosity plus a concrete noun)
2. `He Put Snow in His Mouth So He Wouldn't Die` (43 characters)
3. `Why the Deadliest Sniper Refused a Scope` (40 characters; the paradox)

My pick is #1. It is short, it carries the paradox, and "snow" matches frame 1. No hashtags in the title.

**Description, first line:** At −40 °C your own breath can get you shot. Simo Häyhä's fix was a mouthful of snow. (Credits from CREDITS.md go below it: 5 × CC BY Sketchfab models, plus any new hat or coat.)

**Pinned comment (bait plus the fact shield):** "His chaplain's diary counts ~259 rifle kills plus about as many with an SMG, and later tallies say 505-542. Breath, snow puff or scope flash: which one would have given YOU away first?"

**Frame 1 as the thumbnail:** good subject size and warm-against-cool contrast. But it currently says "cold man", not "man about to be shot". After WP9 (breath wisp, eyes darting downrange, frost racing, bokeh glint in the trees, muted stock) it reads as "on your body + danger, already happening", which is our ≥ 80 %-stayed pattern.
