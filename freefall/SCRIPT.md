# Free fall: SCRIPT v1 (APPROVED 2026-12-14, hook A)

Second reel in the series that began with the sniper: "you", a countdown, physics you can't normally see, one small human action, a true story and a loop.
Real event: Alan Magee, B-17 gunner, Saint-Nazaire, France, 3 January 1943.

**Title (YouTube):** The Ground Hits You in 80 Seconds
Alternatives: "Never Aim for the Water", "He Fell 4 Miles With No Parachute"

## Voice-over (107 words, about 37-40 s)
Files: `vo_clean.txt` (plain), `vo_tts_v1.txt` (calm body), `hook_a/b/c.txt` (separate energetic hook takes, see `VOICEOVER_RECIPE.md` section 7).

The ground hits you in eighty seconds. Unless you hit something else first.

You just fell out of a bomber, four miles up. No parachute.

Sixty seconds. You're doing two hundred miles an hour.

Then something strange. You start slowing down.

The air is getting thicker.

So spread your arms and legs. That cuts the impact in half.

Now aim. Not for water. It can't move aside fast enough.

You need something that breaks before you do.

Ten seconds.

In nineteen forty-three, Alan Magee fell this far. Straight through a glass roof.

And he lived.

But he was unconscious. He never saw the ground coming.

You will.

*(loops straight into "The ground hits you in eighty seconds.")*

## Hook options
| | Hook | For | Against |
|---|---|---|---|
| **A (recommended)** | The ground hits you in eighty seconds. Unless you hit something else first. | Same sentence shape as the sniper hook. The second line is a riddle that stays open until the glass roof at about 31 s. Best loop. | The riddle takes a moment to land. |
| B | The ground hits you in eighty seconds. And water won't save you. | Contradicts what most people believe. Very clear. | Gives away the water beat, and that question is closed by about 25 s. |
| C | You have eighty seconds to find something softer than the ground. | Gives the viewer a mission. | Number arrives later, and "softer" hints at the answer. |

All three fit the same body, so the hook can be chosen by ear.

## Retention map (times are estimates until the voice is locked)
| Time | What keeps them watching | Question left open |
|---|---|---|
| 0-4 s | Danger is obvious with the sound off: you, falling, the coast four miles below. Clock already running at 1:20. | What else could I hit? |
| 4-9 s | The situation in 12 words: bomber, four miles, no parachute. | How does anyone live? |
| 9-12 s | First clock beat and the biggest number, 200 mph. | |
| 12-16 s | Surprise: you slow down although you are still falling. | Why? (answered within 2 s) |
| 16-20 s | **The clock jumps back up, +20 s.** The viewer's own action changes the countdown. This is the mid-reel reset, where sniper went 10 s without a clock. | Is it enough? |
| 20-24 s | The obvious choice, water, is wrong. | Then what should I hit? |
| 24-27 s | "Something that breaks before you do" sharpens the riddle without saying "glass". | What breaks? |
| 27-28 s | "Ten seconds." Near still, music out, wind only. Tension peak. | |
| 28-33 s | The smash through the glass roof. Answers the hook. | Did he live? |
| 33-36 s | "And he lived", then the dark turn: he was unconscious. | |
| 36-37 s | "You will." becomes the reason for the first line, so the replay runs on as one thought. | |

