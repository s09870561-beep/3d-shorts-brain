# Captions & graphics reviewer: snowsniper Gate 2 (preview v2)
Score: 6/10 vs studio benchmark. The word captions follow the sniper spec and land on their onsets. Five graphics defects break or blur key beats: an off-screen ghost plume, a counter fighting the caption, invisible peach rings on the scope field, captions on top of the calendar text, and unreadable labels.

Method: I simulated the caption events from `assemble.py` and the timestamps, and checked them against the VO envelope (10 ms RMS) in 11 regions. I measured luma under the text by comparing the captioned video with `_prev/post` frames (`reviews/cap_analysis.json`). Crops are in `reviews/cg/` (grid1–4.jpg). Caption cap height is 23 px at 960 (2.4 % of frame height, about 46 px at 1920). That is under the 4 % checklist, but it is the sniper size the user asked for ("exactly like the sniper video in size and font", blister lesson), so I have not raised it as a finding. The 69 % caption height is also part of that spec.

## Blockers
None.

## Major
- [f381–393 | S10] **The ghost plume is drawn off-screen.** `overlay_state` has `plume_base` = (1191, 1137) (x is outside the 1080 frame) and `plume_top` = (1520, −1039). The ellipse is centred at about (1355, 49), so only a sparse dashed peach streak shows. It falls from the sky to the muzzle and reads as a glitch, not a "before/after" (measured, `cg/grid4.jpg`). Fix: in S10 do not use the projected plume points. Draw the dashed outline over the S07 plume's screen box (measure it on f289, which is the same framing): about x 820–1060, y 520–1000 at 1080. Clamp it inside the frame and give it a stroke of at least 10 px at 1080 with the same glow as `ring()`.
- [f744–757 | S18] **Two different numbers are on screen at once.** The top counter rolls 20→498 while the coral caption below already says "500" (f750: "385" over "500", `cg/grid1.jpg`). Fix: drop the word caption for "500" (ev index 79) and leave the caption band empty from f744 to f763. The counter is the caption here. Leave "Over" (f739) and "Hits" (f763) as they are.
- [f105–136, f292–316, f448–470 | S04/S08/S12] **The peach giveaway ring is invisible on the pale scope field.** Ring luma is 189 against 190 around it at f130, and 182 against 171 at f465. Only the hue changes, and it is a hairline (measured). This is the hook's "this is the giveaway" graphic, on "cloud" at f123. Fix in `ring()`: add a dark under-stroke (#141414 at 60 %, 3 px wider than the ring, drawn first, like the caption outline), raise the stroke from 7 to 12 px at 1080, and keep alpha at 1.0 for the first 8 frames before it settles to 0.45. The puff ring (radius 96 px) also sits on the crosshair and does not wrap the plume. For S08, size `rad1` to the plume (about 220 px).
- [f883–927 | S20] **Captions sit on top of the calendar's weekday text.** At f889 "Up" covers PERJANTAI, at f895 "The" covers LAUANTAI, and at f913–927 "Ends" covers KESKIVIIKKO (two text layers overlap: `cg/grid1.jpg` f915, `grid2.jpg` f893). It looks unfinished. Fix, either one:
  - (a) tilt the S20 camera so the weekday line sits at y ≤ 1180;
  - (b) blank the weekday line on the calendar page.

  As a last resort, give the caption a per-event y of 1440 for f883–927.
- [f762–792, f956–989 | S18/S21] **The small labels can't be read on a phone, and one is wrong.** Style L at fs 58 gives a cap height of about 1.3 % of frame height (estimated from the measured 100→2.4 % ratio). At 1 s per label they won't register. "KOLLAA, FINLAND · 1940" is also inaccurate: his fighting ran from Dec 1939 to Mar 1940. Fix:
  - raise L to fs 84;
  - change the text to `KOLLAA, FINLAND · 1939–40`;
  - write the lifespan closed: `1905–2002` (no spaces, matching the shot table);
  - if neither label can stay at least 30 f at that size, cut it.
- [whole reel | spec] **The gold keyword emphasis from the sniper spec is missing.** `sniper_FINAL.ass` puts gold `&H2EC9FF` at fs 116 on 9 payoff words (Tiny, Nothing, Sky, Misses, ...). Here every word is plain white apart from the coral numbers, so the three clever fixes get no visual accent (taste plus a spec match). Fix: add a GOLD set in `assemble.py` and colour these words: Cloud (f123), Snow (f176), Puff (f297), Freezes (f360), Flashes (f433), Iron (f506), First (f670), Jaw (f853), Häyhä (f973). That is 9, the same as the sniper.

