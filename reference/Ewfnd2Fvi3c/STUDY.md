# Zack D. Films: "What Is An Ingrown Hair?" (Ewfnd2Fvi3c)

81.4 M views, 2.5 M likes, uploaded 2024-01-24. 26.2 s, 1080x1920, native 30 fps, 787 frames. All frames read on 2026-12-16.
Files: `frames30/`, `sheets/` (every frame), `big/` (every 6th), `detail/` (a-k action strips, spectrogram), `analysis.csv`, `motion.csv`, `words.txt` (forced alignment), `comments_top.txt`. Frames, video and audio are only on the PC that pulled them.
Frame numbers start at f0. Time = frame / 29.97.

## Script (75 words, 2.9 words/s)
> When you shave a hair, you expect it to grow back normally, but occasionally, as the hair grows, it will actually curl back into the skin. This leads to what's known as an ingrown hair. Now most people think you're just supposed to pluck these out, but that will actually just irritate the area more. If possible, you should guide the tip of the hair in the right direction so it continues to grow correctly.

Shape: normal expectation, "but" (4.0 s), name it (12 s), common mistake (13 s), "but" (16.5 s), right way (19.9 s). No pause in the voice is longer than 0.38 s.

## Beat map
| Time | Frames | Picture | VO |
|---|---|---|---|
| 0.0-2.4 | 0-72 | Giant razor **already in frame 0**, sweeps left to right and leaves a bald strip. Only action that crosses the whole frame | "When you shave a hair, you expect it" |
| 2.5-3.8 | 75-115 | Camera tracks right and pushes in. Stubble pops back up, about f85-f108 | "to grow back normally" |
| 3.9-4.7 | 116-140 | Almost still. A breath before the surprise | "but occasionally," |
| **4.7** | **140-141** | **Mesh swap in one frame:** a glowing seam appears across the skin | (end of "occasionally") |
| 4.7-6.8 | 141-205 | Front half slides toward the lens and down, out of frame. Cut face and a dark void are revealed. Void first visible at f164 | "as the hair grows, it will" |
| 6.0-11.8 | 180-354 | One hair on the cut face grows from a dot to a full spiral. Skin bulges over it, red spreads (from f205, full by about f300). Camera pushes in until about f290, then drifts | "actually curl back into the skin... known as" |
| 11.8-14.3 | 354-430 | **Longest rest.** Slow arc: the slab's bottom edge goes from rising right to falling right | "an ingrown hair. Now most people think" |
| 14.4-15.7 | 431-470 | Tweezers drop in from the top, two prongs apart, close round the spiral | "you're just supposed to pluck" |
| **16.0-16.3** | 478-490 | **Pluck.** Skin tents, then springs flat. The hair comes free at about f484, on "out" | "these out," |
| 16.3-17.0 | 490-509 | Tweezers carry the hair out top right | "but that will" |
| 17.0-19.5 | 509-586 | The empty spot **pulses red three times** (peaks f509, f537, f567: one per second). Camera eases back | "actually just irritate the area more." |
| **19.6-20.4** | 587-613 | **3D card flip** on black. Edge-on at f591 (5 frames out), then a long ease to rest. The ingrown hair is back on the other side | "If possible," |
| 19.9-21.4 | 597-642 | Same tweezers, second try | "you should guide" |
| 21.4-23.0 | 643-690 | Tip lifted out of the skin, let go (f660-674), taken again, released as a hook standing in the air | "the tip of the hair in the right direction" |
| 23.1-26.2 | 692-786 | Tweezers leave. Redness drains to zero by f756, bulge flattens, the hair rises slowly. Camera pushes in | "so it continues to grow correctly." |

## Numbers
- **Shots:** 2. One unbroken 19.6 s take, then the flip, then 6.6 s.
- **Captions:** 32 cards, 1-4 words, white bold with a dark edge, at 78 % height, hard swap, about 0.15 s ahead of the word. They stay put during the flip.
- **Look:** mean luma 0.55, saturation 0.38, strongly warm (R 0.75, G 0.50, B 0.45), crushed black 0.8 % (nearly all from the flip).
- **Sound (meters and spectrogram only, not heard):** **-9.0 LUFS, very loud**, LRA 2.1, true peak +0.4 dBFS (clips), almost mono. Razor hiss 0.8-2.7 s. **Biggest low hit of the reel is the skin splitting,** 4.7-5.1 s: 25-90 Hz is about 20 dB above its usual level, and it fills the gap between two words. Smaller low hits near f446 (tweezers), f461 (grip), f599 (flip landing). A quiet tonal pad of single held notes, about 570-880 Hz.

## How it was built
Only four assets: a razor, tweezers, a skin slab, one animated hair.

