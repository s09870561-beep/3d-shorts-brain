# 01 Topic: Jackson bullet, but told as a gun duel (2026-12-22)

## Scores (1-5 per column, 30 is the maximum)

| Topic | Frame 1 | Title | Lane | Saturation | Story | Build | **Total** |
|---|---|---|---|---|---|---|---|
| **A′ Jackson duel: "he let the best shot fire first"** | 5 | 4 | 5 | 4 | 5 | 4 | **27** |
| C WWI dummy head | 4 | 4 | 5 | 5 | 4 | 4 | 26 |
| B Sniper aims at empty ground | 5 | 3 | 5 | 4 | 2 | 5 | 24 |
| A Why doctors leave the bullet in (current draft) | 4 | 5 | 4 | **2** | 3 | 4 | 22 |
| D WWI tree | 3 | 3 | 4 | 4 | 3 | 4 | 21 |
| E Fish hook | 5 | 4 | 3 | **1** | 3 | 5 | 21 |
| F Project Pigeon | 3 | 3 | 4 | **1** | 4 | 3 | 18 |

## Saturation check (yt-dlp titles of all 4,361 Zack D. Films Shorts and youmadeit3d's 41 Shorts, plus YouTube and web search, 2026-12-22)

- **Red flag for the current draft: Zack's "The Man Who Coughed Up A Bullet" has 72.4 M views (posted 2025-09-29, id `XQq84f27guE`).** From its captions: *"doctors said it was too close to his heart and lungs to remove, so they just left it in… it sat in his chest for decades."* That is the hook of our draft, almost word for word. Zack also has "Bullet Extraction In The Civil War" (7.8 M, 2024-11) and "He Lived 40 Years With A Toy In His Lung".
- **A pattern that may explain the scope result:** Zack posted Hathcock as "The Bullet That Went Through A Scope" (18.9 M, 2025-09-17). Every reel we made on a story a big channel had already done landed at 75-76 %: Lucas, cactus, veins, and now scope at 76.1 %. Stitches (80.0) is the only exception.
- **Fish hook is dead:** Zack has "How To Remove A Fishhook" (30.3 M, 2024-05) and "Removing A Fish Hook From Your Lip" (9.1 M, 2024-11).
- **Pigeon is dead:** Zack has "How Pigeons Were Almost Used In War" (10.2 M, 2026-01-26).
- **The Jackson duel is open in Shorts.** Zack, youmadeit3d and Moodie have no Jackson or Dickinson title. The only videos are long-form: PowerfulJRE (1.96 M), American Heroes Channel (136 k), KET (66 k), and others under 20 k.
- **Dummy head and the tree are open in Shorts.** Only tiny long-form channels (under 500 views) have covered them, plus Simple History's "Fake Trees", a long-form video with 4.5 M views. The tree fits youmadeit3d's "person inside an object" format, so they could get there first.
- **Limits of this check:** `ytsearch` doesn't separate Shorts from long videos. Moodie's handle returns 404, so I used `outlier_scan_2026-12-21/moodie.json` for Moodie. TikTok was not checked.

## Verdict

**The winner is A′: keep Andrew Jackson, but tell it as a gun duel, not a medical explainer.** The current draft opens on the premise Zack already took to 72 M, and its joint/lead beat (14-19 s) has nothing to do with Jackson, whose bullet wasn't in a joint. The duel angle fixes both problems:
- **Frame 1 is the sniper frame,** the only frame 1 that has passed 84 %: one ball fills the lens and flies at *your* chest.
- **The title is a paradox everyone gets:** in a duel, you shoot first.
- **It stays in the war/gun lane** (5 M+ ceiling) instead of the body lane (~2.5 M ceiling).
- **The story is the strongest of all the options.** He chose to take the best shot's bullet (the clever, low-tech, "not a mistake" fix), wore a coat too big for him, and the bullet hit next to his heart without dropping him. His pistol stuck at half-cock, he re-cocked and killed Dickinson, and the doctors left the bullet in for 39 years. Reveal: he's on your $20 bill. "Doctors left it in" becomes the payoff, not the hook.

