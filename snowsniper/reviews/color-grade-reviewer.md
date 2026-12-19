# Color grade reviewer: snowsniper Gate 2 (preview v2)
Score: 5/10 vs studio benchmark. The hook face and loop are graded well, but the colour script in SHOT_TABLE_v1 is not on screen yet. The plan has gold-lit giveaways, a golden legend and a clear hospital. Measured: the giveaways are the colour and brightness of the snow around them, S21 is the least saturated shot in the reel, and the hospital sits at 50-76 luma.

Method: per-shot stats on the pre-encode PNGs `_prev/post/fNNNN.png` (270x480; about 6 frames per shot), box samples, 1-D banding slices on the v2 mp4, and caption crops from the captioned mp4. Scripts and images are in `snowsniper/reviews/cg/` (shots.py, key16.jpg, banding_stretch.png, caps5.jpg, q4.png, f283.png). Y = Rec.709 luma 0-255. R-B = mean red minus blue.

## Blockers
- [f246-291 | S07] **The snow plume (giveaway 2) is invisible against the sky.** Measured at f283: plume core Y 208.6 / R-B +17, sky beside it Y 211.2 / R-B +10. The plume is 2.6 luma darker than its background and the same hue. On a phone, "blasts the snow into a white puff" shows nothing, so S08's crosshair snap lands on something the viewer never saw. The sky is a flat pink-grey (f229 sky box R-B +3.8, sat 0.03) and fills the top 40 % of S07/S10/S19. Fix (two parts, both needed):
  1. Plume volume (b7): add the same density-scaled gold emission as the breath, about RGB (1.0, 0.58, 0.28) linear, so the core reaches Y ≈ 230 with R-B ≥ +35.
  2. b1 gradient camera sky: zenith about #7FA6CF (Y ≈ 160) grading to #F3D3AE at the horizon. Target: plume at least 40 luma above the sky directly behind it, and gold against blue.
- [f54-76 | S02] **The breath cloud (giveaway 1, on "out") is not gold and not the brightest thing in frame.**
  - Measured: f55 cloud RGB 154/151/159, hue 265° (lilac-grey), sat 0.05. f61 cloud Y 179, R-B -15.6; the snow behind it is Y 168, R-B -15.4. The cloud has the same tint as the snow and is only 11 luma above it.
  - The lesson already notes that sun scatter alone reads grey-blue, so the current emission is too weak.
  - Fix (b7 breath material): raise the gold emission about 3x (colour about (1.0, 0.55, 0.25)). Where the sun is behind the cloud relative to the camera, set the volume anisotropy to +0.6. Target: core Y 225-235, R-B ≥ +35, at least 40 luma above the snow behind it.

## Major
- [f107-136, f292-316 | S04, S08] **The scope grade erases the giveaway.**
  - Measured: f121 cloud in scope Y 151, snow field Y 193 (the cloud is 42 luma darker than the field). f299 plume Y 123. Both are mint (hue 110°, sat 0.07).
  - Cause: `post.py scope()` flattens everything to `lum*tint*0.92 + img*0.25`, so no warmth can survive.
  - Fix in `scope()`:
    - Keep the chroma on hot spots: `w = smoothstep(0.70, 0.95, lum)`, then `img = cold*(1-w) + img*w*1.05`.
    - Pull the snow field below the horizon down about 15 % (×0.85, about 193 → 165).
    - Result: the (now gold) cloud and puff become the brightest, warmest thing inside the ring.
