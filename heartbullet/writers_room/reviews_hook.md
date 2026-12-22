# Retention review: heartbullet "Never Shoot First in a Duel", script-lock (paper only)
Reviewer: retention strategist, 2026-12-22. Inputs: 02_hooks (P1), 03_story (B), 04_visual (P1-S + shot table v1), `.claude/writers/BRIEF.md`, RETENTION_2026-12-22, NEXT6_2026-12-21 §1, reference-channel-analytics, hook-action lesson, sniper lesson, `hook_motion.py`, `cut_count.py`, studio_export_2026-12-21.csv (titles). No video exists, so every number below is a geometry or timing calculation from the plan, or taste. Each one is marked.

Score: 6.5/10 against the hits. Frame-1 concept is right: projectile already flying at you, camera holds (the sniper family, not scope). As written, though, the geometry misses its own size targets, the hook closes its loop at 4 s, the cut count uses the wrong ruler, and the title uses a template that is 0 for 2 on our channel.

## Verdicts

| Check | Verdict | Why (data) |
|---|---|---|
| Frame 1 stops a thumb, sound off | **CONDITIONAL** | Dark gun silhouette + orange flame on pale sky is a strong, simple read. But the stated lens and distance give a ~42 % pistol and a ~4 % ball (5 px on the 108 px tile), not 64 % and 9 % (B1). Also, at 1200x nothing visibly moves in f1-15 (B4). |
| Danger reads in 1 s | **PASS if B1 is fixed** | "Gun + flame" is a universal danger read inside 1 s. "At you" depends on the ball being big enough to see and visibly growing. |
| Familiar object | **CONDITIONAL (weakest of the hits)** | A bullet tip, a splinter in your finger and a stitched leg are everyday or on-body objects. A flintlock reads "old pistol / pirate gun". It is recognisable, but it signals "history lesson" and is not on your body. The sniper (84.4 %) shows that a projectile at you with no body in frame can pass, so it is not a blocker. Carry it with the classic duelling silhouette (long octagonal barrel, swan-neck cock, curved grip), no ornate engraving clutter, and the caption "This → Pistol". |
| Calm (<= 8 on hook_motion) | **PASS (predicted 2-5, taste + arithmetic)** | Flame <= 8 % of the frame, a ball moving a few px a frame, and a 1.5 % push: the mean grey diff on 54x96 stays far under 8. The risk is the opposite one: the frame reading as a still image (B4). The fire and smoke energy sits at 4.0 s, outside the window. |
| No cut or cutaway before 5 s | **PASS on paper, at risk in measurement** | First hard cut f164 (5.43 s). But the real-speed smoke bloom and 10° kick at f121 can trip `cut_count.py` (histogram jump) at 4.0 s (B3). |
| Cut rate <= 2.5 per 10 s | **FAIL as measured** | The plan counts 5 hard cuts (1.6 per 10 s). The hits' 0 / 0.8 / 2.5 come from `cut_count.py`, which also fires on whips and muzzle flashes (its own comment: "a flash or whip gives a run of jumps"). Predicted detector events: f121?, f164, f297 whip, f392, f496 flash, f507, f626 whip, f758, f849, f865 flash = 9-10 in 36.4 s (about 2.7 per 10 s). Windows f297-596 and f626-925 hold **4 each**, which is scope's 4.2 range (B2). |
| 4-8 s cliff | **AT RISK** | The hook's event (he fires, it hits you: thud f125, frame dip) is answered at 4.0-4.2 s, and at 5.4 s the picture jumps to a calm wide before the duel with no time cue. The flops lost 16-20 points in exactly this pattern: "promise answered too early" (RETENTION §2.1) (B5). |
| End tail | **PASS** | The last frame is 0.23 s after "bill" (rule <= 0.3 s; DNA -17, sniper 0). |
| Loop | **PASS narratively, weak visually (polish only)** | "...twenty-dollar bill. / This pistol gets one shot at your heart." flows. Visually, a pale note filling the frame jumps to a dark pistol + flame. Only the ball spot matches. Views per viewer is 1.00-1.04, so don't spend more than a framing tweak (m3). |
| Title | **CHANGE** | See B6. |

## Blockers (must fix before the f1 still / blocking playblast)

