# Character animation reviewer: snowsniper, Gate 2 (preview v2)
Score: 4/10 vs studio benchmark. The frosted-face close-up is strong, but both men are frozen mannequins: no breathing, blinks or reactions. The enemy's reveal shot has his eye below the scope, and the white suit reads as egg-and-sausage shapes.

Evidence: `reviews/evidence/` (frames.csv motion), plus my crops in `reviews/anim/` (grid_A-I.jpg, grid_S05.jpg, grid_S14.jpg, zoom_faces.jpg). Frames were taken from the 540x960 preview, so detail calls on 270x480 renders are marked as taste.

## Blockers
- **[f607-652 | S16] The enemy is not looking through his scope.**
  - Evidence (zoom_faces.jpg, grid_G f625/f631): the PU scope's eyepiece floats about 6-8 cm above and in front of his eye. His eye sits at receiver height, and his lips and chin rest on the rear-sight block. That is an intersection as well as a wrong weld.
  - Why it matters: this is the "that flash IS his scope" reveal. The gun-literate comment section will call it out at once.
  - Cause: b8 calls `simo_pose.pose(... RIFLE_E ...)` with `eye_lock`, which locks the eye to `RIFLE_E_EYE`. That anchor is the iron-sight eye point, but the scoped variant's tube sits higher (lesson: the PU tube is at rifle-local z 0.075, y -1.00 to -0.83).
  - Fix: in b8, before posing, set `RIFLE_E_EYE` = `RIFLE_E_SCOPE_EYEPIECE` minus fwd × 0.075 m (PU eye relief), keeping its z. Re-pose and check that the chin clears the receiver by 1 cm or more. If the head pitch can't reach the scope, raise the rifle 3-4 cm on a snow rest instead of crushing the neck.
- **[f801-861 | S19] Simo has zero reaction to the hit.**
  - Measured: motion is under 1.0 for f803-832 and under 2 for f837-852. His pose at f805, f833, f845 and f853 is pixel-identical (grid_H).
  - The snow bursts 40 cm from his head on "shatters" (f833), and the camera rolls on "jaw" (f853), while he lies still like a statue. Viewers read that as "a dummy got shot". It is the climax of the reel.
  - Fix (non-graphic, keeps the approved "no wound, no blood"). Add an additive reaction in s19 via `simo(head_yaw=, head_roll=, head_pitch=)` and the rifle matrix:
    - **Before impact (f829-832):** 3 f of anticipation. Nothing, then a 1° head pitch up as the bullet arrives.
    - **On the burst (f833-836):** flinch. head_roll -10° and head_yaw +8° away from the burst over 2 f, shoulders up via `chest_yaw` -4°, rifle muzzle dips 4°.
    - **f837-852:** overshoot, then settle to 60 % of the flinch.
    - **On "jaw" (f853-856):** a second, harder snap. head_roll +14° over 2 f, the rifle slips from the cheek (RIFLE_S rotates 6° about the grip), with a 2 f lag on the left arm.

## Major
- **[whole reel] No moving holds anywhere.**
  - The `breathe` parameter in `simo_pose.pose()` is never used, and the enemy is posed once in b8, never per frame.
  - Measured dead windows (motion under 0.1, and it is the character that is frozen):
    - S07 f223-232 (10 f before the shot)
    - S10 f385-394 (10 f after the shot)
    - S13 f517-534 (18 f)
    - S17 f679-690 (12 f)
    - S19 (above)
    - S21 f951-989: motion 1.2-2, which is camera creep only; Simo is static under his own name card
  - The enemy is frozen in S03 f87-104 and S16 f601-652.
  - Judgement on the intended holds:
    - S07 and S10 feel dead.
    - The S13 and S17 POV holds feel like a freeze-frame.
    - S16's 8 f hold inside his objective is OK, because no character is visible.
  - Fix, all in s_shots:
    - **Breathing:** call `simo(breathe=0.9*sin(2π·f/84))` in every Simo shot: 0.9° of spine, about 4 mm of back rise, a 2.8 s cycle.
    - **Head sway:** add `head_yaw=radians(0.4)*sin(2π·(f-3)/130)`, so the head trails the chest by 3 f.
    - **Enemy:** re-call the b8 `pose(ENEMY_RIG, ENEMY_ROOT, RIFLE_E, facing=π, ...)` per frame in S03 and S16 with its own phase.
    - **POV shots:** add a breath bob to `eye_view()` in S13 and S17 of ±0.4 mm vertical at a 60 f period. In POV, even 1 px of post drift reads as alive.
    - **No visible breath vapour after S05.** The story is that snow in the mouth kills the cloud.
