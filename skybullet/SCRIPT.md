# SKY BULLET — script v1 (DRAFT, not locked)

**Working title:** Why a Bullet Fired Into the Sky Comes Back for You
**Alt titles:** "This Bullet Comes Back in 49 Seconds" / "Never Fire a Gun Into the Sky"
**Format:** about 38 s, 1080 x 1920, follow-up to Sniper (6.3 M views, 84.6 % stayed). The goal is at least 80 % stayed (see `.claude/lessons/reference-channel-analytics.md`).
**Formula kept from Sniper:** "you" + a number in the first 5 words; an on-screen flight clock; invisible physics drawn in 3D; one counter-intuitive line; copper bullet against a bright sky; a loop ending.

## Voice-over (112 words)

**HOOK (separate energetic take: stability 0.5, `[energetic, punchy, gripping storyteller]`):**
> You fire one bullet straight up. Forty-nine seconds later, it comes back for you.

**BODY (calm Lawrence v4 recipe):**
> It climbs almost three kilometres... and stops dead.
> Still spinning, it can't turn around, so it falls backwards.
> The air brakes it to just over three hundred kilometres an hour.
> That's the lucky shot.
> Tilt the barrel, and it never stops. It flies point first, up to three kilometres, onto someone who never saw the gun.
> One New Year's in Puerto Rico, they hit nineteen people. One died.
> In 1919, the US Army tested this in Miami. Over five hundred shots, straight up. Two splashed into a bucket beside the gun.
> The soldiers? Sitting under a steel roof.

Estimated length: hook about 3.5 s + body about 34 s (calm read about 2.8 words/s) = **about 38 s**. Re-check the word count after edits.

## Beat sheet (story intent, not a shot table; the shot table comes after the script is approved)

| # | Line | Picture idea | Job |
|---|---|---|---|
| 1 | "You fire one bullet straight up." | Frame 1: the muzzle flash is already blooming. A hand fires a rifle up from a sunny rooftop celebration (confetti, balloons). The copper tip fills the lens by word 4, then rips up past the balloons. | Action on frame 1 |
| 2 | "Forty-nine seconds later," | A flight clock slams in (00.0, running fast). The camera rides beside the bullet into a bright blue sky. | Number + countdown |
| 3 | "it comes back for you." | Whip down to the shooter's face, still looking up, then a cut to a dot in the sky turning toward him. | Open loop: will it hit him? |
| 4 | "climbs almost three kilometres... and stops dead" | Altitude ladder drawn in 3D (rooftop → tower → clouds, "2.7 km"). The bullet slows to a dead hang, the clock still ticking, a silence beat. | Make the height visible |
| 5 | "Still spinning... falls backwards" | Macro: rifling spin lines glow, a gyro ring is drawn around the bullet, and it drops tail-first. | Counter-intuitive visual |
| 6 | "air brakes it to just over 300 km/h" | Pale-blue drag arrows push up against a yellow gravity arrow until they balance; speedometer freezes at "330 km/h". | Terminal velocity made visible |
| 7 | "That's the lucky shot." | Hard sound drop; the base-first bullet thuds into a wooden plank (shallow dent). | Twist set-up |
| 8 | "Tilt the barrel... never saw the gun." | Rewind: the barrel tilts, and a long ghost arc sweeps over the city, point first the whole way. A "3 km" bracket. It ends on an unaware person at a distant street party. | Payoff of the danger |
| 9 | "One New Year's in Puerto Rico... One died." | Map pin over San Juan at night with fireworks (keep it bright: lit city), and a yellow "19" stat pop. | Real stakes |
| 10 | "In 1919, the US Army... Miami" | Sepia-to-colour transition: a 10-ft wooden platform standing in calm shallow water, a machine gun pointed straight up, a rowboat. | Famous real reveal |
| 11 | "Over five hundred shots... bucket beside the gun." | Splashes ring the platform; two bullets plop into a water pail beside the tripod. | Charm beat (real) |
| 12 | "Sitting under a steel roof." | Pull back: soldiers crouched under a thin armour plate, one bullet clangs off it, and the clang throws the bullet back up into the sky. That matches frame 1's upward bullet (loop). | Clever low-tech fix + loop |

