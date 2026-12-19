# Lighting reviewer: snowsniper Gate 2 (preview v2)
Score: 6/10 vs studio benchmark. The snow exteriors are bright, warm against cool, and read well (S01, S05, S21, S22 look expensive). Below studio grade: the S20 hospital is a muddy dark room, the S18 nights fall into a navy void, two key giveaways (the S07 plume and the S16 glass) don't light up, and the only lights are SUN + HDRI, so there is no rim or bounce on any character.

Method: luma and RGB box samples on `_prev/post/fNNNN.png` (270x480) and frames.csv. Analysis images are in `reviews/light/`. Lights were read from b1_world.py, b7_fx.py, b15_hospital.py and s_shots.py. Values are measured unless marked "taste".

## Blockers
- [f865-927 | S20] **The hospital is a dark, muddy room right before the finale.** The shot averages luma 62 against a reel average of 125. f885-927 sit at 53-60. f877-883: the ceiling is navy (L44, RGB 36/45/56) even though `MAT_H_CEIL` is cream 0.72. The pendant lamp is a blown disc: 3-8.6 % of frame clipped for about 16 frames, and about 25 % of frame at f883. On "war ends" the white calendar page measures **L68 against the wall's L65**, so white paper reads as grey cardboard (f905). This is the dark-void look the user has rejected, at 29-31 s. Cause: the room sits at z = -40 with the sun at 0 and the world at x0.12. `H_LIGHT_WIN` is only 140 W (an EEVEE area light of 1.1x1.3 m), and the 45 W lamp under a downward enamel shade leaves the ceiling unlit. Fix (b15_hospital.py and s20()):
  1. `H_LIGHT_WIN`: 140 W → **800-1000 W**, 6500 K, size kept. Raise the `MAT_H_SNOWOUT` emission from 3 → 6, so the window wall reads as daylight.
  2. Add **`H_FILL_CEIL`**: an area disc 0.6 m wide just above the shade, facing +Z, **60-80 W at 2700 K**. This gives a warm pool on the ceiling for the waking POV.
  3. Bulb/shade emission: 9 → **3**, so the lamp core clips for 2 frames or fewer and covers less than 5 % of the frame.
  4. Add **`H_KEY_CAL`**: a spot raking across the calendar from the window side, 0.15 m radius, about 40 W, 5500 K. Targets: page **≥ 170**, cream wall about 110, shot mean **95-120**.

  Keep the eyelid black (f867-875). That is post, and intended.

## Major
- [f727-739, f767-777 | S18] **The night frames are too dark and they strobe.** Snow measures L41-47 (RGB 33/49/66). f735-739 reach **L26 with 11-18 % crushed**. The sheet tiles f733 and f769 read as flat navy with Simo almost gone. The dusk lasts only 2-4 frames (f725 L155 → f729 L45; f765 L128 → f767 L41), so it reads as a flicker rather than a sun sweeping across the sky. Fix in s_shots.py:
  - `sun_day()`: change the night floor `1.0 - 0.85*night` → `1.0 - 0.55*night`.
  - Add a **MOON** sun lamp opposite the sun, 0.2-0.3 W/m² at 10000-12000 K, with energy = night.
  - In `timelapse()`, widen the dusk band from `ss((el+0.10)/0.16)` to `/0.30`, so 6-8 frames of orange dusk show each cycle. Or use cycles = 1.5 instead of 2.
  - Targets: night luma **80-95** (still clearly night against day at 175), crushed < 1 %.
- [f735-741 | S18] The crane passes **through a spruce crown**. The canopy interior gets no light: L26 with 18 % crushed, a black-green frame (f739). Fix: route the camera path clear of the crown, or hide that tree for S18. Nothing in the lighting can fix the inside of a tree.
- [f246-291 | S07] **The blast plume is darker than the sky behind it:** plume L194 against sky L210 at f277. It reads as faint haze, not "a white flag hanging in the sunlight". The comment at s_shots.py:609 promises "backlit so the plume glows", but `MAT_PLUME` has aniso 0.3 and glow 0.05. Fix (b7_fx.py:94): anisotropy **0.3 → 0.65** and glow **0.05 → 0.20**, using the warm emission colour (1.0, 0.70, 0.42) the breath already uses. Raise density about 1.5x in the column. Target: plume ≥ 25 luma above the sky, warm-tinted, like the S08 scope view where it already reads.
- [f637-652 | S16] **The payoff glass is a murky navy void.** The frame is L21-80, with a mean of 52 held for 15 frames, f645-651 repeated. The table promises that "the flash is his scope glass", with the bright clearing in the reflection. At f643 the glass is the darkest thing in frame. Fix:
  - Keep `GLINT_E` on, at 2-3x size, through f637-648 so the glass flashes in the push.
  - Set the objective glass roughness to about 0.02 with full specular, so it reflects the sunlit clearing behind the camera.
  - Target: centre of the glass **≥ 150**, frame mean ≥ 85.
- [f605-636 | S16] **The enemy's fur hat and greatcoat merge with the dark trunks.** At f619 the hat is L32 against trees at L27, only 5 luma of separation. The only lights are SUN + HDRI, and there is no rim (CLAUDE.md §5 asks for cool rims behind dark silhouettes). Fix: add **`RIM_ENEMY`**, an area light 0.25 m behind and above him camera-right, **9000 K, about 40-60 W**, on for S16 only. Target hat/shoulder edge ≥ 20 luma above the trunks.
- [f499-534, f655-690 | S13, S17] **The rear sight and mittens are a black smear over the lower 35 % of the hero "your view" frames.** f511 measures L28 (RGB 21/29/37) against snow at L120. This is the f670 hero-gate frame. Blued steel above sunlit snow should carry a cool bounce. Fix: add **`FILL_SNOWBOUNCE`**, an area light 1.0 m below and in front of the rifle facing up, **9000 K, 25-40 W**, for S13 and S17 only. Target L55-70, so the blur reads as metal and the notch silhouette holds.

## Minor
- [f1-36, f163-196, f1030-1053 | S01, S05, S22] There is no visible catchlight. The eye is a dark slit under the hood brim in the f1 zoom, and key:fill on the face is a flat 1.25:1 (L123 lit against L98 shadow). Fix: add a tiny camera-side **`EYE_CATCH`** point light, radius 0.08 m, 3000 K, 2-5 W, excluded from the snow if possible. Re-check at full resolution in the hero-frame gate (the preview can't resolve it).
- [f58-73 | S02] The breath stays gold only at f54-56 (cloud L202 warm against snow L174). By f61 it is neutral grey and only +10 above the snow (L178 against 168). Fix: decouple the `MAT_BREATH` glow from density (floor about 0.15), so the thinning cloud stays the warm, brightest element until f70.
- [f431-444 | S11] The flare core clips (5.8 %) for 14 frames. The bloom is intended, but decay the core after f437 so clipping is < 1 % by f440. The texture of the glass edge then returns.
- [f931-945 | S21] In the high descent, Simo is white on white with almost no shadow structure at that distance. The low sun already gives long shadows from f949. Let the descent start a few frames later, or lower it, so his shadow on the snow reads from f937.

## Keep
- The low 3000 K sun from camera-left with cool 9000 K sky fill. The warm-face / blue-shadow split in S01, S05 and S22, and the long gold shadows in S21, are the look of the reel.
- The bright-world exposure: the exterior snow sits at L150-180 with < 0.3 % crushed outside the scope masks and the planned dark beats.
- The scope inserts' cold green grade against the warm world. S08 (the plume against dark forest) is the best giveaway read in the reel.