- **[f1-44, f1035-1053 | S01/S22] The hook face is dead and reads as sleepy.**
  - Evidence (zoom_faces.jpg left): the lids are half closed and the irises point down-left at the stock wrist, not downrange.
  - No blink, no eye dart and no body shiver over 44 f. The "micro shiver" on "forty" exists only as a camera shake (`shake(f,15,6,...)`).
  - Fix:
    - Rotate the `eye_l_011`/`eye_r_013` bones about 10° up and toward downrange so the gaze runs along the bore.
    - Add one saccade on "forty": eyes dart 6° toward the far trees over f16-18 and back by f30. This also primes the f70 glint.
    - Add a body shiver: head_roll ±0.5° alternating every 2 f over f16-24, decaying.
    - Add a blink: adapt `ripcurrent/scripts/p3_face.py` (a blink shape key built from the lid vertices; Eric has eyelid vertex groups, see b4 HEADP). Use a 2-1-2 f blink at f27-31. In S22, blink at f1018-1022 only, then return to the exact f1 state by f1053 for the loop.
- **[f61-80, f697-715, f949-1009, f535-564 | S02/S03/S18/S21/S14] Simo's hood is a featureless egg.**
  - Measured: at f75 the back of the hood fills 65 % of the frame width as a smooth white oval for 6 f (grid_B).
  - In the wides the hood and the voxel-remeshed sleeves read as snowman balls and sausages. No seams, folds or drawstring.
  - Fix in b4/b10:
    - Shrink the hood volume 10-15 %.
    - Add a centre seam plus a drawstring channel: a 1 cm curve, 4 mm proud, albedo 0.62.
    - Add 3-5 compression folds where the hood meets the shoulders and at the elbows, as a normal map or displace with a fold mask.
- **[f229-241, f379-394, f539-564, f949-1009 | S07/S10/S14/S21] The left support arm is locked straight.**
  - It looks like a rigid plank, the elbow doesn't plant, and the mitten appears to stop short of the fore-end (taste: grid_E f539, grid_I f955).
  - Likely cause: in `pose_lib.reach()`, if `RIFLE_S_L_HAND` (-5 cm) is beyond reach, it clamps `L` to a+b and the arm goes fully straight.
  - Fix: move the `RIFLE_S_L_HAND` anchor 10-12 cm back toward the magazine, so the elbow bends 35-45°. Set the left pole straight down (`sh_l + R3@(-0.15,0.2,-0.8)`) so the elbow sits on the snow under the rifle. Then check that the mitten touches the fore-end underside.
- **[f223-240, f372-394 | S07/S10] The gunshots have no anticipation, and the recoil moves no body.**
  - `eye_lock` makes the whole body, feet included, slide rigidly 3.5 cm with the rifle. There is no head lag and no shoulder roll, and nothing happens before the trigger.
  - Fix:
    - **Before the shot:** f229-232 breath-hold settle: spine -0.6°, head dip 0.5°.
    - **The kick:** the shoulder takes it. Root moves 60 % of the rifle's kick, feet stay planted, and head_pitch goes +2° one frame after the peak (f235/f378), settling by f240/f383.
    - **S10 hold:** fill f382-394 with a bolt cycle. `r_hand` goes to the bolt handle (+4 cm up/back) over f382-386, back by f392. This is a craft beat that replaces the dead hold.
- **[f538-556 | S14] "Head lower" reads as a blue head sliding backwards.**
  - Measured (grid_S14):
    - The real head drops only about 10 px on a 960 frame (about 1.5 cm apparent; the plan was 6 cm).
    - The ghost moves about 110 px back along the body and only about 30 px up.
  - Cause: `g.delta_location` isn't in world Z. The hood's bone parent space defeats the `gw` conversion.
  - Fix: capture the ghost's `matrix_world` at f539 and set `matrix_world = Translation((0,0,GL·k)) @ M539` each frame. Then check that the real head drop measures 25 px or more; raise `head_low` start to -0.08 if not.
