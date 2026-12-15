# Veins v3: animation director's pass (2026-12-09)

Starting point: `preview/veins_PREVIEW_world_v2_540x960.mp4` (approved SHOT_TABLE_v2, locked hero, locked VO).
Code: `scripts/world/v3.py` patches the v2 build at load time. The v2 scripts are untouched, so the approved preview can still be rebuilt.

## What read as amateur in v2, and the fix

| Where | Problem in v2 | v3 fix |
|---|---|---|
| S03 186-222 | The camera dived onto the tourniquet until it filled the frame, then slid over empty skin (two frames with nothing to read) | The band and the elbow are in one frame (TQ2). The camera tracks the pressure ring down the bulging vein (GLIDE2) and arrives centred on the window as it irises open |
| Window, every visit | The glass vein ended in a glowing blue "capsule" where it met the window wall | The vein darkens into shadowed tissue as it enters the wall (shader fade on the ellipse coordinate, 0.56-0.74) |
| S03-S05 leak | The floor pool was one smooth glossy ellipsoid (a red jelly bean), and the front-hole bead was a balloon | The pool is an irregular thin spill of eight lobes. The bead is a flat film hugging the vein. The blood is less plastic (coat 0.25) |
| S07 cotton | A 1.7 cm glossy pearl, too small to read at arm distance | Cotton is 2.2 cm, matte and fibrous (sheen, SSS, wave-bump fibres), and has its own close-up as it is placed (COTC) |
| S07 glove | The hand came in from behind the camera, with its sleeve filling the lens | The thumb sets the cotton down from above (HX_S07) and the hand arcs in and out |
| S07 fold | Seen from behind the elbow it read as a blob of skin; the bend was unreadable | Seen side-on (SIDE, then SIDE2): the forearm swings up like a hinge. Wrist and fingers lag the forearm by 3 frames (follow-through) |
| S09 press | A splayed "claw" hovering above the arm | A real press grip: the thumb is on the cotton and the fingers wrap the near side of the forearm (HX_S09), with per-finger curl, an anticipation lift and an overshoot |
| S11 bruise | A small, faint dot on a wide arm shot | The bruise is twice the size and stronger, and is framed close (BRZ) with four step-pushes |
| S12 skin to egg | The flat pale-mint frames ran for about 1 s | A match dissolve (post): the green bruise skin pushing in, luma-keyed into the robin egg pulling out |
| S12 loop | A navy noise card with a dark-red iris ring | The hero egg cracks open: an iris composited from the egg's screen position, with a chalky shell lip and depth shading, lands on frame 1 |
| Holds | Dead lock-offs | Slow creep on every hold (2-4 % dolly) plus a loop-safe handheld drift (zero on frame 1 and the tail) |
| Hook | Static hand | The patient's fingers tense while the needle goes in, then relax |
| Motion | No motion blur | True sub-frame motion blur: 2-8 moments per frame on 578 frames (from measured screen motion), merged in linear light |

## Sound (`audio/mix_v3.py`)
- **Sources.** Story SFX from ElevenLabs (`audio/sfx_el`, prompts in `gen_sfx_v3.py`); CC0 Freesound from the splinter library; Mixkit clock tick and whooshes. Music is leberch "Mystery" 626023 (Pixabay licence), time-stretched 2.9 % to exactly 15 bars and started on a downbeat, so the loop is seamless.
- **Whooshes.** One on every camera move, placed automatically from the measured camera speed (`render_v3/plan.json`): peak aligned, length-fitted, level by speed, and 4 dB down under speech.
- **POV.** Inside the arm, the music is low-passed and a low blood-flow bed comes in. Outside, it is full band.
- **Story beats.**
  - A sub hit, with a phone-speaker harmonic layer, on frame 1, "through", "race", "shut" and "tears".
  - The two-minute clock runs from "two" to "tears", gets faster on "race", and stops dead on "tears".
  - Near-silence on the false win (500-518). The chime on the press. Four notes rising an octave down (C, D, E, G) on the colours.
  - The robin song, then the egg crack and a swell into the loop.
- **Master.** -14.5 LUFS, true peak -1.6 dBTP, split-band ducking. Median speech-band SNR is 19.6 dB.

## Pipeline
`plan_v3.py`, then `run_v3.py` (resumable, detached), then `assemble_v3.sh` (`post_v3.py` composites, `captions_v3.py`, encode).
Animatic: `_temp/anim_v3/veins_ANIMATIC_v3.mp4`.

## Added shot (approved 2026-12-09): inside the crook on "over the cotton"
- 576-600 side view: the elbow bends over the cotton (SIDE -> SIDE2).
- 601-606 dive: the camera pushes through the crease skin into the window (PINCH pose, el 45, dist .022, lens 40). The window opens at 603.6-606 so no vessel stub shows before the skin is passed. This move gets the full 8-moment motion blur.
- 607-613.5 pinch: `pinch_amt` squeezes the vein (.55 from the bend plus .6 on the slam, small rebound). `clot_pinch` crushes the platelet plug and fibrin with the same deformation. Shake hit at 613 on "Cotton".
- 633-652 release, then a glide to MACRO for "straighten it later / the seal tears".
- Sound: muffled whoosh_in dive (604), wet entry plus a sub thump (606), skin strain (607), squelch (610), slam hit (613.5). All are low-passed under 2.4 kHz because the voice is speaking. The inside-flow bed and the music low-pass now run 605-746. The old 660 iris and 669 dive cues were removed. Phone WER is 0.9%, the same as the dry voice.
