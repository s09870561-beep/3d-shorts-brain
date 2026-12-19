# VFX reviewer: snowsniper Gate 2 (preview v2)
Score: 4/10 vs studio benchmark. Four of the reel's key effects don't read or look broken: the hiding gag in the scope views, the S07 plume, the S19 bullet, and a white frame at f653. Several others read as CG primitives (water tube, gasket frost, white sticker flashes).

Evidence: zoom tiles in `snowsniper/reviews/vfx/` (breath, scope_ball, plume, water_ice, s11, s12_glint_crop, s13_s15, s16_s17, s18, s19, s19_bullet_crop, s05). Measured = pixel sampling of `_prev/post` or frames.csv; taste is marked.

## Blockers
- [f105-139, f197-214, f292-316, f448-470 | S04/S06/S08/S12] **Your white hood is plainly visible in every enemy scope view**, with your face under it, against the dark FOREST_WALL_S backdrop. At f109 the crosshair lands on your head before the cloud exists. On "No cloud" (f199-211) the crosshair sweeps straight past a white ball with a face. The giveaways (cloud, puff, flash) are the whole motif, and the enemy can obviously already see you, so the logic and the "oh that's smart" payoff both collapse (scope_ball.png, measured visually at 2x). Fix: build a scope-only snow crest (`SCOPE_BERM`, a displaced snow lump, `visible_camera` only in the scope shots) 12-15 cm above the mound line in front of the head, so at most the top 2 cm of the hood shows, broken up with 3-4 snow clumps. Keep the dark backdrop: it is what makes the cloud read.
- [f233-291 | S07, and the S10 match f372-394] **The muzzle-blast plume can't be seen on "blasts" (f246).** f237-253 show no plume at all. It first appears around f259 as a faint pale streak at the right frame edge, only +20-25 luma over the sky behind it (measured f279, row 150: 177 to 207). Its base is out of frame, because `plume()` puts the base 0.25 m in front of a muzzle that sits on the right edge. So the before/after with S10 doesn't read, and the S10 ghost outline is a thin dashed sliver at the edge (f383-391). Fix: in `s07`, start the target shift along the bore at f236 and reach it by f246, not over f240-285 (`tgt_ += bore*0.6*ss(lin(f,236,246))`), and widen the lens 35 to 28. The plume base must sit at about 60 % frame width on f246. Use the same framing in S10 so the ghost lands on the same spot. Make the column read against the sky: raise `MAT_PLUME` glow from 0.05 to 0.35 (gold side), and lower the column `H` from 2.4 to 1.5 m so it fits the 9:16 frame.
- [f653-654 | S16→S17] **Two full white frames** (frames.csv: luma 253, 100 % clipped). S17 starts its camera at `lensp + fwE*0.09`, inside the GLINT_E card (glow 10, size 1.8 m at `enemy_scope_pos(0.03)`). It reads as a render fault, not a transition. Fix: in `s17`, `g = 0 if f < 657`, or scale the glint card to `min(1.8, 0.05*dist_to_cam)`.
- [f806-834 | S19] **The exploding bullet is never visible.** A frame diff over f805-831 shows only the camera creep, with no compact moving object, so there are 27 frames of "slow motion" on an empty frame during "exploding bullet". The impact on "shatters" (f833) is then a one-frame full-frame sheet of white crumbs that bleaches the hood and turns the rifle orange (FLASH_LIGHT 300 W), and it is gone by f835. Only a faint puff remains at the right edge (`impact_point()` sits 0.42 m ahead of the face, at the frame edge). Fix:
  - aim `side_look` at `head.lerp(ip, 0.65)` and use 40 mm so both the hood and the last 1.5 m of the path are in frame;
  - scale BULLET 2.5x for phone legibility and add a 0.3 m heat-shimmer/vapour trail card behind it;
  - at impact: CRUMBS v0 down by 40 % and spread away from the camera (never across the lens); FLASH_LIGHT 300 to 60 W, 1 frame; PLUME puffs `life` 60 to 45, `dmax` 3 to 5, so a dense snow/ice burst hangs for 20-30 f; plus a CLAUDE.md §5 snow trickle off the hood f836-850.

