# VEST: script v1 (2026-12-17)

**Title:** What a Bulletproof Vest Doesn't Stop
**Alt titles:** "A Bulletproof Vest Still Hits You" / "This Vest Stopped the Bullet. Not the Punch."
**Format:** about 36 s, 1080 x 1920. Plan slot: Sat 12-19, slot 2 (`reference/channel_analytics/CONTENT_PLAN_2026-12-18.md`). Built on this PC with the bullet kit (sniper/sky-bullet bullet, Eric rig).
**Gate rules it must pass (plan section 2):** a small familiar object right at your body on frame 1 (bullet tip into vest on a chest); danger + "you" + a number in the first line; a myth/paradox (it stopped the bullet but still hurts you); a real famous reveal (Richard Davis, 192 shots).

## Voice-over

**HOOK (separate energetic take: stability 0.5, `[energetic, punchy, gripping storyteller]`):**
> This vest just stopped a bullet. And it can still punch four centimetres into your chest.

**BODY (calm Lawrence v4 recipe):**
> It hits at fourteen hundred kilometres an hour.
> Kevlar, pound for pound five times stronger than steel, catches it like a net.
> The tip squashes flat, so it can't slip through, and the layers spread the hit.
> But the push doesn't vanish. The vest bulges into you.
> Officers walk away bruised, sometimes with broken ribs... but they walk away.
> The man who invented it proved it himself.
> Richard Davis, a pizza delivery man, put one on... and shot himself. A hundred and ninety-two times.

(v1 had 127 words / ~43 s; cut to ~100 words / ~35 s. The "test rules allow 4.4 cm" line was cut: the hook already says it, and beat 7's clay-test picture now plays under "The vest bulges into you.")

## Beat sheet (story intent; the shot table comes next)

| # | Line | Picture | Job |
|---|---|---|---|
| 1 | "This vest just stopped a bullet." | Frame 1: the copper tip is already a hand's width from a dark vest on a man's chest, travelling; it hits on "stopped" (~0.4 s), and the fabric cones in around it. | Action on frame 1, object on the body |
| 2 | "And it can still punch four centimetres into your chest." | Cutaway through vest and chest: the bulge pushes into skin and ribs; a yellow "4 cm" bracket grows with it. | You + number + danger |
| 3 | "fourteen hundred kilometres an hour" | Rewind a few frames; side-tracking with the bullet, "1,400 km/h" pop. | Make speed visible |
| 4 | "Kevlar ... catches it like a net" | Macro of the woven yarns stretching like a trampoline net, threads glowing where they take load. | Hidden mechanism |
| 5 | "The tip squashes flat ... spread the hit" | The bullet mushrooms; a ring of pale-blue arrows spreads outward through the layers. | The "not a mistake" twist: the flattening is the vest working |
| 6 | "that push doesn't vanish ... bulges into you" | Back to the cutaway: the back face bulges, ribs flex. | Payoff of the hook |
| 7 | "The test rules allow four point four centimetres." | Lab clay block behind a vest, the dent measured with a gauge, "44 mm". | Real proof |
| 8 | "hammer blow ... broken ribs ... they walk away" | A hammer ghost hits the same spot; one rib cracks (non-graphic); the officer stands back up. | Stakes, relief |
| 9 | "The man who invented this vest proved it himself." | Grainy 1970s look: a backyard, a man in a vest, a revolver. | Set up the reveal |
| 10 | "Richard Davis ... shot himself. A hundred and ninety-two times." | He fires into his own vest; a tally counter rolls to "192"; the last hit matches frame 1's impact (loop). | Famous real reveal + loop |

**Hook check:** contact sheet of the first 120 frames before rendering more. Keep it bright (luma about 0.5); no gore (bruise colour, a cracked rib in the cutaway, no blood).
**Reuse:** sniper/sky-bullet bullet model and shader, sub-frame motion-blur pipeline, Eric rig (the vest is a downloaded asset), body cutaway materials from the stitches/skin sets.

## Fact table

| Claim in VO | Source | Status |
|---|---|---|
| Can push 4.4 cm into you; "the test rules allow four point four centimetres" | NIJ Standard-0101.06 (2008), sec. 7.8.8: backface signature in the clay backing ≤ 44 mm (1.73 in) for fair hits, never over 50 mm. The 44 mm limit dates from NIJ 0101.01 (1978), based on Army blunt-injury research. https://www.nist.gov/system/files/documents/oles/ballistic.pdf , https://www.ojp.gov/pdffiles1/nij/247281.pdf | ✅ (the clay stands in for the torso, hence "can") |
| 1,400 km/h | NIJ 0101.06 test round for level II: 9 mm FMJ RN at 398 m/s (= 1,433 km/h) | ✅ check the level II table in the PDF before the VO lock |
| Kevlar is pound for pound five times stronger than steel | DuPont: "five times stronger than steel on an equal-weight basis" | ✅ (DuPont's own claim) |
| Tip squashes flat, layers spread the load | Standard soft-armour mechanism: the yarns stretch and the bullet deforms, which spreads the load over more fibres (NIJ body armor guide) | ✅ |
| Officers bruised, sometimes broken ribs, walk away | NIJ "Medical Management Guidelines for Impacts to Body Armor": behind-armor blunt trauma; usual findings bruising, haematoma, rib fractures. https://nij.ojp.gov/topics/articles/medical-management-guidelines-impacts-body-armor | ✅ |
| Richard Davis, pizza delivery man, survived a shootout | Detroit, 1969: robbed during a pizza delivery, he exchanged fire and was wounded; founded Second Chance Body Armor and made the first commercial concealable soft vest. https://en.wikipedia.org/wiki/Second_Chance_(body_armor) , https://jalopnik.com/how-the-shooting-of-a-detroit-pizza-delivery-man-led-to-1848452514 | ✅ |
| "The man who invented this vest" | Davis is widely credited with inventing the modern concealable soft vest (Second Chance). Kevlar itself was invented by Stephanie Kwolek at DuPont (1965), so the line says "this vest", not "Kevlar". | ✅ wording |
| Shot himself 192 times | 2022 documentary *2nd Chance* coverage: "shot himself 192 times" (other outlets: "more than 190", "nearly 200"). https://www.ladbible.com/entertainment/richard-davis-2nd-chance-documentary-600660-20221205 | ✅ |

## Next steps
1. VO: 3 hook seeds (stability 0.5) × 3 body seeds (0.75), spliced; I pick by ear-proxy + Whisper check, the user can overrule (they delegated the gates).
2. Lock the VO → shot table timed to it → build in Blender with the bullet kit → half-res check of the first 120 frames → full render overnight → sound + captions.