## Minor
- [f122, f893] **The two 1-frame captions ("shortest caption 1") are Whisper overlap errors.** "the" has e=4.00 before s=4.02, and the second "the" (s=29.781) overlaps "day". VO envelope: "the" starts at 3.93 s (f119) and "cloud" at 4.02 s (f122); "day" runs f894–899, the second "the" sits at f900 and "war" at f901 (measured). Fix with a frame override in `assemble.py`:
  - The f119–122 (at the moment "At" covers it; "The" is 3 f late);
  - Cloud f122–137;
  - Day f893–899;
  - The f899–901;
  - War f901.
- [f263, f283, f387, f419, f431, f447, f565, f582, f584, f803, f850, f990] **12 captions are on screen for only 2–3 frames.** They flicker and can't be read. The speech is genuinely that fast (onsets confirmed), so retiming won't help. Fix: enforce at least 4 frames by starting the short word up to 2 f early, taking the frames from the previous caption when it has 8 f or more. For example, "And" f431→429, "In" f582→580, "The" f990→988. That is still one word at a time.
- [f343–360, f639–666] **A repeated word hides the swap.** "It."→"It" and "you."→"You" show as one caption for 17 and 27 frames straight through the silence (VO below −50 dB at f351–357 and f649–652). Fix: end the first "It" at f351 and the first "You" at f649 so the frame is blank until the next word, and the second word reads as a new line.
- [f433–447, f853–862 | S11/S19] **White captions sit on near-white backgrounds.** Measured median luma under the fill: 211 under "Flashes" (99 % of the box above 200, on the flare core) and 212 under "Jaw" (white-out). Also above 200: Breathe/Out f37–66, Mouth/Snow f163–197, History f1026–1048. They still read because of the 5 px outline, but these are the weakest frames. Fix: make the Sh shadow more opaque (&H70→&H40 alpha) for events whose background is above 200, or for the whole reel.
- [f913–928 | S20] **"13 MARCH 1940" is up for only 15 f (0.5 s), and the pop takes 5 of them.** Fix: hold it to f938 and let it fade inside the white flash (f928–931) rather than ending at the shot boundary.
- [f515–534 | S13] **The eye→post arrow is a pale-blue hairline.** It is 6 px at 1080, pale on a pale sky (`cg/grid3.jpg` f520), and its tail starts under the "Sights" caption. Fix: stroke 12 px with a 50 % #141414 under-stroke, start the tail at y ≤ 1240 (above the caption band), or cut it. The picture already shows notch-to-post.
- [f641–652 | S16] **The lens ring outlives its beat.** Once the camera is inside the glass (distance 0.09) it floats on an empty dark blur. Fix: fade the S16 outline out over f638–642.
- [stats] **Stat sizes have no system.** They are 170 / 150 / 160 / 118 / 132 / 88. Fix: use two tiers, numbers at 160 and word stats at 120. "DEADLIEST SNIPER\NIN HISTORY" goes to 110 on two lines; check that it stays inside x 60–1020.
- [f16–37, f706–739] **Captions repeat the stat.** The caption "40°" sits under the stat "−40 °C", and "100" under "100 DAYS". On snow the coral numbers are darker than the background (fill luma 139 against 132–180, measured), so they read by hue only. Fix (optional): for f16–37 change the caption to "Forty", which matches the voice and the sniper spec's spelled-out "Nine", so the stat carries the digits.

## Keep (max 3 lines: what works and must not be lost in fixes)
- Sniper-spec captions: one Title Case word at a time, hard swaps, on measured onsets in every region I checked. Häyhä has its diacritics, the true minus in "−40 °C" is correct, and the font has every glyph used (− ° Ä ä · – checked).
- Every stat lands on its spoken word (f16, f706, f744, f913, f952, f993). The 0→500 roll is a strong scale beat once the caption conflict is gone.
- The 3D Finnish calendar is accurate: 8 March 1940 was a Friday (PERJANTAI) and 13 March a Wednesday (KESKIVIIKKO).