| Part | Rebuild in Blender |
|---|---|
| **Skin slab** | Displaced plane: large soft lumps plus stretched fine wrinkles. Pale pink to brown-pink, subsurface. Two versions: whole (f0-140) and pre-cut in two along a slightly wavy line (f141 on) |
| **Cut face** | Stretched horizontal fibre texture, no real layers. Bright cream line along the top edge: cheap, and it does most of the reading |
| **Stubble** | About 60 tapered dark grey stumps with bark-like noise. Scale 0 behind the razor, scaled back up with random offsets |
| **Hero hair** | Curve with a bark texture. Animate the bevel end from 0 to 1 along a spiral path; second shape = the hook for the ending |
| **Bulge** | Shape key or proximity displacement over the hair. The fibre lines bend with it, which sells the pressure |
| **Redness** | Radial mask round the hair, mixed into base colour with slight emission. One animated value: grow, three pulses, fade |
| **Light** | Large warm soft key from the upper left, pale sheen on the wrinkles, dark grey gradient backdrop |
| **Lens** | Deep focus while wide, then shallow: background hairs become blobs by f240, hair and cut face stay sharp |
| **Flip** | Done in the edit: first shot turns 0 to 90 degrees in 5 frames, second 90 to 0 in about 20 with ease-out, motion blur on |

Camera keys, read from the picture: high three-quarter view (f0), track right and push (f75-115), hold (f120-160), push and drop towards the cut face (f165-250), slow arc (f290-430), ease back (f430-586), closer again (f640-700), final push (f710-786).

## Why it works
1. **Harmless setup, violent reveal.** Shaving is dull and familiar, then the skin opens at 4.7 s with no warning. Three of the top eleven comments (12 k, 8.2 k, 6.3 k likes) are jokes about the skin splitting.
2. **An everyday tool at monster scale** in frame 0.
3. **The wrong way is shown before the right way,** with the same tool and camera, so the contrast explains itself.
4. **The satisfying act is the forbidden one.** Top comment, 197 k likes: "Hell nah, that hair betrayed me... ain't no way im giving it a second chance". Viewers argue with the advice, which feeds comments.
5. **One colour carries the story:** red grows, pulses, drains.
6. **Short.** 75 words, 26 s.

## Fact check
- Supported: pulling it out makes it worse. AAD: never pluck a hair inside a razor bump.
- Supported: release the tip. Merck/MSD describes freeing it with a **sterile needle or toothpick** after warm compresses, and the patient page says a health professional may do it. Zack shows bare tweezers.
- Missing: **stop shaving there until it heals**, the first advice from both AAD and Merck.
- Wrong picture: the hair grows from its tip with a fixed base and no root. Hair is pushed out from the root. A viewer says so (293 likes).
- Picture and words disagree: he says it curls **back into** the skin, but this hair never leaves it. Both happen in reality (Merck: before leaving the follicle, or after leaving and curving back).

## Weaknesses to beat
1. **No reason.** "Occasionally" skips why: a shaved hair has a sharp tip, and curly hair bends back into the skin.
2. **Dead stretch 9.5-14.3 s.** Nearly 5 s of finished spiral with a slow drift.
3. **Weak mistake.** "Irritate the area more" is only a red glow. Nothing shows what plucking does to the next hair.
4. **The flip breaks the world.** It looks like a slideshow effect, and a thin black strip stays on the left edge until about f612.
5. **No real payoff.** The hair ends as a hook still pointing down at the skin while he says "grow correctly".
6. **How do I find it?** Many comments ask. He never shows the bump from outside.
7. **No loop:** frame 0 is a razor on stubble, the last frame is one hair in close-up.
8. **The cut face is empty:** no root, follicle, fat or vessels.

## Direction for ours (proposal, not approved)
Same backbone: shave, split, curl, wrong way, right way. Changes:
- The razor leaves a visibly **sharp, angled tip** on the hero hair. That is the cause, planted in the first two seconds.
- The hair comes out, bends, and **stabs back in** from above: new action in his dead stretch.
- Real follicle with a root, hair pushed up from below.
- Pluck: it feels solved, then a new hair starts in the same irritated hole. Check this claim before scripting.
- Replace the flip with a move inside the world (tweezers or a hair wiping past the lens).
- Payoff: tip freed with a sterile needle, redness drains, the hair stands straight among the others. Then the **razor returns at the edge of frame**, which closes the loop and lands "leave the razor alone until it heals".

Reusable from the skin tag reel: `macro_set.py` (skin block, cut face, lights), `animlib.py` (camera rig, easing), the travelling wipe, the tweezers, the wet-flesh shader, and the stretch, squelch and whoosh recordings. New: razor, follicle, growing hair.

## Sources
- https://www.aad.org/public/everyday-care/skin-care-basics/hair/razor-bump-remedies
- https://www.merckmanuals.com/professional/dermatologic-disorders/hair-disorders/pseudofolliculitis-barbae
- https://merckmanuals.com/home/skin-disorders/hair-disorders/ingrown-beard-hairs
(Read through search summaries. Open the pages before locking a script.)
