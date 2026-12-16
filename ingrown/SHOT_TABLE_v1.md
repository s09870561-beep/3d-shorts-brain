# Ingrown hair: SHOT TABLE v1 (2026-12-16, awaiting "Approved")

Audio `ingrown_vo_LOCKED.wav`, frame 1 = `AUDIO_SYNC`, 925 frames, 30.83 s, 30 fps, 1080x1920. Frames come from `ingrown_timestamps.json`.
One travelling camera in a giant skin world under a bright sky. No visible cuts; two joins hidden behind things that pass the lens. Order of events follows Zack Ewfnd2Fvi3c; camera, cause, stab and ending are ours.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| S01 The cut | 1-48 | "Too close." Hair-height on the skin, razor wall already rushing in at f1 | 28 | Low track with the blade, left to right | Full speed at f1, blade hits the hero hair **f15**, razor gone by f46 | Hair top flies past the lens f15-24. 3-frame shake f15, foam flecks |
| S02 The spear | 49-109 | "Look at that point." Bald strip, one slanted stump | 28 to 70 | Fast push to the cut end, small orbit | Lands **f83**, hold to f109 | Light slides up the slanted tip, gleam on **f91** |
| S03 Straight out | 110-163 | "All normal." Field of stubble, sky on top | 35 | Pull back and rise | Ease out by f133, slow drift | Stubble pops up in a wave from **f133**, full by f150 |
| S04 Bends over | 164-219 | "Except this one." Curly hero hair against the sky | 50 | Arc round it as it grows | Arc follows the bend, near stop at f214-219 (breath) | Hair arcs over **f196-210**, point now aimed at the skin |
| S05 The stab | 220-280 | "Ouch." Tip and skin, then the world opens | 50 to 40 | Dive beside the tip, camera sinks through the surface line | 4 frames of anticipation f220-224, **stab f225**, settle by f272 | Skin dents, gives way, 4-frame shake. Front half slides away f243-264, cut face lit on **f258** |
| S06 Under attack | 281-338 | "It's an invader." Inside view, buried tip centred, skin line and sky above | 40 to 50 | Slow push | Continuous, slows at f325 | Pale defence cells rush in from **f294**, pack round the tip by f314 |
| S07 Swell, red, trap | 339-438 | "Now it's stuck." Same cut face, bump growing | 50 to 35 | Crane up and back so the bump rises into the sky | One change per verb, short rest after each | Bulge **f349-362**, red spreads **f381**, skin closes over the hair **f401-412** |
| S08 The name | 439-492 | "There it is." Full cutaway: root, follicle, looped hair, red bump | 35 | Slow arc about 12 deg | Widest view on **f459**, hold with drift | Peach outline traces the hair f459-486 |
| S09 Rip | 493-568 | "Do it." Giant tweezers from the top | 40 to 50 | Small push, then follows the hair up | Grip by f498, tent f499-501, **rip f502**, out of frame f516. Calm f539-568 | 4-frame shake, skin springs flat with one overshoot. From outside it looks fixed |
| S10 It snapped | 569-687 | "You missed a bit." Down the empty hole to the broken end | 50 to 28 to 60 | Dive into the hole (**hidden join 1:** dark rim passes the lens f572-578), then push | Broken end seen **f582**, centred f605, hold f626-640 | Cells return f626. Red comes back in three pulses **f646, f657, f669**, bump rises again |
| S11 The needle | 688-786 | "Gently." A neighbouring ingrown hair, fresh bump, sky | 40 to 70 | Glide sideways along the cut face (**hidden join 2:** a stubble trunk wipes the lens f692-698), then slow push | Needle enters **f712**, under the loop f740, near still f750-768 | Needle lifts f740-766. **Tip springs free f769**, wobbles to rest by f784 |
| S12 Grows out | 787-888 | "Let it be." Razor lying still far off on the skin, hair rising in front | 50 to 35 | Slow pull back and rise to the open field | Continuous ease, hold f868-888 | Red drains f799-835, bump flattens, hair straightens **f849-868** and stands with the others. Sun sweeps once |
| S13 Again | 889-925 | "Oh no." Razor stirs, then charges | 35 to 28 | Drop to hair height | Slow start f889, full speed by f908, **f925 camera = f1** | Razor lifts f889, sweeps on **f900**, low rumble into the loop |

## Where it beats his
- Something changes about every second in the first 9 s; his first surprise is at 4.7 s, ours at 0.5 s (cut), 3.0 s (spear) and 7.5 s (stab).
- The skin opens **because** the hair stabs it.
- His 5 s of slow spiral becomes cells, swelling, redness, closing over.
- No card flip. The hair ends up straight. The last frame feeds the first.

## Assets
| Need | Plan |
|---|---|
| Razor | Download (BlenderKit or Sketchfab), original look, no brand marks |
| Tweezers, skin block, lights, camera rig | Reuse from the skin tag reel, skin retextured |
| Needle | Simple steel needle, built |
| Hero hair, stubble, follicle and root | Custom animated curves and cutaway geometry, built |
| Defence cells | Reuse the germ swarm code, new pale rounded cells |

## Look
- Bright cyan to blue sky, warm skin, mean brightness 0.5-0.6, skin or sky in every frame.
- Cut face in clear layers: cream surface line, pink dermis, yellow fat at the bottom. His is empty fibre.
- Captions: 1-4 words, white with dark edge, hard swap, kept off the hair tip.
- No gore: at most a pinprick of red at the rip.

## Hero frames to approve before the full build
1. **f225:** the stab, skin dented, sky behind.
2. **f459:** full cutaway with root, looped hair and red bump.

## Risks
- S05 carries the reel: stab, opening and sinking camera in 45 frames. I will test it first as a rough preview.
- S09 is fast: tweezers must enter during the pause before "So" (f483-493).
- Needle near skin can look medical. Kept large, clean and slow.

Reply 'Approved' to build this in Blender via MCP, or tell me which shots to adjust.
