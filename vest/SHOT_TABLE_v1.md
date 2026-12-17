# VEST: Shot table v1 (2026-12-17), timed to `vest_vo_LOCKED.wav` (N = 1066, 30 fps)

Word frames: `vest_timestamps.json` (Whisper medium, fast pass; refine with the wav2vec2 `fa.py` pipeline from `skybullet/vo_takes/master_A` before final sync).
Self-approved under the user's delegation ([[feedback-user-delegates]]); gates are run as self-checks.

**Look:** bright day, a city street in soft focus behind (luma about 0.5); the officer's vest is dark navy, so the copper bullet and the yellow stats are the focal accents. Cutaways use the stitches/skin section materials (pink tissue, white ribs, no blood). The Davis beats (S12-S14) get a warm 1970s film grade.
**Assets (download first):** soft vest (Sketchfab), a rigged man (Eric rig from DNA, used for both the officer and Davis with different clothes), rib cage, a revolver, a pizza box, a 9 mm round-nose bullet (sniper shader). Procedural only: the Kevlar weave, the clay block, arrows and brackets.

| Shot ID | Frame Range | Voice | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|---|
| S01 | 1-54 | "This vest just stopped a" | Rides the bullet | 35 | Frame 1: the tip is already 15 cm from the vest, travelling. Three-quarter rear tracking, then the camera brakes as the bullet hits (f40) | Linear in, hard brake on impact | f40: 4 f shake, fibre puff, fabric cones in around the tip |
| S02 | 55-100 | "bullet, and it can still punch" | Witness | 85 | Macro arc round the bullet stuck in the weave | Ease out, 8 f hold on the flattened tip | Low thud tail |
| S03 | 101-170 | "four centimetres into your chest." | Surgeon | 50 | A section plane slices vest + chest; slow push in | Ease in-out, 12 f hold at the end | Yellow "4 CM" bracket grows f105-150 with the bulge; ribs flex |
| S04 | 171-254 | "It hits at 1,400 km/h." | Chaser | 35 | 6 f rewind, then side-tracking with the bullet in flight | Fast in, steady speed | "1,400 KM/H" stat pop f197; air shock lines |
| S05 | 255-360 | "Kevlar, pound for pound five times stronger than steel," | Explorer | 85 | Dolly across the woven yarns | Slow ease | "5× STEEL" pop f295 (a steel bar weighed against a thin yarn coil on a balance) |
| S06 | 361-400 | "catches it like a net." | Witness | 50 | Bullet presses into the weave; the yarns stretch like a trampoline | 6 f hold at full stretch | Loaded yarns glow pale blue |
| S07 | 401-483 | "The tip squashes flat, so it can't slip through," | Surgeon | 85 | Macro, the bullet mushrooms; slow orbit | Ease out, hold on "through" | Shape-key mushroom f412-440 |
| S08 | 484-536 | "and the layers spread the hit." | Explorer | 35 | Pull back through the layers | Ease out | A ring of pale-blue arrows spreads outward f491-530 |
| S09 | 537-586 | "But the push doesn't vanish." | Dread | 35 | Whip round behind the vest (body side) | Whip 4+4 f | Music cut 0.4 s on "But" |
| S10 | 587-646 | "The vest bulges into you." | Surgeon | 50 | Section view: the back face bulges into the ribs; cut-on-action to a lab clay block dented by a vest, a gauge reads "44 mm" | 10 f hold on the gauge | Bulge f592-625; gauge needle sweep |
| S11 | 647-799 | "Officers walk away bruised, sometimes with broken ribs, but they walk away." | Human | 35 | Medium: the officer staggers, hand to chest; X-ray glow shows a bruise; one rib crack line on "broken" (f718); he straightens and walks out of frame (f761-799) | Anticipation 3 f before the stagger, settle | Rib crack glint f718; relief music lift f750 |
| S12 | 800-860 | "The man who invented it proved it himself." | Storyteller | 50 | Warm 1970s grade; slow push in on a man in a vest in a backyard, revolver in hand | Ease in | Film grain + gate weave |
| S13 | 861-968 | "Richard Davis, a pizza delivery man, put one on" | Storyteller | 35 | A pizza box on a car bonnet, then he straps the vest on (charm beat) | Cut-on-action at "put one on" | "RICHARD DAVIS, 1970s" label |
| S14 | 969-1066 | "and shot himself 192 times." | Rides the bullet | 35 → 50 | He fires into his own vest at f969 and stays standing; a tally rolls 1 → 192 over quick hit montage frames; the last impact matches S01 f1-40 (loop) | Snap montage, then the loop brake | Tally counter f996-1044; a muzzle flash per hit; camera on f1066 = f1 |

**Safety of the Davis beat:** it is a real, documented demonstration. Show it as a test (vest in clear view, he stays standing, a "VEST TEST" label), never as self-harm; no blood anywhere in the reel.
**Self-check gates:**
1. Contact sheet of f1-120 (frame-1 rule, the bullet in the middle 60 %).
2. Half-res playblast with the VO.
3. Full-res PNG render overnight.
4. Sound (`mix_sky.py` base) + captions.
