# Why Doctors Leave the Bullet In: script v1 (DRAFT, VO not generated yet)

Picked 2026-12-22 from `reference/channel_analytics/NEXT6_2026-12-21.md` (#2) after the retention read (`RETENTION_2026-12-22.md`).

**Why this one:** it combines both lanes that have broken out here: a bullet (sniper, 8.7 M) and something happening inside *your* body (splinter 2.5 M, stitches 492 k). The title is a myth about something everyone "knows" from movies, the same shape as "Stitches Don't Actually Heal You". The ending names something everyone has seen: the $20 bill.

**Title:** Why Doctors Leave the Bullet In (6 words, no hashtags)

## Voice-over (~96 words, target 32-35 s)

Hook take (energetic, separate take, see `.claude/lessons/feedback-hook-needs-energy.md`):
> This bullet is two inches from your heart. And the surgeon is going to leave it there.

Body take (calm Lawrence v4, `VOICEOVER_RECIPE.md`):
> In movies, they dig it out. In real life, digging can do more damage than the bullet.
>
> So your body seals it off, in a pocket of scar tissue.
>
> Unless it's in a joint. Then it has to come out. Joint fluid slowly dissolves lead, straight into your blood.
>
> One man carried a bullet like this for thirty-nine years. He got it in a duel, killed the man who shot him, and became president.
>
> He's on your twenty-dollar bill.

## Rules this reel must pass (from the 12-21 and 12-22 analytics)

1. **Frame 1:** the lead ball fills at least 50 % of the frame width, against a plain white linen shirt, already moving. The camera is almost still: `hook_motion.py` ≤ 8 over the first 2 s. Real-world look until ~4 s: no cutaway or diagram before then.
2. **First words name the object:** "This bullet". The caption on frame 1 is "This".
3. **No cliff at 4-8 s:** the question "why leave it?" stays open until ~8 s. The answer comes only on "In real life". Measure on the preview: no 2-second window may lose more than ~12 points.
4. **No tail:** the reel ends on "twenty-dollar bill" plus ≤ 0.3 s, and the picture loops into frame 1 (the bill portrait's chest becomes the bullet). End drop in the last 2.5 s must be ≤ 2 points (sniper 0, DNA lost 17).
5. Check the title and the first line before building anything: they must be a surprise about something everyone already knows. That's the only question to ask.

## Beat sheet

| Time | Beat | Picture |
|---|---|---|
| 0-2 s | Threat + number | Lead ball fills the lens, drifts into a white shirt over a chest, punches through on "heart" |
| 2-4 s | Paradox | Steel forceps come in toward the hole, stop, and pull back on "leave it there" |
| 4-9 s | Myth vs reality | Forceps dig in. Push through the wound into the chest cutaway on "In real life": muscle tears around the forceps |
| 9-14 s | Clever body fix | The ball sits by the beating heart between ribs. A pale scar capsule grows over it in time-lapse |
| 14-19 s | Twist | Fly down the leg to a knee cutaway: a lead fragment in the joint, grey threads leak into a vessel |
| 19-27 s | Real story | 1806 duel: smoke from the other pistol, the man stands with a hand on his chest, fires back. "39 YEARS" pop |
| 27-32 s | Reveal + loop | Rise into the portrait on a $20 note, push into his chest, the ball appears, loop to frame 1 |

## Fact table

| Claim | Status | Source |
|---|---|---|
| Surgeons usually leave bullets that aren't in a joint; that's the standard of care | Confirmed | [PMC1352636](https://pmc.ncbi.nlm.nih.gov/articles/PMC1352636), [PMC5353372](https://pmc.ncbi.nlm.nih.gov/articles/PMC5353372) |
| Digging can do more damage than the bullet | Supported (removal is surgery with its own risk; fragments are usually harmless where they lie). Wording kept soft: "can do more damage" | same |
| The body walls a bullet in soft tissue off in scar tissue (encapsulation) | Confirmed | [PMC3825878](https://pmc.ncbi.nlm.nih.gov/articles/PMC3825878) |
| Bullets in a joint are removed; joint (synovial) fluid dissolves lead into the blood | Confirmed: removal indicated for fragments in a joint, the palm or the sole | [PMC5353372](https://pmc.ncbi.nlm.nih.gov/articles/PMC5353372), [PubMed 28290970](https://pubmed.ncbi.nlm.nih.gov/28290970) |
| "Two inches from your heart" | Generic "you" scene, not a claim about Jackson. Jackson's wound is usually reported as "a couple of inches from the heart" | [History.com](https://www.history.com/this-day-in-history/may-30/andrew-jackson-kills-charles-dickinson-in-duel) |
| Jackson duel, 30 May 1806, Kentucky; Dickinson fired first; Jackson fired back and killed him | Confirmed | History.com, [LoC blog](https://blogs.loc.gov/law/2015/04/frontier-racing-and-injured-pride-the-duel-between-andrew-jackson-and-charles-dickinson/) |
| The bullet stayed in his chest for the rest of his life (died 1845 = 39 years) | Confirmed | History.com, [Smithsonian](https://www.smithsonianmag.com/history/bang-bang-youre-dead-144165568/) |
| He became president (1829-1837) and is on the US $20 bill | Confirmed (still on the $20 as of Dec 2026; check again on posting day) | — |
| **Dropped:** "he wore a baggy coat to hide his heart" | Sources say only "some believe": not in the VO | Wikipedia |
| Note: the bullet *did* trouble Jackson (abscesses, pain) | Not in the VO; the VO doesn't claim the bullet was harmless to him, only that he carried it | historycollection.com |

## Picture notes

- Showing a $20 note in a video is allowed. Keep it clearly a 3D prop (one side, never shown at real size flat to the screen), or use the public-domain Jackson portrait inside a note-shaped frame.
- No gore. The style should be as clean as splinter and stitches: red muscle, no blood spray.
