# Study: "Blown Veins (explained)" (Zack D. Films, J9t9XfHG1lc)

139.0 M views, 4.44 M likes. Uploaded 2024-02-28, read 2026-12-09.
1296x2304, 29.97 fps, 889 frames, 29.7 s. Every frame is in `frames30/` (file f_0001 = frame 0).
How it was checked: metrics and camera motion on every frame, by eye every 6th frame (`big/`), and every 5-10 frames at the key moments (`detail/`). Words and timings come from YouTube's word-timed subtitles (Whisper hung on a model check). Sound was read from levels and `detail/spectrogram.png`, not by ear.

## Script (72 words, 2.5 words/s, 3 sentences)
| Time | Line | Picture | Job |
|---|---|---|---|
| 0.2 | When a doctor gives you a shot, they can sometimes accidentally push the needle all the way through your vein, | Push into the elbow cutaway, needle slides across the vein (4.6-6.2) | Relatable fear |
| 7.4 | which ends up puncturing both sides. | Needle sits in the vein | Problem |
| 10.4 | Once the needle is removed, it leaves two holes in the vein. | Needle slides out about f290, two dark dots | Damage |
| 14.4 | And before the body can thicken the blood and seal these holes, it bleeds into the surrounding tissues. | Dark red blob grows over the vein (f420-480), then freezes | Mechanism |
| 22.0 | This leaked blood forms a dark tender area under the skin, creating bruises and splotchy areas. | Pull out, oval cutaway shrinks shut, red bruise on the skin, syringe slides back in | Payoff and loop |

## Frame map
| Frames | Time | What happens |
|---|---|---|
| 0-15 | 0.0-0.5 | Forearm on a blue backdrop, syringe across the wrist, bruise near the elbow. The oval cutaway already starts to open. |
| 15-65 | 0.5-2.2 | Fast push (about +65 % zoom) into the cutaway. The only big move in the first 19 s. |
| 65-105 | 2.2-3.5 | Settles on a close-up: blue vein, red artery, green blobs (nerves or lymph, unlabelled). |
| 105-290 | 3.5-9.7 | Slow creep in. Needle tip enters f150 and runs through the vein by f180, then holds for about 3.5 s. |
| 290-300 | 9.7-10.0 | Needle pulls out: one dark hole on top, a second one on the lower edge. |
| 300-420 | 10-14 | Near still. Holes widen slightly. |
| 420-480 | 14-16 | A dark red gummy blob swells over the holes and merges into one lump. |
| 480-580 | 16-19.3 | About 3.5 s with no change: the blob just sits there. |
| 580-690 | 19.3-23 | Slow roll and pull back to the wider anatomy. The blob never spreads into the tissue. |
| 690-735 | 23-24.5 | Fast pull out (about -31 % zoom). The oval cutaway shrinks shut over the skin. |
| 735-765 | 24.5-25.5 | Red bruise on the inner elbow. |
| 765-800 | 25.5-26.7 | Syringe slides back in from the bottom right to the wrist. |
| 840-888 | 28-29.7 | Camera rolls back into the frame 0 pose. Seamless loop: f888 vs f0 mean difference is 4.9 of 255. |

## Numbers
- 0 hard cuts. One continuous camera. Moving frames: 26 % above a low threshold, 14 % above a clear one. 3.5-19 s is almost static.
- Mean luma 0.53, about 0 % crushed or clipped, saturation 0.60. Flat cyan backdrop, plastic blue/red/green tubes.
- Captions: 1-3 words, white bold with a soft dark shadow, about 78 % height, hard swap.
- Sound: -12.0 LUFS, LRA 2.0 LU, **true peak +1.4 dBTP (clips)**, mono (side -63 dB). A loud steady music bed sits under the voice (gaps only fall to -13 to -19 dB) with a held tone near 900 Hz. The bed drops below -40 dB for a few frames at 0.0, 1.9, 7.4 and 14.5 s, which look like music-edit seams. No clear sound effects: the needle, puncture and bleed are silent.

## Why it works
- A universal fear (needles) plus a mystery almost everyone has lived ("why did I bruise after a blood test?").
- One continuous take from skin to vein and back to skin. The cutaway opening and closing is the transition.
- Action lands on the word: needle on "the needle", holes on "two holes", bruise on "dark tender area".
- A perfect loop: the last frame is the first frame.
- Bright, simple colour coding (blue = vein, red = artery) reads with the sound off.

## Weak points (our openings)
1. **Wrong procedure.** Most "shots" go into muscle, not a vein. Blown veins happen in blood draws and IV lines. The opener is factually soft.
2. **Wrong place.** The needle crosses the wrist and isn't even inside the arm (it floats in front of it), while the vein damage and bruise are at the elbow.
3. **The bleed is a frozen gummy blob** that sits on the vein. It never flows, never spreads "into the surrounding tissues", and never darkens.
4. **The clotting race is missing.** "Before the body can thicken the blood and seal these holes" is the most dramatic idea in the script, and nothing is shown: no platelets, no clot, no race.
5. **About 15 s of near-still camera** (3.5-19 s) with small, slow action.
6. **The bruise is pink-red**, while the line says "dark". The bruise colour cycle (red, purple, green, yellow) is never used.
7. **Toy anatomy:** glossy pool-noodle tubes, unlabelled green blobs, no blood visible inside the vein, an oval hole with a cardboard-like fat edge.
8. **No twist and no takeaway.** It ends on "splotchy areas". The useful tip is missing: press firmly with the arm straight, and don't bend the elbow over the cotton.
9. **Sound:** clipped master, mono, silent needle, puncture and bleed, music dropouts. Weak words: "splotchy areas", "ends up".

## How to beat it (for our version)
- **Script:** a correct, concrete hook (blood draw, not "a shot"). Show the race between the leak and the clot as the core drama. Add a "not a mistake" twist (bending the arm to hold the cotton re-opens the hole), and finish on the bruise rainbow as the visual payoff. Keep the loop.
- **Animation:** real flow inside a semi-transparent vein, with red cells streaming. A puncture with tissue give and recoil. Blood that seeps out between muscle fibres as a soft volume. Platelets that tumble in and stick, with a fibrin mesh weaving shut. The skin darkening from within as the camera pulls out.
- **Sound:** real recordings only: latex snap, alcohol-swab wipe, needle pop as a sharp transient, a low heartbeat pulse that drives the leak, a wet squeeze, a clot "zip". Stereo bed, music ducked under the voice, master at -14 to -15.5 LUFS with true peak at or below -1 dBTP.
