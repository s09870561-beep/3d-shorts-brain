---
name: project-skintag-reel
description: "Skin tag reel (our version of Zack D. Films hdW-XeoDzzA): user wants it close to Zack's story; SCRIPT v1 approved and VO LOCKED 2026-12-16 (N=931); shot table + hero frames APPROVED 2026-12-16; full animation built, half-size preview"
metadata:
  type: project
---

On 2026-12-16 the user chose to stay closer to Zack's story and turned down the neck + blood-sugar angle. Keep his backbone: rip, look inside, rip again from inside, bleeding, infection, doctor freezes it.

**Why:** their call after reading `reference/hdW-XeoDzzA/STUDY.md`.

**How to apply:** script and fact table in `skintag/SCRIPT.md`, v1 approved 2026-12-16. The main goal is reverse engineering Zack's ANIMATION, so the voice should follow his delivery and timing (2.85 words/s, pitch about 182 Hz, sing-song melody, hardly any long pauses, 31.6 s of speech). Never clone his actual voice. The user then said the voice should also match our past reels, so my pick is `skintag/VO_LISTEN/D_MY_PICK_Lawrence.wav` (same audio as the locked file): standard VOICEOVER_RECIPE (Lawrence, hook_s11 at 0.5 spliced onto body_s11 at 0.75). Drew, Alex and an off-recipe Lawrence are in `VO_LISTEN/other_takes/`. 

**VO LOCKED 2026-12-16 (user approved by ear):** `skintag/skintag_vo_LOCKED.wav` (read-only, N=931, 31.03 s, -15.5 LUFS, -1.5 dBTP). Words, 11 beats and 47 cues in `skintag/skintag_timestamps.json`. Rip 1 = f34-36, rip 2 = f482, tag drops = f905. Next: shot table following Zack's camera moves, then the user's "Approved" before Blender.

Alignment on this PC: `_temp/align_venv` (torch 2.5.1 CPU) and `_temp/torch_hub` (1.2 GB model); scripts `skintag/vo_takes/master_A/`. Improve execution (earlier rip, real stalk, real blood, tag actually falls off, loop), not the topic. Do not say the tag has its own nerves: Utah Dermatology calls its core nerveless and no second source was found. Our own camera and wording still apply: [[feedback-original-direction]].

**Blender status 2026-12-16:** the user approved the two hero frames and the shot table. All 14 shots are built. There are no keyframes: every object is posed by `pose(frame)`.
- `skintag/scripts/animlib.py`: smooth curves, camera rig, shake, vapour cards, gloved hand (the CC0 hand scan's face sets give the finger joints; `hand()` curls them and aims the thumb at the index tip).
- `skintag/scripts/arm_anim.py`: f1-121, f672-782, f824-931 (`skintag_arm.blend`). `macro_anim.py`: f110-690, f774-835 (`skintag_macro.blend`).
- `skintag/scripts/render_anim.py`: background render with true sub-frame blur, resumable, one PNG per blur sample. `assemble.py`: linear merge, 4 hidden joins as dissolves, captions, locked voice.
- Full size later: run the same two commands with 100 percent and 32 samples into a new folder.

**Technique worth reusing:** a travelling alpha wipe with a glowing edge turns a whole world into a cutaway in 20 frames. Blood that reads as blood = flattened ellipsoid metaballs in an uneven ring, not tubes. Fixed "spin" quaternion (not `to_track_quat` per frame) keeps a tilted object from twisting.

**Look lessons:** his cyan sky needs the Khronos PBR Neutral view transform (AgX greys it). His f136, not f95, is the last moment before the rip. His arm reads because of a sandy top, a pale pink underside, a white patch plus a dark red patch at the pulled root, and a tilted horizon. Asset ids and licences: `assets/skintag/SOURCES.md`. Models, stills and .blend files are only on the PC that built them (integrated graphics, EEVEE only; full-size still about 8-10 s).

**v2 fix pass (2026-12-16):** the user asked for an expert critique of preview v1, then "do all these fixes first and then start complete quality rendering". All fixes are in the scripts; v1 copies are in `_temp/v1_scripts/` on the PC that built them. Full render goes to `skintag/render_full/` (100 percent, 32 samples).
- Biggest amateur tells were, in order: far too much depth-of-field blur, a lumpy "walnut" tag that differed between scenes, painted (not modelled) wet cells, a thin edge-on tweezer, blood as stuck-together blobs.
- **One tag shape** (`tagpts` in `macro_set.py`) used by both sets. In the giant world a complete closed tag covers the sliced one until the wipe, so there is no seam.
- **Liquid that reads as blood:** two height-field grids rebuilt per frame (sheet on the skin + sheet on the cut face) from 2D distance fields with a smooth minimum. Better and faster than metaballs. Points outside the liquid must be tucked under the skin, or they stand up like a wall.
- **Wet flesh:** brick-like cells displaced in the mesh, random row width, tilt and height, strong clear coat, one long thin extra light.
- **Vessel snap:** open the tissue first (f468-481) so the bare vessel stretches alone, whiten only the spot about to break, then recoil.
- **Fog cards cut hard lines where they cross geometry:** slide the card towards the lens and shrink it by the same factor; the picture is identical and the cut disappears.
- **Frozen object against pale fog** vanishes: make the ice bluer and thin the fog around it.
- **Always run a quarter-size, one-sample pass of every frame before a full render** (`render_anim.py` does this at 25 percent or less). It caught the edge of the skin world showing at f130-143.
- A torso behind the arm was tried and rejected: it hides the tag's silhouette and breaks the loop.
- **Sound:** `skintag/audio/mix_skintag.py` (cue list by frame, CC0 Freesound recordings, `assets/skintag/sfx/sources.json`, music Freesound 868504 fitted to exactly 16 bars so it loops). -14.8 LUFS. Not yet judged by the user's ear. `_temp/fs_search.py` and `_temp/fs_get.py` search Freesound for CC0 and check the licence.
- **Blur samples must follow the fastest thing on screen, not only the hero.** Counting by the tag's speed left hairs, tweezers and the wipe edge as 2-3 separate copies. `count()` / `objpx()` in `render_anim.py` now measure hairs and tweezers as well. `DRY=1` prints old and new sample counts without rendering; `skintag/scripts/ghost.py` measures the spacing on finished frames. A quarter-size pass with one sample per frame cannot show this fault, so test a few fast frames at full size first.
- **Time on the Iris Xe PC:** arm 2.8 h + macro 4.5 h (at the same time), 1.5 h of redone frames, 11 min to assemble.
- **FINAL rendered 2026-12-16:** `skintag/SKINTAG_FINAL_1080x1920.mp4` and `_nocaps.mp4` (931 frames, 31.03 s, -14.9 LUFS, no jumps, loop clean). Sound mix v1 and captions await the user's ear and eye.