- [f16-136, f292-316, f448-470, f565-600 | peach outlines] **The peach ring has no luma contrast on snow.** #F5B88A is Y 194. Scope snow is Y 193, and the S07 sky and S15 snow are Y 200-210. Measured on the S04/S08/S12 tiles, the ring only shows where it crosses dark trees. Fix in `post.ring()`: before the peach stroke, draw a dark under-stroke, `over(img, dilate(lay, 3*k px), BGR(0.09, 0.14, 0.23) i.e. #3A2417, 0.55*a)`. Keep the peach on top, so the ring reads on white at about 3:1.
- [f862-927 | S20] **The hospital is underexposed and muddy.** Measured f925: the calendar "white" paper is Y 69 / RGB 73-68-63, the wall Y 58, the frame max Y 76, and luma std 18.5. The whole shot sits inside a 50-76 band. The "13 MARCH 1940" beat ("the war ends") plays on a dim grey-brown card, after S19 at Y 164 and before S21 at Y 170.
  - Fix: +2.5 to +3 EV for S20 only. Do it with lighting: M_SNOWLIGHT window and bulb strength about ×6, or a per-shot `view_settings.exposure` key over f862-927.
  - Targets: paper 200-215 (not 255), walls 130-150, lamp core capped at 245.
  - Grade the walls a pale institutional green-grey (about #9AA89F) so the hospital has its own colour against the warm snow world.
- [f928-989 | S21] **The "golden light legend" is the coldest, flattest daylight shot in the reel.**
  - Measured S21: sat 0.128, the lowest of all 3D shots (S01 is 0.253). R-B -12.5. Lit snow R-B -23 (f950). Suit Y 175 at sat 0.09.
  - S01 snow and hood, the reel's own reference for "gold sun", read R-B +33.
  - Fix in s_shots, per shot: S21 sun at 2700 K, elevation about 4°, strength +30 %. Ramp S22 from there to the S01 values so the loop still matches. Fallback in `post.py`, keyed on `shot == 's21'`, in linear: a highlight gain of R 1.10 / G 1.00 / B 0.85 above 0.5 luma and saturation ×1.25.
  - Target: lit snow R-B +35 to +45, shadows stay R-B about -20, mean sat ≥ 0.22.
- [f1-36, f137-196, f471-534, f1015-1053 | rifle stock] **The rifle stock is the only saturated object in the reel, and it clips.**
  - Measured: orange sat 0.86-0.94. 3-7 % of the frame has B < 10 (f1 RGB 134/52/3; f481 6.9 % of pixels above sat 0.9).
  - It takes the 10 % accent away from the frosted face in the hook and from the S13 sights. Phones push it further into posterised neon orange.
  - Fix in b3 lookdev on the drcrazzie Mosin material: Hue/Sat node with Saturation 0.70 and Value 0.85, giving a darker walnut with albedo ≤ 0.45 and sat about 0.6.
  - Fallback in post: on hue 10-35° with sat > 0.75, multiply sat ×0.75.
- [f326-371 | S09] **Water and ice have no value or colour change. These are the lowest-contrast frames in the reel.**
  - Measured: wet patch Y 156 vs dry snow Y 162 (only 6 luma darker), R-B -16 vs -27. f367 ice Y 171, sat 0.08, luma std 9.8. The ice is lighter and greyer than the snow and reads as a frosted plate.
  - The sparkles are hard pure-255 specks, which reads as CG.
  - Fix (b12):
    - Wet snow albedo ×0.55, about Y 115.
    - Ice: roughness 0.05-0.1, base about (0.55, 0.65, 0.75), reflecting the sky, so R-B is about -35 at sat about 0.25. Then "freezes" becomes a visible shift from grey wet to blue glass.
    - Sparkles warm (R-B +40), capped at 240, and 2-3 px at full res.
- [f637-652 | S16] **The scope-glass payoff is a dark saturated steel blue.** Measured f643: lens Y 57, sat 0.51, R-B -41, showing only blurred blue trees. The plan says the glass shows "the white clearing where you hide". The reveal "this is the flash" has nothing bright or warm in it. Fix (b16 objective glass): coating close to a mirror (roughness 0.02, high specular), angled to pick up the sunlit clearing so the reflection reaches Y ≥ 170 at R-B ≥ +20. Add a small warm sun glint (R-B +60) at the ring centre.
- [f653-654 | S16→S17] **Two frames are pure white (Y 253, 100 % clipped, sat 0).**
  - There is no whiteflash in the overlay state. The f653 camera sits 6 cm behind the enemy's lens with `glint_e` at 0.064 m, so the glint emitter fills the frame.
  - On a phone this is an unmotivated strobe on "You fire first". (In the final, f654 is a real frame at 219 m, so it may be one frame.)
  - Fix: start the S17 camera outside the glint radius. If a flash is wanted, make it a single frame at the glint colour, about (245, 230, 200), never 255.
- [f855-868 | S19→S20] **The white-out turns into a dead grey frame and then black.**
  - Measured: Y 240 (f861) → 121 (f865, flat grey, sat 0.05) → 12 (f868, 89 % crushed) within 7 frames, because the white-in fades over closed near-black lids.
  - This breaks the planned "match on white" and adds a 228-luma strobe.
  - Fix in `post.py`:
    - Start the lids at 0.15-0.25 while whitein is still ≥ 0.6, so the lamp bloom grows out of the white.
    - Give closed lids a warm translucent eyelid red instead of black: RGB about (0.20, 0.06, 0.04), keeping Y ≥ 30.
- [whole reel; worst f855-862, f229-291, f721-792 | banding] **High banding risk in the final.**
  - `post.py` quantises with `img*255 + 0.5` and no dither.
  - Measured on the mp4: the f859 white-out has 5 levels over 400 px, and the contrast stretch shows blocky contours. The f229 sky has 30 levels over 300 px with grain of 0.47 LSB. The f733 night sky has 0.17 LSB grain. The final's higher samples will remove the noise that hides this now.
  - Fix:
    - Replace `+0.5` with TPDF dither: `img*255 + np.random.triangular(-1, 0, 1, img.shape)`.
    - Add about 0.5 % luma grain.
    - Encode the master at crf 14-16 with `-x264-params aq-mode=3:deblock=-1,-1`.
- [f215-394, f793-861, f928-989 | snow wides] **The wide snow shots are milky, with no anchor darks.** Measured p05: S07 121, S09 141, S10 130, S19 91, S21 86. Luma std 27-35, against 58 on the f1 hook. Phones lift this further into grey mush. Fix: a shared `post.py` curve for `mode == '3d'` outside S18/S20: pull the shadows from about 25 % grey down by about 12 luma along the cool axis (shadow R-B -35 → -45), with highlights untouched. Target p05 ≈ 60-70 on the wides.

## Minor
- [f16-36 | captions] The coral number caption "40°" (#FF7468, Y 145, hue 4°) sits on skin (Y 140, hue 16°): same luma and hue family, so only the outline carries it. The hook already has three warm accents (yellow stat, coral number, orange stock). Fix in assemble.py line 77: when a yellow stat pop for the same number is on screen, set that number white.
- [f762-792, f956-989 | small labels] "KOLLAA, FINLAND · 1940" and "1905 – 2002" (style L, 58 px, #F4F4F4) sit on snow or sky at Y 190-210. Fix: 64-66 px and outline 6, or a 40 % dark backing.
- [f431-447 | S11] The star-burst is neutral white (core R-B +1.6, halo +10) with 6.4 % of the frame clipped for 14 frames. Fix: tint the halo gold (R-B +40 to +60) to tie it to the "sun gives you away" script, and cap the core at 245.
- [f233-240, f376-380, f670-675 | muzzle flashes] They are near-neutral (R-B +10 to +20 on the hottest pixels). Fix: 2200 K orange core (R-B about +60) with a white centre at most 3 px.
- [f806-853 | S19] Simo's skin is grey-mauve (f817: hue 358°, sat 0.22, Y 89), while in S01/S05 it is warm. A cold, sickly face fits the danger beat, but it reads as an unlit CG face. Fix: warm bounce from the snow on the near cheek (+8 R, +0.05 sat), or move the sun a little round to rim the hood.
- [f1-36, f1015-1053 | S01/S22 skin] Skin is a little red and over-saturated (f1 cheek hue 15.6°, sat 0.56, R-B +120). Phones will push it towards orange. Fix: skin-qualified sat ×0.85 and hue +4° (target about 20°, sat about 0.45). Apply it identically on f1 and f1053 so the loop stays matched.

## Keep
- The loop colour match is exact: f1 and f1053 have identical stats (seam 1.22). The warm face against the cool background in S01/S05/S22 (face R-B +120, background -31) gives real depth.
- The cold mint scope image inside its black ring is a clear, instantly readable mode signal. Keep the look and only free its highlights.
- The bold yellow stat pops with a dark outline read on every background tested (face, snow, sky, trees, wall).
