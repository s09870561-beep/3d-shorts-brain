# Free fall: SHOT TABLE v1 (2026-12-14, NOT APPROVED)

Timed to `freefall_vo_LOCKED.wav` (N = 1097 frames, 36.57 s, 30 fps). Word frames: `freefall_timestamps.json`.

**Camera idea:** the camera falls with you and is never at rest until "Ten seconds", when everything goes still. Up to f799 the body is *you*, awake and moving. From f800 it is Magee, limp. That difference tells the story and keeps it true: he was unconscious.

| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| S01 | 1-101 | Vertigo: your boots, the coast four miles down | 20 | Over-the-boots POV, slow sink and 4° roll | Linear creep, no hold | Clock 1:20 running on f1, pops on f38; wind buffet |
| S02 | 102-127 | Riddle: one glint in the town | 20 → 50 | Push past the boots to the town | Expo out, 8 f hold | Glass roof glints on f102 |
| S03 | 128-172 | Shock: what you fell from | 24 | Whip up to the burning bomber pulling away | 3 f anticipation, 4 f overshoot | Engine roar Doppler on f157 |
| S04 | 173-239 | Alone: a speck in a huge sky | 35 | Wide side view, slow drift | Ease in-out, 12 f hold | "22,000 FT" f173; torn pack slaps past the lens f216 |
| S05 | 240-288 | Speed: feet-first dive | 35 | Tight side tracking | Expo in | Clock 1:00 f240; vapour streaks |
| S06 | 289-336 | Threat: boots rushing the lens | 24 | From below, you fall at the camera, it backs away | Linear, 6 f settle | "200 MPH / 320 KM/H" f289; 6 f shake |
| S07 | 337-399 | Unease: something changed | 65 | Goggles close-up, slow push | Ease in, 10 f hold | Music hiccup f362; speed number stalls |
| S08 | 400-432 | Surprise: you slow down | 35 | Camera keeps its speed and drops past you, so you rise in frame | Ease out | Speed number starts to drop f400 |
| S09 | 433-478 | Insight: the air itself | 28 | Side-on descent through thin, then packed air particles | Ease in-out | Particle density jumps f455 |
| S10 | 479-535 | Power: you act | 24 | Low angle, you open above the lens | 3 f anticipation, snap f483-489, 5 f overshoot | **Clock jumps +20 s**; pressure bow under the chest; cloth snap |
| S11 | 536-583 | Relief | 40 | Arc from below to above your back | Ease in-out, 15 f hold | Impact bar drops to half f559 |
| S12 | 584-618 | Choice: where to land | 28 | Over your glove, harbour swings under it | Ease out, 6 f hold | Outline on the water |
| S13 | 619-694 | The trap | 50 | Follow a blue ghost of you down to the water | Expo in, dead stop on contact | Red X f619; water stands up like a slab f665 |
| S14 | 695-741 | Hope: branches | 35 | Fall through a pine beside the ghost | Linear, slows with each branch | Branches snap from f721 |
| S15 | 742-763 | Hope: snow, then the glint again | 35 → 60 | Snow crater, tilt up to the glinting roof | Expo out | Snow burst; glint f758 |
| S16 | 764-799 | **Stillness** | 85 | Near-still goggles, the town reflected in them | 36 f hold, 1% push | Clock 0:10 in red; music out, wind only |
| S17 | 800-838 | Time shift: this was real | 28 | Top-down on a limp airman over Saint-Nazaire | Slow rotation | "1943" f802; muted grade |
| S18 | 839-893 | Dread: he isn't steering | 50 | Falling beside him, limp arms trailing | Linear | "ALAN MAGEE" f839 |
| S19 | 894-916 | Waiting below | 24 | Inside the station, looking up through clean glass as a shadow grows | Locked off | Rumble rises, then cuts 4 f before contact |
| S20 | 917-949 | **Impact (hero)** | 24 | Same angle, dips as glass bursts past the lens | Slow motion f917-935, full speed f936-949 | Clock 0:00; glass f917; 8 f shake |
| S21 | 950-979 | Miracle | 65 | Low on the floor, gloved fingers move | Slow push, 10 f hold | Fingers f956; last shards land; no injury shown |
| S22 | 980-1042 | The dark turn | 35 | From his shoulder, tilt up to the hole in the roof | Ease in-out, 12 f hold | Dust in a cold light shaft |
| S23 | 1043-1071 | It isn't over | 35 → 50 | Rise through the hole to a speck falling in the sky | Ease in | Wind returns under the voice |
| S24 | 1072-1097 | You're next | 50 → 20 | Rush up to the speck and roll over its shoulder into S01's exact pose | Expo in-out, lands on f1097 | Clock snaps to 1:20; wind hits full |

**Loop lock:** at f1097 the `CAM_RIG_MASTER` location, rotation and 20 mm lens equal f1.

## Clock and speed (from `scripts/fall_model.py`)
| Frame | Clock | Speed | Why |
|---|---|---|---|
| 1 | 1:20 | not shown | feet-first fall, 81 s in total |
| 240 | 1:00 | 219 mph | 20 s into the fall |
| 400 | 0:54 | 219, dropping slowly | the peak of 220 is at 23 s |
| 483 | 0:51 → 1:11 | 216 → 160 over the next 5 s of fall | spreading out adds 20 s |
| 764 | 0:10 | 124 | |
| 917 | 0:00 | 121 | contact |

The clock runs faster than real time between these marks, as it did in the sniper reel.

## Needed before building
1. Rigged airman in 1940s flight gear (goggles and oxygen mask hide the face). The same model plays you and Magee, with different goggles and scarf.
2. B-17 exterior, no cereal-brand nose art.
3. Glass and iron station roof: built procedurally (allowed as cutaway geometry), so the panes can shatter.
4. Coast and town from above: terrain, harbour water, simple town blocks, cloud layers.
5. Items 1 and 2 need Sketchfab access. The key was missing from the meteor file.

## Gates
1. Hero frames: f20 (hook), f489 (spread), f925 (glass).
2. Playblast with the voice, clock and captions.
3. Final PNG sequence at 1080 × 1920.


## Hook v2 (2026-12-14, replaces S01 and S02; user: v1 hook did not hook by animation)
| Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue |
|---|---|---|---|---|---|---|
| S01 | 1-27 | "The ground hits you": the town rushes at your boots | 20 | POV fall, 1450 m to 165 m | Exponential rush | Clock 0:02, 0:01 red; arms brace f17-25 |
| S01B | 28-72 | "in eighty seconds": rewind four miles up, we see you | 20-22 | Yank up out of the body, then dive past you | Expo out, hold, ease in | Clock spins 0:01 to 1:20 (f40) |
| S01C | 73-101 | "Unless you hit something else": the glass roof | 20 | POV dive onto the real 3D station | Accelerating | Glint f79; clock dives to 0:01 |
| S02 | 102-127 | "first": boots on the glass, time frozen | 26 | Bullet-time orbit, 70 degrees | Contact f103, freeze | Crack jumps f103, f111, f119; never breaks |

The glass roof is now seen at f102, before the real smash at f917. S24 ends in the same ground rush, clock 1:20 to 0:02, so the loop still closes on f1.