## Major
- [f66-78 | S02] **The glint plant is off-screen.** GLINT_E fires at f68-76, but the camera is looking down at the snow and the back of the hood. Brightest pixel in the top half = snow luma 208 (measured). So S15's "that flash in the trees?" has no plant. Fix: move the window to f74-80 (the tree line is in frame from f75), with glow 20, size 2.0, peak at f77. Check the projected glint against the hood's screen footprint (keep_in clamps the hood near centre and may cover it).
- [f47-78 | S02] **The breath cloud is blue-grey, not gold, and too big.**
  - Colour (measured): cloud RGB (188,189,197) at f55, blue > red, only +17 luma over the snow, and dimmer than the hood. The shot table wants it to be the brightest thing in frame.
  - Size: r1 = (0.20 + 0.06j) x 1.25 gives about 0.9 m across, about 1.5 head widths (f63-67). It then drifts as a horizontal smoke band past the horizon (f75-78). At -40 °C breath is a 0.3-0.5 m jet that thins in about 1 s.
  - The breath is the reel's premise, so this one matters.
  - Fix: in `MAT_BREATH`, raise glow from 0.25 to 0.8 and set the scatter Color to (1.0, 0.86, 0.72). In s02, use exhale size 1.25 → 0.8 and life 64 → 40, and fade over lf 0.15-0.8. Same treatment for the S04 exhale (size 1.7 → 1.2): the scope view reads it fine at 1.2.
- [f326-371 | S09] **The water pour and the freeze read as CG primitives.**
  - Stream: WATER is an opaque pale-blue tube with a constant 5.5 mm bevel, a stiff curve like a straw, with no splash.
  - Wet patch: a flat matte mauve disc that grows to about 0.5 m and reads as a shadow (f341-355).
  - Sparkles: 8 identical, static, flat white blobs (f363-371). They are emissive (`sp3` x 40), so they also glow through the night in S18 (f721-733 dots).
  - Fix:
    - Stream: glass material (IOR 1.33, roughness 0.02, transmission), bevel tapering from 6 mm to 2 mm toward the landing point, a 2 mm noise wobble along the length, and 4-6 CRUMBS as splash droplets at the landing point f328-345.
    - Wet patch: max radius 0.24 → 0.15 m, roughness 0.15 with a coat in the wet zone so it catches the sky, and a 1 cm displacement dip.
    - Freeze front: edge-driven (Voronoi distance-to-edge feathers along the frz radius), not a centre-out fade.
    - Sparkles: Voronoi scale 140 → 400, threshold 0.93 → 0.985, multiplied by sun visibility (`SUN.data.energy`/DAY['e'] via a driver) plus a per-frame random flicker.
- [f399-447 | S11]
  - **Frost** reads as a white rubber gasket ring (f405-413), not fog. Fix `SCOPE_FROST`: a radial edge-to-centre gradient driven by grow, with noise/dendrite breakup, alpha 0.35-0.6, and milky over the whole glass by f412.
  - **Flare** sits about one lens-width left of the objective. It turns the bell into a ghosted shell with a dark crescent, and holds near-constant for 16 f at 5.7 % clipped (f431-446, frames.csv). A sun glint during an orbit peaks and passes. Fix: re-anchor GLINT_S on the measured objective centre (b16 tube data); peak 26 for f432-434, then down to 30 % by f440; size 0.07 → 0.05.
- [f233-235, f376-377, f670-672 | S07/S10/S17] **Muzzle flashes are neutral white cut-out stickers** (measured >240 px = RGB 254,251,243): a hard-edged arrow in S07/S10 and a 4-point star in S17. Emission 14 on (1,0.62,0.25) blows to white under AgX (dragon rule: hot colours ≤ ~1.5). Fix in `b7_fx`:
  - emission 14 → 3 with colour (1.0, 0.55, 0.18);
  - LayerWeight Facing power 0.35 → 0.15, plus a noise alpha so the cones lose their hard edges;
  - random roll per shot;
  - frame f0+1 at 35 % plus a small grey gas puff (one BREATH blob, life 12).
- [f449-469 | S12] **The glint glow shows a rectangular card edge** (s12_glint_crop.png). The halo `exp(-4*rr)*0.18*glow*50` still gives about 1.5 strength at the card edge with glow 9. Fix: halo exponent -4 → -10 and multiply the sum by `1 - smoothstep(0.7, 1.0, sqrt(rr))` in MAT_GLINT. This also protects S15/S17.
- [f540-564 | S14]
  - **GHOST_HOOD reads as a second, solid, light-blue head.** Alpha 0.38 plus emission 1.6 over bright snow is nearly opaque, and it sits behind and up rather than reading as "where your head was".
  - **ARROW_DROP is not visible in any frame:** 4 mm shaft, about 8 cm long, inside the ghost.
  - **ARROW_E** is a thin white bar lost on the bright horizon band (f553-561).
  - Fix:
    - ghost: Fresnel/LayerWeight rim emission only (rim 1.2, interior alpha 0.12), or a dashed pale-blue outline in post instead of a mesh;
    - ARROW_DROP: shaft 4 mm → 10 mm, placed 8 cm in front of the face (camera side) so it isn't inside the ghost;
    - ARROW_E: shaft 6 → 12 mm, plus a dark 1 px outline or a slight drop shadow in post so it separates from the sky.