**The runner-up is C, the WWI dummy head.** It has a real paradox ("a perfect headshot that kills the sniper"), a clever trick (line up the two holes through the periscope), zero saturation, and it reuses the trench kit. It loses to A′ because the bullet hits a dummy, not *you*, and Hesketh-Prichard is not a famous reveal.

**Empty ground (B)** is the cheapest build, but it has no named person or reveal, it reuses our own title shape, and snow sniper and scope are already filling the sniper lane this week.

**What would make me switch:**
1. If scope reads ≥ 80 % at 48 h on 12-23, sniper lane + calm hook works even on a story Zack already did. Then B becomes co-winner, because it's the fastest to build.
2. If the "let him fire first on purpose" plan can't be confirmed in a second source, go back to A, but cut the joint beat and open on something other than "too close to the heart, so they left it".
3. If any big channel posts the Jackson duel before we ship, switch to C.

## Winner package

**Titles (best first):**
1. **Never Shoot First in a Duel** (6 words; a paradox about a rule everyone "knows")
2. He Let the Best Shot Fire First
3. Why Doctors Left a Bullet in a President

**Frame-1 ideas (object acts, camera holds, hook_motion ≤ 8):**
1. A round lead ball fills ≥ 60 % of the frame width and drifts slowly toward the lens. Behind it, soft and far away, a small grey puff of muzzle smoke against a pale dawn sky. Caption on frame 1: "This". First line: *"This bullet is aimed at your heart. And you're going to let him fire first."*
2. Your-eye view down your own chest: an oversized dark coat, a brass button, and the ball coming in and striking just beside the button, so the injury happens on you in frame 1. The button deflection is unsourced, so the picture must not claim it.

**Facts to verify before scripting:**

| Claim | Status |
|---|---|
| Jackson chose to let Dickinson fire first, then aim | Stated by the [LoC blog](https://blogs.loc.gov/law/2015/04/frontier-racing-and-injured-pride-the-duel-between-andrew-jackson-and-charles-dickinson/) and [Wikipedia](https://en.wikipedia.org/wiki/Charles_Dickinson_(historical_figure)) (Jackson with Overton). Needs one book or Hermitage source |
| Dickinson's reputation as a shot | LoC: "a formidable marksman". "Best shot in the country" comes from a 1920 county history (via Wikipedia). Avoid the "killed 26 men" myth |
| Coat too large for him | LoC states it. Wikipedia: "some claim". Script with soft wording, or show it without saying it |
| Distance ("eight paces / 24 ft") | Unverified. Leave it out unless sourced |
| Broke ribs, lodged inches from the heart; too close to remove | Wikipedia; History.com says "next to his heart" ([link](https://www.history.com/this-day-in-history/may-30/andrew-jackson-kills-charles-dickinson-in-duel)) |
| Pistol stopped at half-cock, he re-cocked and fired | LoC and History.com |
| Where Dickinson was hit | **Sources conflict:** LoC says abdomen, Wikipedia says chest. Script "shot him dead", without a location |
| Carried the bullet until his death in 1845 (39 years) | Matches the dates; it caused him chronic pain (History.com). Never say it was harmless |
| Jackson still on the $20 | Check on posting day |
| Optional: elevated lead in his hair (1815: ~130 ppm) | [JAMA 1999, PubMed 10450719](https://pubmed.ncbi.nlm.nih.gov/10450719/). The link to the bullets is **not proven**, so don't claim the bullet poisoned him |

Also checked: the dummy-head mechanics (Clarkson-made heads, a smoking tube, lining up the back hole, front hole and periscope) are confirmed by the [Western Front Association](https://www.westernfrontassociation.com/world-war-i-articles/2008/october/hesketh-vernon-hesketh-prichard-and-the-british-school-of-sniping-on-the-western-front/). That keeps the runner-up ready.
