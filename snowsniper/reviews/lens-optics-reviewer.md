# Lens & Optics Reviewer: snowsniper Gate 2 (preview v2)
Score: 6/10 vs studio benchmark. The lens choices are well motivated: an 85 mm face close-up, wide witness shots and push-zooms. The optics are let down by on/off DoF pops, an iron-sight payoff that doesn't read, a blurry reflection at the reveal, and no lens FX at all.

Method: per-frame `lens`/`focus` from overlay_state.json; f-stops from the `cam()` calls in s_shots.py; Laplacian variance per region on `_prev/post/fNNNN.png` (odd = rendered frames); clipping from frames.csv. Analysis crops are in `snowsniper/reviews/lens/`. Pixel blur sizes are for 1080x1920 (36 mm vertical sensor, CoC 0.03 mm ~ 1.6 px). Sharpness is judged only as a relative change between frames, never as an absolute.

## Blockers
- [f657-690 | S17] **The iron-sight payoff doesn't read.** The camera sits 11 cm behind the notch at 60 mm, f/5.6, focused on the post (0.775 m). That puts the rear notch at about 290 px blur, a black mass over the bottom 55 % of the frame. The tree line is at about 48 px blur, and the glint spreads into a disc too dim to see: it shows at f655 and is gone from f659.
  - Measured: Laplacian variance of the tree band drops from 1060 (f655) to 8 (f657-667), and the glint is not visible at f661-669 (`lens/s17_ironsight.jpg`).
  - "The front post lands on his glint" has no visible target, so the reel's turn (f670 "first") lands on nothing.
  - Fix: move the eye to about 0.30 m behind the notch (close to a real cheek weld). Keep 60 mm, stop down to **f/11**, keep focus on the post.
  - Expected look: the notch becomes a readable soft V of about 40 px blur, and the tree line goes "slightly soft" at about 19 px.
  - Also raise GLINT_E about 3-4x for f657-670, so that its defocus disc stays the brightest thing in frame, sitting exactly on the post tip by f664.

## Major
- [f653-654 | S16→S17] **Two frames are 100 % white** (frames.csv: clipped 100 %, luma 253). `glint_e` depth is 0.064 m on f653, so the glint sprite sits on the lens as the camera leaves his scope glass. It reads as a strobe glitch at the reel's turn. Fix, either:
  - hide GLINT_E while its camera depth is under 5 m; or
  - if a flash cut is wanted, make it a designed 3-frame flash peaking at about 85 % white (not clipped), shaped 0.85 / 0.5 / 0.15.
- [f638-652 | S16] **The reveal "That's the sniper hunting you" is 15 frames of dark blue mush.** Focus is on the glass at 0.09 m, 100 mm, f/4. A reflection's virtual image sits at the reflected object's distance (about 250 m), so a glass-plane focus is the wrong focus target. The glass also renders see-through (dark trunks) instead of mirroring the white clearing, and the peach ring circles nothing (`lens/s16_reflection.jpg`). Fix:
  - From f638 to f644, rack focus from 0.09 m to about 250 m (or turn DoF off), so the rim goes soft and the reflection goes sharp.
  - Make the objective mirror-like (Fresnel up, or IOR about 1.7 with a coating tint), or comp a reflection plate into the ring. The plate is a 100 mm render from the lens looking back at Simo's mound: a white clearing with a tiny hood in the centre, with slight barrel bulge.
- [f1035→1037 | S22] **DoF pop on the loop push.** `fstop=2.4 if f > 1035`: at 76 mm, 1.09 m, the background goes from sharp to about 127 px blur in one frame. Measured: background-band Laplacian variance 49.8 → 8.4 (`lens/s22_dof_toggle.jpg`). Fix: DoF on from f990, focus on the eye, and ramp the f-stop with `keys(f, [(990, 22), (1015, 11), (1040, 4), (1051, 2.4)])`. The loop frame stays identical to f1 (85 mm, f/2.4, focus 0.954).
- [f621→623 | S16] **DoF pop as the swing ends.** It switches on at f622 (60 mm, f/4, 1.04 m), so the trees go from sharp to about 49 px blur in one frame. Measured: Laplacian 171.7 → 4.4, a 39x drop (`lens/s16_dof_toggle.jpg`). Fix: DoF on for all of S16, focus on his eye/scope, with f-stop `keys(f, [(601, 16), (622, 4)])`.
- [f690→691 | S17→S18] **Optical seam.** S18 starts with DoF off, so in one frame the blurred notch snaps to a sharp, differently shaped V-block and the tree line snaps sharp. Measured: notch-region Laplacian 19.8 → 226.8 (`lens/s17_s18_seam.jpg`). Fix: carry S17's DoF into S18 from f691 to f705, pulling focus 0.775 m → 30 m and the f-stop up to 16, and only then drop DoF as the crane rises.
- [f405-447 | S11] **The scope macro misses focus for most of the orbit.** It is 85 mm, f/3.2, at 0.12-0.31 m, which gives 0.4-1.5 mm DoF, and the focus target is a point on the tube's axis, about 15 mm behind the surface the camera sees. The whole tube is soft at f411-420 and again on the glint frames. Measured: the 90th-percentile tile sharpness falls from 45 (f411) to 10-12 (f435-447). Fix:
  - Focus on the near tube surface (look point + 0.015 m toward the camera), moving to the objective rim from f428.
  - Use **f/8** (about 3.7 mm DoF at 0.24 m). The background still melts.