- [f702-780 | S18] **The time-lapse reads as exposure flicker.** There is no sky in this top-down frame, so the two nights are just the whole picture dropping from luma 155 to 45 in 3 frames (f726→729, f765→768), down to 26 with 18 % crushed at f738 (measured). The emissive ice sparkles also stay lit at night. Fix:
  - `timelapse()` night factor capped at 0.55 (blue dusk, luma ≥ 80), with the dusk dips eased over ≥ 8 f;
  - let the moving shadows carry the time-lapse: they already swing well at f705-725;
  - sun-gate the sparkles (see S09).
- [f628-652 | S16] **The push into his scope ends on a dark-blue blur** with a floating peach ring and no flash on the glass ("this is the flash" is missing). It also has exact repeats f645-651. Fix: GLINT_E on at f634-646, peaking 14 on "you" (f639), plus a bright reflection of the sunlit clearing (a reflection-only white card behind the camera) so the glass reads as glass.
- [f571-600, f655-679 | S15/S17] **The pay-off glint is a timid dot:** about 4 px at 270 wide (≈16 px at 1080), 0 % clipped on "flash" (f574). Behind your front post in S17 it is barely visible (f657-679). Fix: S15 glow 16 → 40 for f573-576 (a star with rays), then settle at 12. S17 glow 10 → 18 and size 1.8 → 3.0, so the post visibly lands on a star.
- [f862-883 | S20] **The match on white goes white → grey → black → lamp.** Luma runs 240 (f862) → 12 with 89 % crushed (f868) → 77 (f883) in 21 frames, a double transition that flickers. Fix in `post.lids()`: lid colour from black (0.01) to backlit warm (0.42, 0.16, 0.12). Extend `whitein` to f870 so the white fades through the opening slit.

## Minor
- [f928-932 | S21] **The white flash out of the calendar is a 1-frame preset pop** (luma 56 → 240). Motivate it: push or whip into the sunlit hospital window over f922-928 and ramp the white over 4 f. It also lands inside frosted fir branches (f931-935).
- [f737-741 | S18] **The crane passes through a tree crown:** dark branches fill the frame, luma 26, 18 % crushed. Add 1.5 m of path clearance or hide the trees within 4 m of the camera.
- [f171-190 | S05] **The snow crumbs on "snow" (f176) are hidden** behind the withdrawing arm (f177-188), and no snow residue stays on the lips afterwards. Start the crumbs at f165, and add a white snow crust on the lips/moustache f165-200 (reuse the frost GN mask on the mouth).
- [f514-530 | S13] **The eye-to-post arrow is a hairline** (6 px at 1080) that crosses the 69 % caption line. Use 12 px with a soft glow, and start it at y ≤ 1250.
- [f376-394 | S10] **The "few ice crystals" can't be seen** (CRUMBS scale 0.6, no glint). Use scale 1.2 with 2-3 sun glints. Rebuild the ghost plume from S07's corrected framing as a filled peach silhouette at alpha 0.2 plus a 6 px dashed edge.
- [scope views] **61 % of each scope frame is pure black** (0.012), so frames.csv flags them as crushed. Taste: fill outside the ring with a dark eyecup-rubber gradient (luma 12-20, slight blur of the scene), or enlarge R from 0.47w to 0.55w.
- [f85-95, f670-680 | S03/S17] **The planned micro-FX (snow dusting off a branch on the fly-through, snow dropping off his branch after your shot) can't be seen.** Add one small PLUME puff (life 25) in focus, or drop them from the plan.
- [final render] Sub-frame blur averaging will smear the 1-2 frame flashes and glint peaks. Keep each muzzle flash and the S15 glint peak over the shutter-open samples (flash k over 2 full frames) and check f233/f376/f670/f574 in the first final chunk.

## Keep
- The scope-view motif: the reticle lock with overshoot on the cloud (f105-118) and the puff (f292-296), and the thick cauliflower breath cloud as seen through the scope (f117-133).
- The recoil, the snow lit by the muzzle-flash light on the mound (f233-235), and the shadow swing at the start of the time-lapse (f705-725).
- The S11 flare as a concept (the big star on "flashes" at f433) and its timing. Only the anchor and the hold need fixing.