- **B1 [S01 f1] The frame-1 geometry doesn't produce the frame it describes.** Measured from the plan's own numbers: 35 mm with sensor fit Auto on 1080x1920 gives a 20.25 mm horizontal sensor, so the frame is 0.579 x distance wide. At 0.6 m that is 0.347 m. A 0.39 m pistol 25° off axis then spans about x 0.27-0.68, **about 42 % of the width, not 64 %**. A 15 mm ball at the muzzle is **4.3 %**: 46 px at 1080 and **about 5 px on the 108 px feed tile**. The plan's 9 % needs the ball 0.29 m from the lens. Fix: bore **32° off axis** (inside the sniper's 30-36° rule, so the silhouette reads better), muzzle **0.40 m** from the lens, still 35 mm. Then the pistol spans about x 0.27-0.86 (~60-64 % with the grip curve and cuff). Place the ball **7 cm out of the crown on f1**, which gives about 7.5 % width and a clean dark disc on the flame tip. Verify with `scrpos.py` at build gate 1: pistol >= 60 %, ball >= 6 % width and >= 25 luma off its background.
- **B2 [S04-S10] The cut rate uses the wrong ruler, and two 10-s windows sit in the flop range.** Fixes, all inside the approved shots:
  1. **S05→S06:** move the muzzle flash from f496 to **f505** and keep the cut on impact at f507. A ball crosses 24 ft in about 0.05 s (1.5 f), so the plan's 12 f gap is also physically wrong. The detector merges jumps within 9 f, so this becomes 1 event.
  2. **S08:** replace the f626 whip with a 1.0 s eased orbit that continues S07's pull-back round to the OTS. The motivation (your head turn) stays.
  3. **S09→S10:** drop the f849 cut. After the hammer locks (f840), pull the macro back continuously along the barrel to the OTS (f840-864), so the flash at f865 lands in the same shot.

  Result: about 7 detector events (f164, f297, f392, f507, f758, f865, plus f121 if B3 fails), 1.9 per 10 s, and no window above 3. Gate: run `cut_count.py` on the blocking playblast.
- **B3 [S01 f121-131] The time snap must not register as a cut or a white-out before 5 s.** A real-speed black-powder cloud that engulfs the lens, plus a 10° kick of a hero filling 60 % of the frame, is a histogram jump at 4.0 s. Fix: keep the real-speed smoke **<= 35 % of the frame**, blooming toward lower-left and away from the lens, with sky visible through it all the way. Keep the kick at **<= 6°** with a 2 f overshoot. The boom carries the energy. Gate: `cut_count.py` reports 0 events before f164.
- **B4 [S01 f1-30] Frame 1 risks reading as a still image.** At 1200x, the only changes by f15 are a few px of ball travel, a 0.5° flip (invisible) and a glint. A frozen flame looks like a painting. Skin tag shows that calm plus nothing visibly happening fails (3.0 → 65 %). Fix: run the flame turbulence, the smoke-ring unfurl and the ember drift on their own clock at about **15x τ** (it is a picture choice, like the 1200x itself). Let the ball visibly approach: **7.5 % → about 12 % width by f30**, slightly turning so the sprue catches the sun. Put a stretched, low boom rumble under f1 so sound-on viewers hear "slow motion" at once. hook_motion should still land at 3-7.5.
- **B5 [S01 f121-163 → S02] Don't answer the hook at 4 s. Rewind it.** Delete the off-screen thud (f125) and the impact dip (f125-131), because together they say "it hit you". On "Twenty-four feet" (f136-163), **rewind the shot on the same locked camera**: the smoke inhales, the ball flies back into the muzzle, the flame closes, and the pistol tips down to "down perpendicularly" out of the lower frame. Use the real boom recording reversed (still a real recording). S02 opens at f164 on both pistols pointing down, matching the rewind. This does four things:
  - "Does it hit you?" stays open until B5 (~17 s), on top of "why let him?";
  - it signals the flash-back with the sound off (now the 5.4 s jump to a calm wide makes sense);
  - it adds no cut;
  - B5's shot becomes the payoff of frame 1 instead of a repeat the viewer has already seen.