**Hook check (per `feedback-hook-needs-action`):** something happens on frame 1, every phrase is acted out, the situation changes about every second, and it ends on an open loop (a bullet turning toward the shooter). Make a contact sheet of the first 120 frames before rendering more.
**Look:** daytime and bright (luma about 0.5), copper about 10 % of the frame against muted sky and roofs. Puerto Rico is the only night beat, so keep it lit.
**Reuse:** Sniper bullet model and shader, flight-clock overlay, sub-frame motion-blur pipeline; sky and clouds from the meteor reel.

## Fact table

| Claim in VO | Source | Status |
|---|---|---|
| Returns in 49 s (.30-'06 Service 150 gr, 2,700 ft/s) | Hatcher's Notebook, ch. "Bullets From the Sky", p. 516: "took 49.2 seconds to return" (the OCR shows 40.2, but the book's own maths, 40.8 s = 83 %, gives 49.2) | ✅ |
| Climbs almost 3 km | Hatcher p. 513: the British/German figure is about 9,000 ft (2.74 km), and Hatcher's .30 calculation is also about 9,000 ft | ✅ (≈2.7 km) |
| Still spinning, comes down base first | Hatcher p. 516: "it is still spinning, and if it is stable and well balanced, it will come down base first"; p. 514: the Service bullet "came down base first (as that bullet usually does)" | ✅ |
| Just over 300 km/h | Hatcher p. 515: return velocity "about 300 feet per second" = 91 m/s = 329 km/h; the terminal speed is the same however high it goes | ✅ |
| "That's the lucky shot" | Hatcher p. 515: energy about 30 ft-lb vs the Army's 60 ft-lb for a disabling wound, so "cannot be considered lethal" by that standard. Modern forensic sources: skin is penetrated at 45-60 m/s, so a base-first hit can still wound. "Lucky" is relative, not "safe". | ✅ wording |
| Tilted, it never stops, stays point first | Physics: an angled shot keeps its horizontal speed, so there is no hang at the top. Hatcher p. 516 (shells): below about 85° elevation, air keeps them point forward. p. 513 (Tippins): there is a critical angle where base-first vs point-first is a toss-up. Forensic articles: a nose-first landing keeps a higher, lethal speed. | ✅ (moderate tilt) |
| Lands up to 3 km away | Hatcher p. 25: extreme range of the 1906 .30-'06 bullet is 3,400 yd = 3.1 km | ✅ |
| Puerto Rico, New Year's night, 19 hit, 1 died | CDC MMWR 53(50), 2004: Dec 31 2003 – Jan 1 2004, "probable celebratory gunfire" caused 19 injuries, 1 fatal. (The police "lost bullet" class does not separate falling from stray bullets, so the VO says "they" (bullets fired into the sky), never "falling bullets".) | ✅ |
| 1919, US Army, Miami | Hatcher p. 513: the Ordnance ballistic station under Lt. Col. Glenn P. Wilhelm ran "at Miami, Fla., in the fall of 1919; and at Daytona Beach, Fla., in 1920"; the vertical firing was done at both | ✅ |
| Over 500 shots, platform | p. 514: "Out of more than 500 shots ... only 4 shots hit it, and one more fell into the boat"; the platform was about 10 ft square, in the shallow water of an inlet | ✅ |
| Two in a bucket beside the gun | p. 514: "Two more bullets struck in a pail of water beside the machine gun" | ✅ |
| Steel roof over the soldiers | p. 514: "a shield of thin armor plate over the heads of the men at the gun" | ✅ (armour plate = steel) |

**Spare facts (if a line needs replacing):** winds aloft often blow the opposite way to ground wind, so Daytona lost every bullet until they used sounding balloons (p. 514/518). A British boatman wore a directory on his head for protection (p. 513). A .50-cal falls at about 500 ft/s (p. 515).

**Primary source text:** `_temp/hatcher_dl/hatcher.txt`, lines 34080-34480 (archive.org djvu text of Hatcher's Notebook; scratch file, do not commit).

## Next steps
1. User approves or edits this script.
2. VO: hook take + calm body take, picked by ear (VOICEOVER_RECIPE.md), then lock.
3. Shot table → "Approved" gate → build.
