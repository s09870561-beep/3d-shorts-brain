# Blown Vein: shot table v2 (AWAITING APPROVAL, written 2026-12-09)

Replaces v1. Why: the v1 preview (`preview/veins_PREVIEW_inside_v2_540x960.mp4`) did not read like Zack's reel. Measured on every 4th preview frame against every 15th Zack frame:

| | Zack (J9t9XfHG1lc) | Our v1 preview | v2 target |
|---|---|---|---|
| Mean brightness | 0.53 | 0.30 | 0.50-0.58 |
| Near-black pixels | 8 % | 21 % | under 3 % |
| Cyan backdrop share | 34 % | 0 % | 20-35 % of frames with sky |
| Dusty purple share | 1 % | 19 % | under 2 % |
| Do you know where you are? | Always: arm, window, tubes | No: cells in a dark void | Always: arm or window rim in frame |

Voice, script and word frames are unchanged (`veins_vo_LOCKED.wav`, 1076 frames, `veins_timestamps.json`). Numbers in brackets are word-start frames.

## The world (taken from Zack, built better)
- **Studio sky.** A soft cyan gradient backdrop (top `#5EC3E8`, lower `#A9E1F4`) behind everything. Bright, even, high-key light. A warm key from upper left, a cool fill, a white rim on the arm's edge. No dark voids anywhere.
- **A real arm.** The CC0 Human Base Meshes arm with the splinter skin textures, rigged for the elbow fold. It lies diagonally across the frame, as in Zack's opener, with the inner elbow in the middle 60 %. Blue latex tourniquet above the elbow; a real blood-draw needle and holder (not Zack's "shot" syringe across the wrist).
- **The window.** An oval cutaway at the inner elbow that irises open and shut (this is how we go in and out). Its walls are layered cut faces: skin, then dermis, then yellow fat globules, then red muscle. Zack's rim is flat cardboard.
- **Colour-coded 3D anatomy inside.** A saturated **blue vein** (median cubital) that is glass-blue and see-through, so red cells visibly stream inside it (Zack's is a solid pool noodle). A **red artery** deeper down, white tendon, red muscle bundles, a yellow nerve (anatomically right; Zack's unlabelled green blobs go). Albedo stays at or below 0.80; saturation stays high.
- **The leak is real blood.** Dark glossy red that seeps out of the holes and spreads along the fat and between muscle bundles. It never sits as a frozen blob. Platelets are gold, fibrin is cream, and the bruise cycle shows on the skin.
- **Grazing angles.** Every close-up looks along the arm at a low angle, so a strip of cyan sky stays in the top of the frame. That is how Zack stays bright, and it keeps the viewer oriented.