- **[f87-104, f607-640 | S03/S16] The enemy is miscast.**
  - The "fur hat" is a copy of Simo's hood in a dark material. It reads as a smooth beanie or bald dome (grid_B f91, zoom_faces).
  - He has the same Eric face as Simo, which the viewer saw 1.5 s earlier in close-up.
  - His expression is flat and his non-aiming eye is open.
  - Fix:
    - **Hat:** replace ENEMY_HAT with a real ushanka (Sketchfab) or add short fur strands (1.5 cm, clumped) plus folded ear flaps.
    - **Face:** in his per-frame pose, after `rest()` (which resets scale), scale `jaw_09` 1.06 and add brow and stubble or moustache cards.
    - **Aiming eye:** close his left eye 70 % (blink key) while he aims in S16.
- **[f139-180 | S05] The snow-in-mouth action doesn't read.**
  - The mittens are thumbless white socks, and the snow lump is the same white as the mitten (grid_S05 f149/f157).
  - At f153 the out-of-focus arm fills about 60 % of the frame.
  - Fix:
    - Give the mitten a thumb bulge: a 2.5 cm capsule on `thumb_01_l`, 35° off the palm. Tint the palm grey leather (albedo 0.35).
    - Make the lump bluer on its shadow side with sparkle and 6-8 cm across, and drop 3-4 crumbs from the mitten during f150-158.
    - Raise the macro camera 10-15 cm so the arm passes under the frame centre.
- **[f317-362 | S09] The canteen floats and pours with no hand on it** (sheet_02 f349: fully in frame, tipping).
  - Fix: either keep the canteen body above the frame edge (canteen +8 cm, or tilt the camera 6° down) so only the spout and stream show, or add a gripping mitten and sleeve entering from frame top (a detached mitten mesh on the canteen neck).
- **[f471-480, f697-720 | S13/S18] The strap and belt intersect the suit.**
  - Measured (grid_E f475, grid_G f709): a sawtooth zigzag runs along the strap edge, 100-380 px long. The voxel suit pokes through the strap.
  - Fix in b10: give the strap/belt a Shrinkwrap onto SIMO_SUIT with a +5 mm offset, or Solidify offset +1.
- **[f197-214, f448-470 | S06/S12] Simo's white hood shows as a bright ball against the dark tree line in the enemy's scope.**
  - This happens on "No cloud" (grid sheet_02 f199-211) and contradicts "invisible in white".
  - Fix: put a 0.5 m snow drift or snow-laden sapling 3-5 m behind Simo on the scope line, so the hood reads white-on-white.
- **[f862-890 | S20] The "wake" beat has no character.**
  - The approved table asked for an eye close-up with a bandaged jaw. The build is a POV with one linear lid open (`lids = ss(866..877)`), so the jaw injury is never shown.
  - Cheapest fix in post: a lid flutter. Open 30 % at f866-869, close at f870-872, fully open at f873-878, landing on "wake" f874.
  - Better fix: a 12-15 f bandaged-face insert at f862-874, if the hospital Simo can be posed (Eric plus a gauze wrap mesh).

## Minor
- **[f37-60 | S02]** The "Breathe out" exhale has no body behind it. Fix: inhale anticipation of `breathe` +1.2° at f38-44, then a deflate to -1.5° over f47-60 with shoulders dropping, 2 f after the jaw.
- **[f1-44 | S01]** A white pin-point at the hood edge by the ear reads as an earring stud. If it is the far glint plant, move it 40 px or more into the trees, or remove it (the lesson says the f1 plant was dropped).
- **[f949-1009 | S21]** The torso meets the snow with a crisp cut-line and no berm. Fix: a 3-5 cm displaced snow lip along the body contact.
- **[f471-486 | S13]** "You shoulder it" happens only as a 5 cm rifle dip, with no visible human. Fix: let the right mitten and cheek enter the frame edge at f480-486.

## Keep
- The f1-44 frosted face (frost racing on "forty", warm skin against cool snow) is the reel's best character image. Keep its framing and the loop-identical f1053.
- Good timing to keep: the S05 mitten reaches the mouth exactly on "mouth" (f163), and the S14 head drop has 3 f anticipation plus overshoot in code. Keep both when making the fixes above more visible.