- **B6 [Title] Replace "Never Shoot First in a Duel".** Data (studio_export_2026-12-21): our only two "Never" titles both stalled: "Why You Should Never Pluck An Ingrown Hair" (74.5 %) and "Why You Should Never Yank Out a Cactus Spine" (75.7 %). All three hits state a surprising fact about something known: "Why a Sniper Aims at Empty Sky", "What Your Body Does to a Splinter", "Stitches Don't Actually Heal You". An imperative about an activity nobody does (duelling) also leans toward the hypothetical family ("What If You Had to Breathe Fire?", 72.7 %). Confounds are real (both "Never" reels were Zack remakes), so this is correlation, not proof. Still, the title is one of the three first-second levers and costs nothing to change. Use **"Why the Winner Let Him Shoot First"** (7 words: the sniper's "Why a X does Y" shape, keeps the known cliché "shoot first", and is a paradox). Second choice: "Why the Duel Winner Shot Second".

## Major

- **M1 [S02 f164-196] Keep the 4-8 s picture "real world", not diagram.** The yellow 3D bracket from your boot to his peg is fine (the sniper drew its 10 m bracket in 3D). Draw it in <= 12 f and let it fade by f200 so the meadow, Dickinson's down-pointed pistol and your boot carry the frame. No other graphic before Overton's turn.
- **M2 [S04 f306-391] A wide backlit side profile at 85 mm, with both men small, for 2.8 s over two rule lines.** This is the most "explainer" stretch and the third predicted dip. Keep the truck, but frame tighter (both men >= 45 % of the frame height). Land Overton's raised hand exactly on "fire" (f325). Put a visible micro-action on "whenever" (f358): Dickinson's thumb or fingers flex on the grip.
- **M3 [S01 f28-110] "1 SHOT" in the top slot doubles the captions "One / Shot" at 0.9 s and pulls the eye off the ball in the decisive second.** Move it to **f53-110** (on "heart"), or drop it. The ball is the event.

## Minor

- **m1 [S01]** Flame core #FFD08A on sky #BFD6EA has almost no luma contrast (both ~210). Only chroma separates them. Keep the flame against the darker lower-sky band or the pistol's shadow side, so it reads in greyscale previews too.
- **m2 [S11-S12]** The 6 f wool→engraving crossfade is fine. Keep it >= 6 f so the detector doesn't count it.
- **m3 [S13 loop]** For a cheaper visual seam, frame the dark portrait oval of the note over the pistol's screen zone (x 0.2-0.8, y 0.36-0.58), so the dark mass stays in place across the loop. The ball spot already matches.

## Predicted drop-off moments (taste, from the curve patterns)

1. **0-1 s:** frame 1 read as a still, or as "history", if B1 or B4 are not fixed. This is the stayed-% decision.
2. **4.0-6 s:** the hook resolved (thud) plus an unexplained jump to a calm wide. This is the flops' 4-8 s cliff pattern. Fixed by B5.
3. **10-16 s:** the S04/S05 rules exposition on small backlit figures, plus the B4 claim. M2 tightens it. The middle does not decide reach, but this is where % viewed would leak.

## Keep

- The projectile already acting at you on frame 1 while the camera holds: the sniper's formula, and the right answer to scope's 76.1 %.
- The biggest event on the key word "first", outside the 2 s motion window. The first cut after 5 s. The ending on "bill" with a 0.23 s tail.
- The B3 → B7 "whenever you like" word echo, set up and paid off with the same graphic.

---

## Final sign-off (v2), 2026-12-22

Read: `SCRIPT.md` (v2), `SHOT_TABLE_v2.md` (with the S01 build notes), `vo_hook.txt`, `vo_body.txt`, `HANDOFF.md` gates A/B/D, `05_decisions.md`. Every number below is recomputed from the text (35 mm, sensor 36 mm with fit Auto on 1080x1920, so the horizontal sensor is 20.25 mm and the frame width is 0.5786 x depth).

**Verdict: NOT APPROVED, for one blocker. It is a single sentence in the S01 notes. Once it is replaced, I approve with no further conditions.**

### My six must-fixes against the actual text

| # | Must-fix | Status | My arithmetic / evidence |
|---|---|---|---|
| B1 | Frame-1 size | **Resolved** | Muzzle at 0.40 m gives a frame 0.231 m wide. Crown at x 0.70 is +0.046 m. A 0.39 m pistol at 32° spans 0.207 m sideways and 0.331 m in depth, so the grip end sits at depth 0.731 m (frame 0.423 m), at x 0.12. The barrel axis covers x 0.12-0.70 (58 %); add the ~23 mm crown (≈ 10 % of the width at 0.40 m) and the grip curve, and the box is about x 0.12-0.75, **~60-63 %**. The gate at ≥ 60 % is marginal but honest; gate A measures it. Ball: 13.5 mm, 7 cm out along a ray to the lens, at depth ≈ 0.33 m: **7.1 %** of the width (≈ 7.6 px on the 108 px tile). It passes ≥ 6 %. |
| B2 | Cut rate | **Resolved** | Events at f156 (5.2 s), f408/410 (2 f apart; the detector merges anything within 9 f), f660 (22.0 s), f757 (25.2 s). That is **4 in 32.7 s = 1.2 per 10 s**. Busiest 10 s window: **2** (f408 to f757 is 11.6 s, so no three fit inside one window). All whips are gone (eased swing ≤ 8°/f, 1.2 s orbit). Smoke wipe ≥ 15 f, crossfade ≥ 8 f. |
| B3 | Snap not a cut | **Resolved on paper** | Smoke ≤ 35 % with sky through it, kick ≤ 6°, gate B fallback ≤ 25 % / ≤ 4°. Only the render can prove it. |
| B4 | Frame 1 not a still | **Resolved** | Flame, smoke ring and embers on a 15x τ clock. The ball grows 7 → 12 % by f30. A rumble is already running at f1. My predicted hook_motion is about 2-5, inside the hits' range. |
| B5 | Thud closes the loop at 4 s | **Resolved** | Thud and dip deleted. The rewind on "Twenty-four" keeps "does it hit you?" open until f410 (13.7 s). S02 opens on the pistols pointing down. |
| B6 | Title | **Resolved** | "Why the Winner Let Him Shoot First": 7 words, the sniper's "Why a X does Y" shape. |
| M1-M3, m1 | Bracket ≤ 12 f, push-in on Dickinson, "1 SHOT" dropped, greyscale flame spec | **Resolved** | |

First cut: f156 = 5.17 s on the detector (index 155), with a hard floor at f154. That passes the "none before 5 s" rule.

### BLOCKER (new, introduced by the v2 ball-path cheat)

- **[SHOT_TABLE_v2.md, S01 build notes, line 27 "Path:" + line 28 "It drifts slowly toward about (0.74, 0.52)…"] Built as written, the ball leaves the frame in the first second.**
  - The note sends the ball "from the crown to a point 5 cm below-right of the lens". On that line the ball stays about 5 cm right of the lens axis at every depth. Screen x = 0.5 + 0.05 / (0.5786 · z), which passes 0.85 once z < 0.25 m, that is when the ball reaches ~9.4 % of the width, about **f15-20 (0.5-0.7 s)**. Vertically, it is at y ≈ 0.69 by then.
  - So the threat exits lower-right inside the decisive first second, and a 12 % / 16 % / 22 % ball is impossible on that path.
  - The same notes also say "drifts toward (0.74, 0.52), x ≤ 0.85". The spec contradicts itself, and the teammate builds without asking.
  - **Replace line 27 with:** "**Path:** for f1-120 the ball flies toward the lens along the camera's view ray through screen point **(0.72, 0.50)**, *not* along the bore axis, so on screen it stays on that spot just right of the crown and only grows (width schedule below). Its right edge stays ≤ x 0.84 (clear of the Shorts button column). Only the real-speed streak at f121 leaves the frame lower-right, past the lens. From the locked camera the cheat can't be seen, so **never show S01 from another angle**."
  - **In line 28, replace** "It drifts slowly toward about (0.74, 0.52). Keep the ball at x ≤ 0.85 until the snap." **with** "Its centre stays at about (0.72, 0.50) until the snap."
  - Check: that ray sits 0.127 · z off axis, which is 0.051 m at the crown's depth (crown 0.046 m), so the ball leaves the crown and then grows in place: 7 % at f1, 22 % (x 0.61-0.83) at f120.

### New-problem check: the rewind before 5 s

No data rule is broken:
- **No cutaway.** The rewind stays in the same real picture on the same camera.
- **No cut on the detector.** The smoke inhales gradually. The returning ball is ~2 % of the frame area. The pistol leaves over 12 f.
- **Calm window untouched.** It is all after the 2-s window.
- **Reads as a flash-back with the sound off.** This also fixes the jump to the calm wide at 5.2 s.

Two polish notes, not blockers:
1. The table holds the fired state for only f125-130 (0.2 s) before the rewind starts at f131. Start the rewind on the onset of "Twenty-four" (≈ f136-140) so the boom lands before time reverses. The gate-B fallback "stretch it to 30 f from f124" would remove that hold; prefer stretching it from the "Twenty-four" onset to f152.
2. The pistol is out of frame by f152, so f152-155 is bare sky for 4 frames before the cut. Let it clear the bottom edge on f155.

### Polish (not a blocker)

- **S01 focus.** At 35 mm, f/11, focus 0.40 m, the lock (depth ≈ 0.61 m) blurs by ≈ 0.10 mm on the sensor, about **5-6 px at full res**. It stays sharp on the 108 px tile. If the fired lock state has to read at full size (fact rule), focus at ≈ 0.47 m: the f1 ball and the lock then blur about equally, ≈ 0.07 mm.

### What only the render can prove (gates A and B)

- Pistol ≥ 60 % of the width. The arithmetic gives ~60-63 %, a thin margin.
- Ball ≥ 25 luma off the flame and the sky.
- The flame reads in greyscale.
- `hook_motion.py` first 2 s ≤ 8 (predicted 2-5).
- `cut_count.py`: 0 events before f154, with the snap and the rewind both silent.
- The rewind reads as a rewind, not a glitch.
- Gate D: exactly 4 events.

**Final verdict (v2, after the ball-path fix): APPROVED.**
- `SHOT_TABLE_v2.md` S01 Ball notes, lines 27-28, now carry the view-ray path through (0.72, 0.50), right edge ≤ 0.84, centre held until the snap. Nothing in SHOT_TABLE_v2, SCRIPT or HANDOFF contradicts it.
- One polish leftover, not a blocker: HANDOFF line 69 (gate-B fallback "stretch it to 30 f from f124") conflicts with line 88 ("stretch it from 'Twenty-four', not from f124"). Line 88 governs.