## Camera voices (ours, not Zack's)
- *The arm*: the 35-50 mm three-quarter view of the arm on the sky. Every outside beat returns here.
- *The window*: 65 mm, low and grazing, looking into the window along the vein. The needle crosses the vein in the middle of the frame. Same framing on every visit (S03-S06, S08, S09), so only the holes change.
- *The macro*: 100 mm at the back hole through the glass vein wall, with the window rim soft in the foreground. Only for the clot (S06) and the tear (S08).

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| **S01** "This needle just went straight through your vein." | 1-82 | Wince | 65 | *The window*, already open. Slow push down the needle's line onto the vein | Push 1-46 (ease-out); 3-frame recoil on 49; hold 50-74; 3-frame pull-back (anticipation) 75-82 | Frame 1: the needle is already in the top wall, and red cells stream through the glass-blue vein. The back wall tents (44), and the tip punches out on "through" (49) with a 3-frame jolt. A first red bead squeezes out on "vein" (58). Cyan sky in the top of frame. Needle pop on 49 |
| **S02** "The next two minutes decide how big this bruise gets." | 83-171 | Prophecy | 65 to 40 | Rise and pull out of the window to *the arm*; the window irises shut; forward scrub; rewind snap | Pull 83-104 (fast, motion blur); land 105-108; scrub forward 109-142; hold 143-151; rewind 152-160; hold 161-171 | The window shrinks shut on the skin (95-104). Ticking clock from "two" (93). Skin flushes on "decide" (109); a big dark purple bruise blooms across the elbow on "big" (130) and peaks on "bruise" (143). On "gets" (152), a tape-warble rewind sucks the bruise back in: clean arm, needle in, tourniquet on. No timer on screen |
| **S03** "The tourniquet's still on, so blood forces out the back." | 172-263 | Pressure | 40 to 65 | Slide up the arm past the tourniquet, follow the swollen vein down, and the window irises open: drop into *the window* | Hold 172-186; glide 187-222 (ease in-out); iris and drop 223-234; locked 235-263 | The blue latex band bites tighter on "tourniquet's" (175), and creases ripple. The vein bulges under the skin; a pressure ring runs down it (207-222). Heartbeat on "forces" (224). On "back" (246), blood jets from the back hole into the fat below, then pulses every 22 frames (80 bpm). Thump and wet hiss on each beat |
| **S04** "Needle out, and the front hole leaks too." | 264-333 | Dread doubles | 65 to 50 | *The window* rises and pulls back to show both holes and the needle leaving | Locked 264-280; pull back and rise 281-303; locked 304-333 | The needle withdraws fast on "out" (271): the top wall tugs up for 4 frames and snaps back with overshoot. The front hole gapes (290). On "leaks" (306) it bleeds up into the fat while the back hole bleeds down: blood above and below the blue vein. Withdrawal scrape 266-274 |
| **S05** "It spreads between your muscles. Now it's a race." | 334-421 | Spread, then alarm | 50 to 35, crash to 100 | Crane down past the window wall so the cut face of the muscle shows; crash-push to *the macro* | Crane 334-380 (slow, eased); hold 381-385; 3-frame pull-back 386-388; crash-push 389-399; 2-frame overshoot and settle 400-402; locked 403-421 | Blood seeps along the fat and **between the red muscle bundles** on the cut face like ink through cloth, on "spreads" (337) and "between" (350). On "race" (399), the first gold platelets tumble out of the stream. The pulse speeds up and the clock gets louder |
| **S06** "Platelets pile on. A fibre net weaves them shut." | 422-518 | Teamwork, then relief | 100 | Slow 25° orbit round the back hole, seen through the glass-blue wall | Orbit 422-496 (ease in-out); dead still 497-518 | Platelets tumble past the lens (soft foreground blur), stick, and spread spiky on "pile" (436). Cream fibrin strands shoot across on "net" (475), weave on "weaves" (481-495), and cinch on "shut" (496): the hole closes, and the trickle stops. Music hit on 496, then near-silence 508-518 (the false win) |
| **S07** "Then you do the classic move. You bend your elbow over the cotton." | 519-632 | Complicit | 100 to 40 to 50 | Pull out of the window (it irises shut) to *the arm*; push in on the fold | Hold 519-529; pull 530-548; settle 549-597; push 598-632 | A gloved hand puts the cotton on the spot, and your fingers hold it on "classic" (544). On "bend" (578), the forearm folds over the cotton: 3-frame anticipation, fold 578-596, small overshoot. On "over the cotton" (602-613), a small window opens in the crook: the blue vein pinches flat and kinks, and the clot is squashed. Cotton rustle, joint creak |
| **S08** "Straighten it later, and the seal tears. It bleeds again." | 633-739 | Betrayal | 50 to 100 to 50 | The arm straightens; dive into the window to *the macro*; pull back to *the window* on the flood | Straighten 633-655; dive 656-669; locked 670-704; pull back 705-739 | On "later" (646), window light sweeps across the arm and sky (time passes). The clot stretches as the vein lengthens (670-680). On "tears" (681), the net rips from the edges, strands whip back, 2-frame shake, **clock cut dead**. On "bleeds" (709), blood floods out, more than in S05, and keeps spreading through the fat and muscle |
| **S09** "That's why the nurse says keep it straight, and press." | 740-832 | Redo / control | 50 to 40 to 65 | Rewind scrub (S02's device) up and out to *the arm*, back to the moment before the bend; push in under the thumb | Scrub 740-758; hold 759-772; locked 773-808; push 809-832 | The tear un-tears in reverse, and the arm unbends. On "keep it straight" (773-782), the forearm starts to fold, then stops. On "press" (809), a blue nitrile thumb presses the cotton: 2-frame squash, skin dimples. A small window opens under it: the hole squeezed shut, the net holding. A soft chime on 809 ends the clock; the music resolves |
| **S10** "Your body eats the trapped blood." | 833-890 | Clean-up crew | 65 to 100 | The window irises open beside the cotton; push into the trapped blood in the fat; slow track | Iris and push 833-850; slow track 851-877; pull out 878-890 | Big pale macrophages crawl over the trapped red cells; one swallows a cell on "eats" (851) with a soft gulp. The swallowed cells tint green inside them. Bright, warm fat behind |
| **S11** "Red, purple, green, yellow." | 891-973 | Time-lapse payoff | 40 (S02 framing) | *The arm* on the elbow, window shut; four small step-pushes | 5-frame push on each word, 891 / 910 / 931 / 950; holds between; hold 955-973 | The bruise is coin-sized, not the monster from the flash-forward: the open question answered. The colour swaps on each word: red (891), purple (910), green (931), yellow (950). A light sweep across the sky between them (days pass). Four rising tonal hits. No day numbers |
| **S12** "And that green is the same pigment that makes robin's eggs blue." | 974-1076 | Wonder, then loop | 40 to 100 to 50 to 65 | Scrub back to green; push into the green skin; it becomes eggshell; pull out to a nest on the same cyan sky; push into the egg, which becomes the glass-blue vein wall: land on frame 1 | Scrub 974-983; push 984-1013; pull out 1014-1035; hold 1036-1048; push 1049-1076, landing at S01's push speed | Green returns on "green" (983). The skin smooths into speckled eggshell on "pigment" (1014). A robin's egg in a nest on the cyan sky on "robin's" (1036). On "blue" (1058), the shell's blue-green turns to the blue vein wall and the window opens around it, with the needle in the top wall: **frame 1076 = frame 1** in position, rotation and lens. Real robin song from 1030; the music lands on the loop |

## Fixed rules
- One continuous camera. The window irising open and shut and the three time scrubs do the work that cuts would do.
- Every frame shows an anchor: the arm, the window rim, or the sky. Never cells in a void.
- *The window* framing is identical on every visit, so only the holes change.
- Brightness: mean 0.50-0.58, under 3 % near-black, AgX Medium High Contrast. Saturated colour coding: blue vein, red artery and muscle, yellow fat and nerve, gold platelets, cream fibrin.
- Hero action stays inside the middle 60 % of the frame. Captions sit at 52 % height, moved to 70 % when they would cover the hole.
- Licence: cells and platelets are drawn much bigger than life so they read; the light sweep stands for days passing. No pressure timer or day numbers.
- Blood moves the whole time it is free.
- Sound: real recordings only; the clock runs from 93 to 681 and returns as the chime at 809.

## What carries over from the v1 build
- `anim_inside.py` logic (tenting, holes, heartbeat leak, needle path, cell flow) is reused, but on a 3D vein inside the arm window instead of the side cut.
- `relief.py` fat globules and muscle bundles become the window's cut walls, re-coloured bright (yellow fat, red muscle, no purple).
- The dark macro set, the 85 mm witness camera and the purple palette are retired.

## Build order
1. **Assets.** The arm (CC0 Human Base Meshes plus the splinter skin textures), rigged for the elbow fold. Search the libraries for a needle and holder, tourniquet, cotton ball, nitrile glove, robin's egg and nest; use `generate_3d` for what's missing.
2. **Hero frame first:** S01 frame 49 (*the window*, needle punching out of the back wall) at 1080 × 1920, shown next to Zack f180 with the brightness, near-black and cyan numbers measured.
3. Second hero: *the arm* with the purple bruise (S02 f143), next to Zack f750.
4. Preview at 540 × 960 with rough sound, then a playblast check against the voice.
5. Full 1080 × 1920 with true sub-frame motion blur, rendered as a PNG sequence.

*Reply 'Approved' to build this in Blender via MCP, or tell me which shots to adjust.*
