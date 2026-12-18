# Bee stinger: SHOT TABLE v1 (2026-12-17, user handed over all choices the same day: "its all up to you")

Timed to the locked voice `beesting_vo_LOCKED.wav` (take A): frame 1 = `AUDIO_SYNC`, 1100 frames, 36.67 s, 30 fps, 1080x1920. Word frames from forced alignment (`vo_takes/master_A/A_refined.json`), first 6 s checked on a spectrogram, good to 1-2 frames.
One travelling camera, no visible cuts. Joins are hidden behind things that pass the lens.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| S01 The sting | 1-75 | "Too late." Bee huge on a forearm, blue sky, abdomen already driving down at f1 | 35 to 60 | Profile at f1, orbit about 50 deg behind her as she strains, then push to what she leaves behind | Moving at f1. Bee strains f13-37, lands on the stinger **f49**, hold to f75 | **Sting f5:** skin dents, 3-frame shake. Yellow **"20"** pops f13. **Tears free f41**, stinger wobbles, sac throbs. No gore |
| S02 Still working | 76-163 | "She's gone. It isn't." Bee shrinks into the sky, stinger large in front | 60 to 85 | Rack focus from bee to sac, slow push | Focus lands **f115**, near still f142-163 | **Clock starts f77.** Sac pumps on its own, strong beats f132, f142, f152 |
| S03 Own muscles, own nerves | 164-287 | "It's a machine." Round the torn-off stinger, amber and half see-through | 85 to 60 | Orbit about 100 deg | Slows on each noun, holds f261-287 | Muscles flex and light up **f208**. Nerve bundle sparks blue-white **f261**, sparks run down to the muscles. Peach outline f261-283 |
| S04 Two blades | 288-403 | "Look what it's doing." Down the shaft, skin opens into a bright cutaway, sky still on top | 60 to 35 to 70 | Crane down past the surface line, push to the tip | Cutaway open by **f298**, close on the barbs f322, hold f384-403 | Blades saw in turn **f322, f329, f338, f347, f356**. Barbs catch, skin fibres stretch. Breaks into the next layer **f362**, 2-frame jolt |
| S05 The pump | 404-481 | "And there it goes." Up inside the shaft, then back out at the tip | 40 to 28 | Ride a gold drop down the channel | Ride f410-447, burst out **f458**, hold | Two pistons pass each other **f419, f436, f448**. Gold venom blooms at the tip, tissue flushes red |
| S06 Bananas | 482-544 | "Wait, what?" Up into the sunlight, soft yellow scent rising off the stinger | 28 to 50 | Fast rise out of the skin (**join 1:** skin surface wipes the lens f484-490), then drift up with the scent | Ease out on f513 | Scent curls into a **banana shape f520-540**, then blows apart |
| S07 Sting here | 545-619 | "Oh no." Follow the scent to three bees over flowers | 50 to 24 | Fly along the scent, then swing round behind the bees to look back at the arm | Bees turn as one **f556**, look-back lands f591 | Bees dive f574. Red spot on the arm glows like a target **f599** |
| S08 Scrape it | 620-735 | "You know this one." Stinger beside a giant plain card, then fingertips | 50 to 35 | Race the bees down to the skin, slow track with the card | Arrives f640, hold f703-735 | Card slides in **f657**, fumbles, misses. **Clock hits 0 on "credit" f677**, sac is nearly flat. Fingers stop short on **"never" f703** |
| S09 Seventy stings | 736-831 | "He did what?" Inside of a forearm on a lab bench, numbered marks | 35 to 28 | **Join 2:** card wipes the lens f736-742. Rise along the arm | Keeps pulling wider to f811, dead still f811-831 (breath) | Bee held by the wings touches down f748. Red bumps pop in rows **f770-810**, yellow counter runs to **70** |
| S10 No difference | 832-910 | "Huh." Two arms side by side: card on one, fingers on the other | 50 | Locked, then a short push on "Only" | Locked f832-870, push f871-893 | Both bumps grow to the same size **f850**. Then they reset: out fast stays small, out late grows big **f878** |
| S11 Get it out | 911-980 | "Go!" Back at our stinger | 50 to 70 | Whip down to the arm (**join 3:** whip blur f905-913), then follow the pull up | Grab f943, out **f962**, hold in the sky to f980 | Card flicked away, spinning past the lens **f929**. Skin tents, pops free f962, 3-frame shake. Blades still twitching |
| S12 Or wait | 981-1100 | "This is what waiting looks like." Rewind: the stinger is back in the skin | 70 to 35 | Slow push to the sac, then drop back to the f1 view | Rewind f981-996, hold f1047-1066, **f1100 camera = f1** | Clock spins 20 to 0 by f1020. Sac collapses flat **f1047**. Red bump rises **f1067**. A bee's shadow crosses f1070, second bee covers the old stinger f1086, abdomen drops f1096, loops into the sting |

## Assets
| Need | Plan |
|---|---|
| Bee | Download "The Honeybee" by Kenny.Maguire.Studio (Sketchfab e94eda08f2714a49a486af714adabce0, CC Attribution, 74k faces, realistic fur). Not known to be rigged; add a simple rig for wings, legs and abdomen |
| Forearm and hand | CC0 Blender Studio body, as in Splinter and Skin tag. The Splinter hand rig file is not on this PC; rebuild it from `splinter/scripts/make_hand2.py` |
| Cutaway skin | Reuse the Skin tag and Ingrown skin layers, vessels and nerves |
| Stinger, blades, pistons, sac | Built by hand: no model found, and it has to open, move and drain |
| Card, flowers, lab bench | Download. Card plain, no brand |

## Look
- Bright blue sky, warm skin, amber stinger, gold venom. Sky or skin in every frame, mean brightness 0.5-0.6.
- Clock: bold yellow number near the top of the safe area, away from the captions, red from 5 down.
- Fur and wings catch a cool rim light. Wings use real sub-frame blur.
- No gore: a clean tear, a pinprick of red at most.

## Accuracy notes
- The stinger is about 2 mm long and drawn far larger than life. The stroke rate is slowed so the turn-taking can be read.
- The banana shape, sparks and target glow are story devices.
- The clock starts 2.4 s after the sting so that it ends on "credit card".

## Hero frames to approve before the full build
1. **f36:** bee straining, skin pulled up, sky behind.
2. **f362:** cutaway with both barbed blades, stinger and sac above the skin line.

## Risks
- S01 carries the reel: sting, strain, tear and reveal in 75 frames. It gets a moving test first.
- S09 to S10 change place twice in 5 s. If it feels rushed, both stay on the same bench.
- S12 must read as "what if you wait", not as a second stinger. The clock rewinding carries that.

Status: hero frames f1, f36, f362 rendered at full size in `stills/hero_v1/`.