## Beat sheet (visual intent; the shot table comes after the voice is locked)
| Beat | Line | Picture | Clock / pop-up |
|---|---|---|---|
| B1 | The ground... first | Your flailing boots and gloves fill the near frame, the coast far below. **One tiny glint winks in the town: the glass roof.** Rewatchers will spot it. | 1:20 running on frame 1 |
| B2 | You just fell... parachute | Whip up: the burning bomber pulls away. A torn parachute pack flaps past the lens. | "22,000 ft" |
| B3 | Sixty seconds... an hour | Feet-first dive, side tracking, vapour streaks. | 1:00, "200 mph / 320 km/h" |
| B4 | Then something strange... down | The speed number stalls, then starts to fall. The music hiccups. | Speed counts down |
| B5 | The air is getting thicker | Air drawn as particles: sparse above, packed below. You fall into the dense layer. | |
| B6 | So spread... half | Arms and legs snap open and the air piles up under you. Impact bar drops to half. | Clock jumps +20 s; "1/2" |
| B7 | Now aim... enough | The harbour swings under you. A ghost of you hits the water and it behaves like a wall (blue outline, not graphic). | Red X on the water |
| B8 | Something that breaks... do | Fast passes: branches snap, deep snow collapses, then the glint again, bigger. | |
| B9 | Ten seconds | Almost still. Your face and goggles, the town reflected in them. | 0:10, turns red |
| B10 | In 1943... glass roof | **Hero shot:** straight down through the roof, glass bursting in slow motion, then full speed. | "1943" |
| B11 | And he lived | Station floor, dust and falling glass, gloved fingers move. No injury shown. | "ALAN MAGEE" |
| B12 | But... coming | Look up from the floor through the hole in the roof to the sky. | |
| B13 | You will | A tiny figure is falling in that sky. Rush up to it and into B1's exact pose. | Clock snaps to 1:20 |

## Facts
Model: `scripts/fall_model.py` (standard atmosphere, 22,000 ft, sea-level terminal speed 170 mph feet-first and 120 mph spread). These are calculations, not measurements.

| Claim | Status |
|---|---|
| Eighty seconds to the ground | Model: 81 s feet-first (77-85 s for 180-160 mph). **Spread from the start would be 110 s**, so B1-B5 must show a feet-first fall. |
| "Sixty seconds", 200 mph | Model: 219 mph at 20 s elapsed (208-229) |
| You start slowing down; the air is thicker | Model: peak 220 mph at 23 s, then falling all the way down. Air thickens towards the ground. The slowing is slight until you spread out. |
| Spreading cuts the impact in half | Model: 173 to 121 mph, which is 49% of the impact **energy** (44-56%). The speed itself drops only 30%. |
| The clock gains 20 s | Model: +20.6 s when spreading at 30 s. The clock goes from 0:51 to 1:11. |
| Never aim for water | Jim Hamilton (Free Fall Research) told NPR that snow, power lines and rooftops may be better options. A 1965 FAA study of 44 survivors put the limit at about 100 ft/s feet-first; you arrive at about 177 ft/s. |
| You need something that breaks | Magee's glass roof; Vulović's trees and snow. Stopping over a longer distance means less force. |
| Aiming at all | Today I Found Out: a skilled skydiver can travel up to about a mile sideways per mile fallen. An untrained person would manage far less. |
| Four miles up | 22,000 ft = 4.2 miles (Wikipedia). His bomb group's newsletter says 20,000 ft = 3.8 miles. |
| Magee fell through a glass roof and lived | Wikipedia and the 303rd Bomb Group. Saint-Nazaire station. |
| He was unconscious | Both sources. Wikipedia: blacked out from lack of oxygen before leaving the aircraft. Bomb group: lost consciousness while falling. Never say he steered or spread out. |

Sources: [Wikipedia](https://en.wikipedia.org/wiki/Alan_Magee), [303rd Bomb Group](https://www.303rdbg.com/magee.html), [NPR](https://npr.org/sections/health-shots/2018/08/24/641395468/surviving-a-big-fall), [Today I Found Out](https://todayifoundout.com/?p=53000), [FAA 1965](https://www.faa.gov/data_research/research/med_humanfacs/oamtechreports/1960s/1965/196512)

## Care points
- He was badly hurt: many broken bones and a nearly severed arm. Say so in the description. Seven of his crew died, so no jokes about the crash.
- Almost nobody survives a fall like this. Say that in the description too.
- No swastikas, and no cereal-brand nose art on the bomber.
- Keep it a fall from an aircraft. No buildings or ledges, and no jumping.

## Packaging
- **Cover:** your boots over the coast, big "1:20", no other text.
- **Pinned comment:** "Did you spot the glass roof in the first second?" It sends people back to the start.
