# Why the Winner Let Him Shoot First: shot table v2 (APPROVED)

**Approved by the owner on 2026-12-22**, together with the title, on the condition that the reviewers approved. The fact, story and hook reviewers all signed off on this version the same day (`writers_room/reviews_*.md`, "Final sign-off (v2)"). A change of content needs a new approval; re-timing to the locked VO does not.

Supersedes `SHOT_TABLE_v1.md` (the medical draft, kept for history). Timed to the 95-word VO in `SCRIPT.md`: **~980 frames, ~32.7 s at 30 fps, provisional**. All frames get re-timed to the locked WAV (word starts from the spectrogram, not Whisper).

**Camera grammar (brief rule 5, measured on our hits; replaces CLAUDE.md §7 "zero hard cuts" for this reel):** one locked, held opening to 5.1 s, then 5 camera setups joined by 3 hard cuts and continuous motivated moves. `cut_count.py` must find exactly **4 events** (cut f156, flash+cut f408/410, cut f660, flash f757), never more than 2 in any 10 s window, none before f154.

## S01 build notes (frame 1 is the reel; build and gate it first)

- **Pistol (Dickinson's):** a flintlock duelling pistol, right-hand lock, **never mirrored**. Classic silhouette: long octagonal barrel, swan-neck cock, curved grip, little engraving. Real scale, ~0.38-0.40 m long.
- **Fired state on every slow-motion frame:**
  - the cock (hammer) is **forward**, with the flint down;
  - the frizzen is thrown open off the pan;
  - pan smoke is already curling up from the lock.
  A cocked hammer while the ball leaves the muzzle is the classic wrong render.
- **Layout (so the lock faces the camera):**
  - muzzle crown at about (0.70, 0.46) in frame fractions (x from left, y from top);
  - lock, pan and open frizzen at about (0.40, 0.42), facing the lens;
  - grip curving down to about (0.20, 0.56);
  - Dickinson's fingers, white linen cuff and tobacco-brown sleeve leaving the **left** edge (x 0-0.22, y 0.46-0.62). No face.
  - Pistol box about x 0.12-0.76, **≥ 60 % of the width**.
- **Geometry:**
  - 35 mm lens, 36 mm sensor, fit Auto;
  - bore **32° off the lens axis**, muzzle **0.40 m** from the lens, camera 5° below the barrel line;
  - focus 0.40 m at f/11. The pistol and the f1 ball must both be sharp on the 108 px tile.
- **Ball:**
  - Procedural, **13.5 mm**, dull oxidised lead (albedo 0.18-0.25, roughness 0.45-0.6), sprue flat, faint seam, micro dents.
  - **Path:** for f1-120 the ball flies toward the lens along the camera's view ray through screen point **(0.72, 0.50)**, *not* along the bore axis, so on screen it stays on that spot just right of the crown and only grows (width schedule below). Its right edge stays ≤ x 0.84 (clear of the Shorts button column). Only the real-speed streak at f121 leaves the frame lower-right, past the lens. From the locked camera the cheat can't be seen, so **never show S01 from another angle**.
  - **Width schedule:** f1 ~7 % (7 cm out of the crown, a dark disc on the flame tip); f30 ~12 %; f60 ~16 %; f120 ~22 %. Its centre stays at about (0.72, 0.50) until the snap.
- **Time:**
  - One story clock τ(frame) drives the ball and the recoil (pose(frame) code, as in skin tag/scope). The ball and recoil run at ~1200x slow motion, slowing further so the ball never reaches the lens before f121. The 1200x figure is a picture choice and is never captioned.
  - **Flame turbulence, the smoke-ring unfurl and the embers run on their own clock at ~15x τ**, so frame 1 never reads as a still.
- **Flame:**
  - A cone opening right of the muzzle (x 0.70-0.84, y 0.42-0.53), ≤ 8 % of the frame area, total emission ≤ 1.5.
  - It must read in greyscale: a core ≥ 235 luma and an orange edge (#FF8A3D) ≤ 160 luma against the ~205 sky.
  - A 2000 K point light (radius 0.04 m) on the flame lights the back of the ball.
- **Background:**
  - Sky in the top ~70 %: pale blue #BFD6EA to cream #F2E7D2 at the horizon.
  - Tall tulip-poplar trunks, defocused, only at the outer 10 % edges below y 0.6; a soft treeline/mist band from y ≈ 0.72.
  - Nothing sharp behind the hero. Luma 65-73 overall, < 1 % crushed blacks.
- **Light (warm hero, cool background):**
  - Sun at 3400 K, elevation ~12°, behind the pistol (~150° off the camera axis), angle 0.6°, rimming the barrel top, the brass, the ball edge and the cuff.
  - Poly Haven morning HDRI at 0.4-0.5.
  - 7500 K area fill front-left so the lock face never crushes.
  - Ground mist volume: density 0.006, anisotropy 0.6.
- **Sound under f1:** a slowed, low boom rumble (a real recording, pitched down) that is **already running** at f1, with no attack on "This". One heartbeat thump on "heart". The music cuts at f112. The real boom is on f121 and the reversed boom under the rewind. **No thud.**
- **Captions:** sniper typography, single words, fixed at y = 1330 px. No stat pop in S01.

## Shot table

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| S01 | 1-155 | Threat, calm (slow-shot) | 35 (f/11, focus 0.40 m) | **Locked-off.** Dickinson's pistol fires in extreme slow motion at the lens (S01 notes). "first": time snaps to real speed. "Twenty-four": the same camera **rewinds** the shot and the pistol tips down out of frame. | Linear 1.5 % push f1-118. Ball 7 % → 12 % (f30) → 22 % (f120). Snap 1x over f121-124. Kick ≤ 6° with 2 f overshoot (f121-130). Hold f125-130. Rewind f131-150 (smoke inhales, ball streaks back in, frizzen closes, cock returns). Pistol tips down to vertical and out of the bottom edge f140-152. | No shake. Embers hang; the smoke vortex ring opens around the ball f70-102. Ball crosses the flame core on "heart". f121: boom, the ball streaks out lower-right in 1 frame (leading shutter), smoke bloom **≤ 35 % of the frame**, sky visible through it. **No thud, no dip.** Reversed boom f131-150. |
| S02 | 156-262 | Ground truth (rule 1) | 24 → 35 (eased) | **CUT on "feet" (never before f154).** Boot-level low wide down the 24 ft line: your boot and hanging pistol in the foreground, Dickinson at the far peg with his pistol pointed straight down, tall poplar trunks, bright sky. Then crane up 0.7 m and pan left 35° to Overton beside you; dolly to a medium as he raises his pistol at the lens. | Ease-out push 0.3 m f156-175. Your pistol twitches up 2 cm on "before" (f180). Bezier crane and pan f175-215. Overton's eyes snap to your pistol (f200, 8 f hold); his pistol rises f215-235 and settles on the lens on "down" (f257) with a 2 f overshoot. | Yellow 3D bracket from your boot to his peg draws in ≤ 12 f (f156-168) and fades by f200; **24 FT** in the top slot f156-200. Hammer click f235. 1.5 % push-kick f257. Yellow **RULE 1** f257-290. Soft whoosh from the camera path. |
| S03 | 263-409 | The race (rule 2), hunter's eye | 35 → 85 (eased f330-372) | Same camera, no cut. Overton lowers his gun and turns to the field; an **eased 1.0 s swing** (not a whip) lands on a low 3/4 view down the line from beside your right hip: your hanging pistol soft in the foreground, Overton 3 m off the line, Dickinson at the far peg. Then push-in plus zoom onto Dickinson (≥ 45 % of frame height). | Swing f268-298 (ease in-out, ≤ 8°/frame). Overton's hand rises on "fire" (f296); **no shout here**. Dickinson's fingers flex on "whenever" (f316). Push and zoom f330-372, 10 f hold. His arm snaps up f401-406. | Yellow **RULE 2** + white **WHENEVER YOU LIKE** f316-352. His eyes lift on "expert" (f372); pale-blue swing arrow from his lowered muzzle up to the lens (f372-392), dissolving as his arm follows it. "Fire." is Overton's shout, off-frame. Music cut f399. **Muzzle flash f408** (leading shutter). Real shot SFX. |
| S04 | 410-519 | Surgeon (cutaway window), then stoic | 50 → 35 | **CUT on impact (f410, 2 f after the flash = one detector event).** Side profile of your chest from your left at chest height, coat, arm and sky in frame. A round cutaway window irises open at the hit point. Then pull **straight back** (no path through the body), crane down to a low-angle medium-full of you from behind-left. | Impact jolt 3 cm f410-416 (2 f overshoot). Iris open f418-430. Slow push 3 % f430-482. Iris shut f486-498 while pulling back. Ease-out pull and crane f486-514. Breathing hold f514-519. | **Dust puff** off the coat breast f410 (the hit FX, never the flash). Inside the window, slow motion: the ball through coat and shirt; a white rib crack line + chip on "cracks" (f435, 1 % micro-kick, snap SFX); the ball stops against the ribs and breastbone with a **visible gap of tissue** to the heart, outside the pericardium. The heart pounds once on "heart" (f482). Loose coat gap visible, never outlined. "fall" (f514): left arm presses across the chest; coat settles 2-4 f later. |
| S05 | 520-659 | Twist (rule 2 payoff) | 35 → 85 (eased over ≥ 15 f inside the orbit) | Same camera, no cut. **Eased orbit** round your back, motivated by your head turn, to an over-the-shoulder (your right shoulder, face hidden) on Dickinson 7.3 m away. | Orbit f520-556 (1.2 s, ease in-out). 12 f hold. Your pistol rises slowly into the soft foreground f600-655 (ease in-out). | Dickinson recoils a pace (f530-548). **Overton** steps in with his hand on his own pistol and Dickinson steps back to the peg (f548-575). Catlett soft in the background with a doctor's bag. **Peach outline** draws on Dickinson's empty, smoking pistol on "mistake" (f577-610). **RULE 2 / WHENEVER YOU LIKE** returns on "whenever" (f619), identical to S03. |
| S06 | 660-785 | Mechanic, then verdict | 100 macro (f/4) → 85 | **CUT on "Your".** Side-on macro from your right (right-hand lock facing the camera): finger, trigger, lock plate below the cock, and the barrel to the clean muzzle. The frame top crops the cock's start position. After the click, a continuous **pull back and rise along the barrel** (spherical path, never through the hand) to a tight over-the-shoulder, your muzzle soft in the foreground, Dickinson at his peg. | Locked with 1 % breathing drift f660-736. Finger squeezes on "doesn't" (f680-686). The thumb enters from above and drags the cock into frame f705-736; it locks on "back" (f736). Pull back f738-755 (ease in-out). Recoil 4 f on "kill" (f757-761, ≤ 6°) + settle. | Failed pull: **no spark, no flash, no smoke, 8 f of total silence** (f683-691) + a cloth creak. Hard click at full cock (f736). **Your muzzle flash f757** (the same flash FX object as Dickinson's). Dickinson reels; his friends catch him and seat him, soft, behind the smoke, no wound (f758-775). The smoke blooms right and fills the frame f765-785 (a wipe, ramped over ≥ 15 f). |
| S07 | 786-869 | Time (39 years) | 50 | Same camera, no cut. A motivated fly-through out of the smoke into the chest window, three-quarter front-left; coat rim and sky around it. | Ease-out arrival f786-810. Slow push 2 % to f869. | The heart beats steadily (~70 bpm) **beside** the ball, with a gap. Yellow counter **1806 → 1845** runs f805-837 and **lands on 39 YEARS on the onset of "thirty-nine"** (f837), holds to f865. The sky beyond the window rim time-lapses (minimum luma 80, no night, no shadow edge faster than 6 f). Your temple hair at the frame top turns white (no face). |
| S08 | 870-929 | Reveal | 50 | Same camera, no cut. Pull straight back out of the window through the coat into macro wool; the wool hatch **crossfades (≥ 8 f)** into the engraving hatch of the portrait's coat; pull back to reveal the engraved face. | Ease in-out f870-925. Crossfade f880-890. Face lands on "Jackson" (f891), 8 f hold f891-899. | Paper grain. No outline (the face is the payoff). Music lift, but **no triumphant sting**. Lens, DoF and exposure ramps over 8-15 f (no hidden cut). |
| S09 | 930-980 | Loop | 50 → 35 (eased f930-972) | Same camera, no cut. Pull back to a stylised one-sided $20 note held in your hand (bare modern wrist) against the S01 sky, ~0.35 m from the lens. It ends on the **exact S01 f1 camera transform** (`CAM_RIG_MASTER`, 35 mm). | Ease-out pull. Final 6 f (f975-980) locked and identical to S01 f1. | The lead ball is pressed into the portrait's **left breast (viewer's right of centre)**, at the S01 f1 ball spot ±2 %. If that fights readability, readability wins (up to 5 % off; the loop is polish). At least the two left "20" corners read on "bill" (f962). Music lands its last note on "bill". **End f980, ≤ 0.3 s after "bill"; no tail.** |

## Gates for this table (in order; details in `HANDOFF.md`)
1. **Gate A, frame-1 still:** full res + a 108 × 192 tile + greyscale.
   - Pistol ≥ 60 % of the width; ball ≥ 6 % of the width and ≥ 25 luma off its background (`scrpos.py`).
   - Fired lock state correct; right-hand lock, not mirrored.
2. **Gate B, hook blocking f1-200:**
   - `hook_motion.py`: first-2-s average ≤ 8 (target 3-7.5);
   - `cut_count.py`: first cut at ≥ 5.1 s and nothing before it (the snap and the rewind must be 0 events);
   - a 120-frame contact sheet.
3. **Gate C, Hero frame:** the window at f482 (ball beside the heart, the gap visible).
4. **Gate D, full blocking:**
   - `cut_count.py` = the 4 planned events, max 2 per 10 s window;
   - `path_check.py` (no pass through characters or trees);
   - FX readability: the dust, arrow, outline, flash and counter in the safe zone and ≥ 25 luma off the background on their words.
5. **Gate 2 preview** with graphics, captions and a temp sound bed, then the 15-agent review panel.

*Approved 2026-12-22. Animation starts once the owner has picked the voice takes; the gates in `HANDOFF.md` still apply.*
