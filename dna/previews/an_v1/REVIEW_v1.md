# DNA preview v1: frame-by-frame review (30 fps, 1129 frames)

Source: `DNA_preview_v1.mp4`. Frames in `frames30/`; numbers from `analysis.csv` + `motion.csv` (`_temp/analyze_ref.py`, `_temp/ref_motion.py`, `_temp/ref_segstats.py`). Contact sheets in `sheets/`. Compared with Zack's c5G_25dhoeU.

## Numbers
| | Ours v1 | Zack |
|---|---|---|
| Mean brightness (luma) | 0.34 | 0.52 |
| Saturation | 0.34 | 0.62 |
| Near-black pixels | 25 % | 9.6 % |
| Frames with camera motion | 69 % | 46 % |

Per shot: lawn 0.30-0.38; cell and vessel 0.52-0.58 (good); **space S09-S11 0.17-0.26 with 48-61 % black**. Space is 16 s, 42 % of the reel.

## Dead moments (measured)
- **Black stretches:** 19.4 s (0.4 s), 21.1 s (0.4 s), 21.9 s (0.6 s), **22.7-26.5 s (3.8 s)**, 28.2-32.3 s (4.1 s), 32.6-34.3 s (1.7 s), 34.3 s (0.6 s).
- **Flat single-colour flashes:**
  - beige skin flash 3.87 s (11 f)
  - red flash 10.57 s (5 f, the whole cover about 8 f)
  - grey flash 16.27 s (10 f)
- **Still camera:** 9.27 s (1.3 s), 15.37 s (0.9 s), 16.47 s (0.8 s), 28.97 s (1.9 s).

## Shot by shot
| Time | Problem | Fix |
|---|---|---|
| 0-1.2 S01 | His face is cut in half at the right edge; the thread crosses the caption | Frame finger + whole face; move caption |
| 2.1-3.8 S03 | 1.7 s still wide shot, man tiny and backlit; "taller than you" not proven | Closer low angle, front light, thread towers over him, small "2 M" tick, slow push |
| 3.87 S04 | 11 frames of flat beige | 3-4 f textured skin whoosh (pores, zoom blur) |
| 6.1-7.0 S04 | "Speck": no visible speck, 0.9 s still | Glowing speck that lands with a flash in the nucleus, push in |
| 7.0-7.6 S05 | 0.6 s nothing happens, man tiny | Start closer; he pulls / flinches on "pull" |
| 7.6-9.3 S05 | Burst is a symmetric cage, man frozen | Randomise lengths and timing, faster orbit, he throws arms out |
| 10.57 S06 | Flat red flash | Fast push "through the skin" with blur instead |
| 11.3-11.9, 12.7 S06 | A giant cell blocks the lens (0.6 s of dark red) | Keep cells off the lens; show "9 of 10 have none": crowd of red cells, 1 in 10 is a white cell with glowing DNA |
| 13.67 S07 | Nucleus "pop" lasts 2 frames, leaves frame | Bigger squash and pop towards camera, 6-8 f, comic bounce |
| 13.7-15.5 S07 | Side-on donut reads as a pale band | 3/4 top view so the donut hole reads; cell smaller in frame |
| 16.27 S08 | Flat grey flash | Pull-back through the tube wall with blur |
| 16.67-18.37 S08 | 1.7 s still; "3,000,000,000,000" sits on the rope | Slow push, number left of the rope |
| 18.8-19.1 S09 | All planets lined up in the blue sky before space | Show bodies only after the stars |
| 19.4, 21.1, 22.7 S09 | After each planet the camera sees its dark side (black crescent) | Light from behind the camera; cut to the next body sooner |
| 19.8-20.6 S09 | Sun is a flat pink ball | Hot yellow-orange glow, corona and bloom |
| 22.7-26.5 S10 | 3.8 s nearly black; the rope looks like a white cone | Rope a little farther from the lens so the helix reads; star streaks for speed; Pluto visible sooner, brighter |
| 28.2-31 S11 | Probe arrives at 31 s; the voice says "New Horizons" at 28.6 s | Probe in frame by 28.7 s |
| 32.3-33.7 S11 | "9.5 YEARS" covers the probe | Move it above the probe |
| 34.3-34.9 S12 | Jump, then planets as black silhouettes | Light for the way down; continuous start |
| 35.0-35.4 S12 | Clouds dirty grey with black holes | White clouds, use them as a white-out |
| 35.4-35.9 S12 | The ground is a dark square, then a tilted wall | Through the white-out, come down 25 m above him looking down, then swoop to the finger |
| Lawn, all | Man is backlit; his face is in shadow | Turn the lawn sun to light his front, add a rim |
| Captions | Several sit on the subject (DNA on the cell, Every/Cell on the burst) | Per-shot caption height away from the subject |

## Priority
1. Space brightness and the 3.8 s black run (S09-S10), plus the probe timing (S11).
2. Hook and "taller than you" (S01-S03): face in frame, front light, no still wide.
3. The three flat flashes, replaced by moving transitions.
4. Vessel: no lens-blocking cells, show "9 in 10 have none", a bigger nucleus pop.
5. S12 descent: white-out, no dark square or tilted ground.
6. Burst variety, man's reactions, speck visibility, caption placement.
