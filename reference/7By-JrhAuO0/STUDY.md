# Study: "The Longest Sniper Shot Ever" (Moodie, 7By-JrhAuO0)
14.5M views / 322k likes when pulled (2026-12-06, uploaded 2026-11-26). 1080x1920, 29.97 fps, 1161 frames, 38.7 s.
All 1161 frames are in `frames30/`; every-frame contact sheets (2 s each) are in `sheets/`.

## Timeline (frame = t x 30)
| # | Time | Frames | Picture | Voice | How it leaves |
|---|---|---|---|---|---|
| 1a | 0.00-0.50 | 1-15 | Behind a walking soldier ("you"), camera already accelerating past the shoulder | If you were two | continuous |
| 1b | 0.50-3.45 | 16-104 | Ground-level rush across the desert, "0.0 -> 2.2 MILES" counter at top | miles away from a sniper, you might think | continuous |
| 1c | 3.45-4.00 | 105-120 | Brakes into low hero of sniper + rifle, ~0.4 s hold | be too | continuous |
| 1d | 4.00-6.15 | 121-185 | Pulls back and up to a top-down map: SNIPER / dashed line / YOU / "2.2 MILES" pop; ~1.2 s hold | far away to get hit. But in 2017 | continuous |
| 1e | 6.15-8.50 | 186-255 | Dives off the map, banks round the cliff, settles in side profile of the prone sniper | a Canadian sniper in Iraq hit | continuous |
| 1f | 8.53-11.03 | 257-332 | Muzzle flash on "hit"; camera launches with the bullet, three-quarter rear tracking | a target more than two miles away | whip pan, right |
| 2 | 11.07-13.77 | 333-414 | Wide empty desert, bullet streaks through, camera whips to follow | the longest confirmed sniper shot ever | whip |
| 3 | 13.80-16.57 | 415-498 | Target walking, unaware | The bullet was in the air for about 10 seconds | whip |
| 4 | 16.60-18.70 | 499-562 | Side-on bullet; coral arrow grows in over 5 frames, camera eases back | Gravity pulled it down the whole way | vertical whip |
| 5 | 18.73-24.47 | 563-735 | Scope on black; tilts up from target to sky (19.9-21.2); Eiffel Tower rises 22.7-23.4 | so the sniper had to aim about 400 meters above... | whip |
| 6 | 24.50-27.75 | 736-833 | Wind arrows, yellow curved path vs dashed straight path, "20 m" pop | The wind pushed it about 20 meters to the side | zoom out through cloud |
| 7 | 27.75-31.05 | 834-932 | Earth from space, coral rotation arrow | and even the spinning earth moved it by about a meter | zoom in through cloud |
| 8a | 31.05-34.40 | 933-1032 | Drop onto the bullet, then side tracking shot | It slowed down so much on the way that it arrived | continuous |
| 8b | 34.40-35.20 | 1033-1056 | Camera leaves the bullet behind and stops on the target: 0.3 s of stillness | at almost the same | continuous |
| 8c | 35.20-38.70 | 1057-1161 | Bloodless hit, ragdoll fall, camera rises to a high look-down; last caption off 38.3 | moment as the sound of the shot | ends, no loop |

8 shots. 5 joins hidden in directional-blur whips (about 4 frames out + 4 in), 2 in cloud zooms. No bare hard cut.

## Measurements
- Voice: 122 words in 37.3 s = 3.3 words/s. Captions: 1-4 words, white bold geometric sans, dark shadow, ~78% height, hard swap.
- Camera: moving in 81% of frames (optical flow > 1 px/frame). Pattern is burst (30-80 px/frame) then hold (0-10).
- Longest freeze: the scope, ~21.5-24.3 s, flow 0.0.
- Light: desert shots mean luma 0.43-0.63, <=2% crushed blacks. Scope and Earth are the only black frames and act as a reset.
- Palette: sand + saturated blue sky; accents are coral (forces), yellow (real path), white (labels).
- Audio: -14.0 LUFS, LRA 2.2 LU, true peak -0.7 dBFS. Strongest low-end hit in the mix is the impact at 35.27 s.

## Why it works
1. "You" are the target, shown in frame 1.
2. Distance is felt first (2.9 s rush with a counter), then explained (map).
3. One force = one shot = one graphic = one number.
4. The camera rides the bullet, so it is a story with an arrival, not a list of facts.

## Weak points to beat
- "Longest ever" is outdated/contested: a 3,800 m Ukrainian shot was claimed in Nov 2023.
- "400 m above, higher than the Eiffel Tower" looks high. `sniper/physics_check.py` gives ~230-370 m for flights of 8-10 s (tower = 330 m).
- ~2.8 s frozen scope; map label "YOU" collides with the caption; caption sits on the scope rim.
- Impact particles render as small triangles (frame 1058). Whips show striped edge-smear (frames 415, 498).
- Chrome toy-like bullet with a rocket-like white trail. No loop.