- [all 3D shots] **No lens FX at all: "too clean CG".** No builder or post script creates the CLAUDE.md §5 compositor (no Glare, no Lens Distortion, no vignette).
  - Measured edge/centre luma on flat snow frames is 0.98-1.03 (f79, f319, f565, f937), so there is no falloff.
  - Glints and flashes have no bloom, so they read as sprites.
  - Fix: add the 5.x `compositing_node_group`:
    - Fog Glow, mix -0.7. Test the threshold on f241, f433 and f1 first: sunlit snow may pass 1.5-2.0, so raise it until only the flash, glint and flare bloom.
    - Lens Distortion: distortion 0, dispersion 0.004.
    - Ellipse-mask vignette, 12 %.
  - The post.py scope overlay replaces scope frames, so they stay as they are.
- [f105-136, 197-214, 292-316, 448-470 | S04/S06/S08/S12] **The scope POV has only part of the optics.** It has a round field and a soft inner vignette. It lacks the eye-relief shadow, the edge is a hard 0.006R step into flat black (S12 f448: 60.7 % crushed), and the "fringe" is a uniform blue rim, not chromatic aberration. Fix in `post.py scope()`:
  - Feather the edge to about 0.03R.
  - Add an off-centre eye-relief crescent: 25-40 % darker over r 0.85-1.0, offset about 0.04R, drifting 1-2 % on each reticle snap.
  - Add true lateral CA: R scaled +0.4 % and B -0.4 % radially for r > 0.6, about 2 px at the edge.
  - Paint the surround as an eyepiece housing at about 0.04 linear with a faint eyecup ring, instead of 0.012.
  - Optionally add 1 px of softness for r > 0.85.

## Minor
- [f793-861 | S19] **Inconsistent "camera body".** S19 is 50 mm at 1.7 m with DoF off, while S14 (50 mm, 1.6 m) is f/5.6. The horizon behind the hood is fully sharp, and the in-profile bullet has no separation from the bright field. Fix: f/5.6 with focus on the hood, giving about 14 px background blur. Apply the same default to S07/S10 at 35 mm, identical in both so the match shot holds.
- [f61→62 | S02] **Small DoF toggle** (f/4 off at f62). Theory says about 11 px at full res; the crane hides it in the preview. Ramp the f-stop 4 → 16 over f56-66 instead of switching it off.
- [f431-444 | S11] **The flare clips 3.7-5.7 % for 14 frames** (frames.csv) and uses a 4-point cross-screen star, while the muzzle flash is a 5-point star and the S15 glint is a round dot. Fix:
  - Peak at f433 only, at ≤ 3 % clipped, and decay by f440.
  - Give every glint and flare one aperture signature: a 6-point star (hexagonal iris) at 40 % strength.
- [f745-792 | S18] **Weak scale cue in the aerial.** At 24 mm, 420 m up and -49° pitch there is no horizon or sky, so the forest patches read close to moss or a model. Fix:
  - Pitch up to about -35°, so hills and the horizon fill the top 12-15 % (clear of the 15 % status zone).
  - Add a mist pass (start 400 m, depth 2500 m, 25-30 % toward the sky colour), so the far ridges lift in luma.

## Keep
- S01/S22 loop camera: 85 mm, f/2.4, focus on the near eye at 0.954 m, with no face distortion. The eye is sharp and the lips soft (Laplacian 1171 vs 622 on f1), and lens/focus at f1053 equal f1.
- The S13 rack to the sights lands on "iron sights" (f506-514), and the S15 35→90 push-zoom toward the glint is a motivated crash-in, not an accidental vertigo zoom.
- Keep the long "enemy scope" lens (2400/1500 mm). It is not physically a 3.5x PU, but it is a recorded decision that makes the giveaways read.
