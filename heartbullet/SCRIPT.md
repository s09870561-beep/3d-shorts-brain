# Why the Winner Let Him Shoot First: script v2 (LOCKED BY SHOWRUNNER 2026-12-22, VO not generated yet)

Supersedes the medical draft "Why Doctors Leave the Bullet In" (script v1). That draft is in git history; `SHOT_TABLE_v1.md` and `vo_tts_v1.txt` are kept in the folder but are **superseded**. Reasons in `writers_room/05_decisions.md`.

- **Story:** Andrew Jackson vs Charles Dickinson, 30 May 1806, Logan County, Kentucky. "You" are Jackson; the name comes only in the last line.
- **Lane:** gun true story (the only lane with 5 M+ hits). **Saturation:** no Jackson/Dickinson Short on Zack D. Films (4,361 titles), youmadeit3d or Moodie as of 2026-12-22 (`writers_room/01_topic.md`). Re-check on posting day.

## Title (7 words, no hashtags)
**Why the Winner Let Him Shoot First**

## Frame 1 (one still, sound off)
Dickinson's flintlock duelling pistol, three-quarter front, **in the act of firing** in extreme slow motion over a clean, bright morning sky. Muzzle at screen-right, lock and pan facing the camera, his hand and cuff leaving the left edge. The lead ball is a dark disc on the orange flame tip, coming at the lens. Full spec in `SHOT_TABLE_v2.md` (S01 notes).

## Voice-over (95 words: hook 16 + body 79; estimate 32-33.5 s, about 980 frames)
Counted with a regex counter (hyphenated words = one word). TTS files: `vo_hook.txt` (energetic take) and `vo_body.txt` (calm take, the hook words included as a run-in for the splice).

**Hook (energetic take, stability 0.5):**
> This pistol gets one shot at your heart. And you're going to let him fire first.

**Body (calm Lawrence v4, stability 0.75):**
> Twenty-four feet.
>
> Shoot before the word, and your own friend shoots you down.
>
> At the word fire, shoot whenever you like.
>
> He's an expert shot.
>
> Fire. His bullet cracks your ribs, beside your heart.
>
> You don't fall.
>
> Going second was never a mistake. Now you shoot whenever you like.
>
> Your pistol doesn't fire. You pull the hammer back, and kill him.
>
> This bullet stays in your chest for thirty-nine years.
>
> You're Andrew Jackson. The face on the twenty-dollar bill.

**Take rules:** in the hook take, "heart" must end by **2.0 s** and "first" must start at about 3.8-4.2 s; stress on "one" and "first". Pauses trimmed to 0.17-0.32 s so the first 18 s hold under ~2 s of silence (the boom after "first" and the cut after "feet" cover the gaps). Never speed the voice past 1.10x. If the finished VO runs over 34 s, cut "Now" first (94 words); do not touch the last four lines. The file ends ~0.25 s after "bill".

## Beat sheet (frames are provisional at 30 fps; re-time everything to the locked WAV)

| # | Line | Key word ≈ frame | Picture on the key word | Caption / graphic |
|---|---|---|---|---|
| H1 | This pistol gets one shot at your heart. | This f1 / one f28 / heart ≤ f60 | f1: ball already out of the muzzle at ~7 % width, flame opening, embers hanging, pan smoke curling. "one": the ball's tail clears the crown, the flame closes into a ring. "heart": the dark ball sits on the hottest part of the flame; its sprue catches the sun; one heartbeat thump. | Captions start "This → Pistol". No stat pop. |
| H2 | And you're going to let him fire first. | let ≈ f80 / fire ≈ f105 / **first f121** | The smoke vortex ring opens around the ball like a target; the ball grows to ~22 %. **"first": time snaps to real speed**: the boom, the ball streaks out lower-right past the lens, smoke blooms (≤ 35 % of the frame), the pistol kicks ≤ 6°. **No thud, no frame dip**: you can't tell yet if it hit you. | none |
| B1 | Twenty-four feet. | Twenty-four ≈ f140 / **feet ≈ f156** | On the same locked camera the shot **rewinds**: smoke inhales, the ball streaks back into the muzzle, the frizzen closes, the pistol tips down to "pointing straight down" out of the bottom of frame. **First cut on "feet" (never before f154):** boot-level wide down the 24 ft line under tall poplars; a yellow 3D bracket draws on the grass from your boot to his peg in ≤ 12 f and fades by f200. | **24 FT** (top slot, with the bracket, never over the pistol close-up) |
| B2 | Shoot before the word, and your own friend shoots you down. | before ≈ f180 / friend ≈ f235 / **down ≈ f257** | Your hanging pistol twitches up 2 cm; the camera cranes up to Overton beside you; his eyes snap to your pistol, his own pistol rises and settles on the lens (2 f overshoot, hammer click). | **RULE 1** on "down" |
| B3 | At the word fire, shoot whenever you like. | fire ≈ f296 / **whenever ≈ f316** | Overton lowers his gun and turns to the field; an eased 1 s swing lands down the line on Dickinson at the far peg. Overton's hand rises on "fire" (no shout here). On "whenever", Dickinson's fingers flex on the grip. | **RULE 2 / WHENEVER YOU LIKE** |
| B4 | He's an expert shot. | **expert ≈ f372** | Push-in and zoom to Dickinson (≥ 45 % of frame height); his eyes lift to your chest; a pale-blue swing arrow draws from his lowered muzzle up to the lens. | pale-blue arrow |
| B5 | Fire. His bullet cracks your ribs, beside your heart. | **Fire ≈ f401** / cracks ≈ f435 / heart ≈ f482 | "Fire." is Overton's shout (off-frame). Dickinson's arm snaps up along the arrow, flash at f408, **cut on impact f410**: a dust puff jumps off your coat. A cutaway window irises open: the ball breaks a rib and stops against the ribs and breastbone, **beside** the heart with a clear gap of tissue (never in or around it). The heart pounds once on "heart". | none |
| B6 | You don't fall. | **fall ≈ f514** | The window closes; pull back and down: you stand straight, left arm pressed across your chest, loose coat buttoned. Breathing. | none |
| B7 | Going second was never a mistake. Now you shoot whenever you like. | **mistake ≈ f577** / whenever ≈ f619 | Eased orbit round your head turn to an over-the-shoulder on Dickinson: he recoils a pace, **Overton** steps in with his hand on his own pistol and Dickinson goes back to the peg. Peach outline on his empty, smoking pistol on "mistake". Your pistol rises slowly into the foreground. | Peach outline; **RULE 2 / WHENEVER YOU LIKE** returns, identical |
| B8 | Your pistol doesn't fire. You pull the hammer back, and kill him. | Your ≈ f660 (cut) / **doesn't ≈ f680** / back ≈ f736 / **kill ≈ f757** | **Cut** to a side macro: finger, trigger, the clean muzzle. The finger squeezes: nothing (no spark, no smoke, 8 f of total silence). The thumb drags the hammer into frame from above; it locks with a click. Continuous pull back to an over-the-shoulder; your flash on "kill"; Dickinson reels into his friends' arms behind the smoke, soft, no wound. Smoke fills the frame. | none |
| B9 | This bullet stays in your chest for thirty-nine years. | bullet ≈ f790 / **thirty-nine ≈ f837** | Fly-through out of the smoke into the chest window: the heart beats beside the ball. The counter runs and **lands on "thirty-nine"**; the sky beyond the window time-lapses; your temple hair at the frame top turns white. | **1806 → 1845**, landing on **39 YEARS** |
| B10 | You're Andrew Jackson. The face on the twenty-dollar bill. | **Jackson ≈ f891** / **bill ≈ f962** | Pull back through the coat into macro wool; the wool hatch becomes the engraving hatch; the engraved face lands on "Jackson" (first time we see his face). Pull back to a stylised one-sided $20 in your hand against the f1 sky, the ball pressed into the **sitter's left breast (viewer's right of centre)**. The last 6 frames equal the S01 f1 camera. **End ≤ 0.3 s after "bill"** (≈ f980). | none (the face is the payoff; no triumphant sting) |

**Picture events the detector will count (`cut_count.py`):** cut f156, flash + impact cut f408/410 (one event), cut f660, flash f757. That is **4 events in ~32.7 s (1.2 per 10 s), never more than 2 in any 10 s window, none before 5 s.** The real-speed snap at f121, the rewind, the swing, the orbit, the pull-back, the smoke wipe and the wool-to-engraving crossfade must all measure as **0** events.

## Fact table (only confirmed claims are spoken)

| # | Spoken claim | Status | Source |
|---|---|---|---|
| 1 | "This pistol gets one shot at your heart." | Confirmed: one shot each; Dickinson aimed where he thought the heart was | [Parton, *Life of Andrew Jackson* vol. 1 (1860), p. 300](https://archive.org/details/lifeofandrewjack01partuoft); [Papers of Andrew Jackson, Vol. II](https://trace.tennessee.edu/utk_jackson/5/) |
| 2 | "you're going to let him fire first" | Confirmed, primary (Jackson's own letter: "I reserved my fire") | [Papers II](https://trace.tennessee.edu/utk_jackson/5/); [Parton pp. 296-297](https://archive.org/details/lifeofandrewjack01partuoft); [Miller Center](https://millercenter.org/president/jackson/essays/biography/2); [Nakayama, Am Surg 2018](https://pubmed.ncbi.nlm.nih.gov/30747622/) |
| 3 | "Twenty-four feet." / **24 FT** | Confirmed, primary: signed agreement of 24 May 1806, "the distance shall be 24 feet" | [Papers II](https://trace.tennessee.edu/utk_jackson/5/); Parton "eight paces"; [HistoryNet](https://historynet.com/pistols-at-dawn/) |
| 4 | "Shoot before the word, and your own friend shoots you down." / **RULE 1** | Confirmed, primary: "Should either fire before the word given, we pledge ourselves to shoot him down instantly", signed by both seconds | [Papers II](https://trace.tennessee.edu/utk_jackson/5/) |
| 5 | "At the word fire, shoot whenever you like." / **RULE 2** | Confirmed, primary: "the single word fire … at which they are to fire as soon as they please" | [Papers II](https://trace.tennessee.edu/utk_jackson/5/); Parton p. 296 |
| 6 | "He's an expert shot." | Confirmed | [Miller Center](https://millercenter.org/president/jackson/essays/biography/2) "a crack shot"; [LoC Law blog](https://blogs.loc.gov/law/2015/04/frontier-racing-and-injured-pride-the-duel-between-andrew-jackson-and-charles-dickinson/) "formidable marksman"; Remini (1977) "expert shot" via [Wikipedia](https://en.wikipedia.org/wiki/Charles_Dickinson_(attorney_and_duelist)) |
| 7 | "Fire." (the word, given by Jackson's second) | Confirmed: Overton won the lot and shouted it | Parton pp. 298-299 |
| 8 | "His bullet cracks your ribs, beside your heart." | Confirmed as commonly stated (contemporaries call the wound minor; the wording holds for both) | Parton p. 300 "broken a rib or two, and raked the breast-bone"; [LoC](https://blogs.loc.gov/law/2015/04/frontier-racing-and-injured-pride-the-duel-between-andrew-jackson-and-charles-dickinson/); [History.com](https://www.history.com/this-day-in-history/may-30/andrew-jackson-kills-charles-dickinson-in-duel) "next to his heart" |
| 9 | "You don't fall." | Confirmed | Parton p. 299; [Miller Center](https://millercenter.org/president/jackson/essays/biography/2) "coolly stood his ground" |
| 10 | "Going second was never a mistake." | Confirmed as Jackson and Overton's plan and reasoning | Parton pp. 296-297; [Papers II](https://trace.tennessee.edu/utk_jackson/5/) |
| 11 | "Now you shoot whenever you like." | Confirmed: no time limit after the word; Dickinson ordered back to his mark | Agreement ([Papers II](https://trace.tennessee.edu/utk_jackson/5/)); Parton p. 299 |
| 12 | "Your pistol doesn't fire. You pull the hammer back" | Confirmed in **both** versions (half-cock: Parton, LoC; "snapped but did not fire": Papers II). The dispute stays out of picture and captions | Parton p. 299; [LoC](https://blogs.loc.gov/law/2015/04/frontier-racing-and-injured-pride-the-duel-between-andrew-jackson-and-charles-dickinson/); [Papers II](https://trace.tennessee.edu/utk_jackson/5/) |
| 13 | "and kill him." | Confirmed: mortal wound, he died that night (~9 pm). Never caption "instantly" | Parton p. 301; [Papers II](https://trace.tennessee.edu/utk_jackson/5/) "mortal abdominal wound" |
| 14 | "This bullet stays in your chest for thirty-nine years." / **1806 → 1845**, **39 YEARS** | Confirmed (mainstream): 30 May 1806 to 8 June 1845. The 1832 operation removed the 1813 Benton **arm** ball, not this one. Never call it harmless | [Miller Center](https://millercenter.org/president/jackson/essays/biography/2); [History.com](https://www.history.com/this-day-in-history/may-30/andrew-jackson-kills-charles-dickinson-in-duel); [BJS Academy](https://www.bjsacademy.com/bjs-academy/cutting-edge-blog/presidents-under-the-knife-andrew-jackson) |
| 15 | "You're Andrew Jackson. The face on the twenty-dollar bill." | Confirmed as of 2026-12-22 (Tubman redesign paused). **Re-check on posting day** | [uscurrency.gov $20](https://www.uscurrency.gov/denominations/20); [Daily Record 2026-07-08](https://thedailyrecord.com/2026/07/08/trump-administration-pauses-harriet-tubman-20-bill/) |

**Shown, never said:** Jackson's loose frock coat, buttoned (Parton p. 298; never outline it, never imply it was deliberate); dust off the breast of the coat and his left arm across his chest (Parton p. 299); Overton, hand on his pistol, sending Dickinson back to the mark (Parton p. 299); Dickinson reeling and caught by his friends (Parton); a clearing under tall poplars on a river bottom, bright May morning (Parton p. 298; Papers II); flintlocks only (percussion caps came in the 1820s); the $20 portrait pose from Sully via the 1852 Welch engraving ([U.S. Senate](https://www.senate.gov/art-artifacts/historical-images/prints-engravings/38_00963.htm); [Wikimedia Commons, BEP engraved portrait](https://commons.wikimedia.org/wiki/File:JACKSON,_Andrew-President_(BEP_engraved_portrait).jpg)).

**Kept out (disputed, legend or unsourced):** the hammer resting at half-cock or a spark on Jackson's misfire; where Dickinson was hit (abdomen vs chest); "never/barely needs to aim"; "he didn't flinch"; the coat worn on purpose; a button deflecting the ball; "two inches"; "too close to remove"; lead poisoning from the bullet; the string-cutting/"killed 26 men" legends; "killed instantly"; the 1200x slow-motion factor; calibre and speed; pre-dawn "pistols at dawn" darkness; Overton's arm drop as the signal.

## Data-rule checklist (brief rules 1-14)

| # | Rule | Verdict | Why |
|---|---|---|---|
| 1 | Breakout gate ≥ 80 % stayed | PASS (design) | Every first-second lever below is built to the hits' pattern. Verified only at 48 h: ≥ 82 % → sequel; < 77 % → drop this family. |
| 2 | First second decides | PASS | Title, frame 1 and the first 8 words got the most review rounds (3 reviewers, 6 blockers fixed on the opening alone). |
| 3 | Frame 1: small real object ≥ 50-65 % width, aimed at you, moving, clean bright background | PASS (gate A) | Pistol ~60-64 % width, firing at the lens, ball moving on f1, pale sky behind. Gate A measures it with `scrpos.py` before any other shot is built. |
| 4 | First-2-s motion ≤ 8, no whips/spins/smear | PASS (gate B) | Camera locked (1.5 % push); only the ball, flame and embers move; the snap is at 4.0 s. Predicted 2-6; gate B measures it with `hook_motion.py`. |
| 5 | No cut/diagram before ~5 s; ≤ 2.5 cuts per 10 s | PASS (gates B and D) | First cut on "feet", never before f154 (5.1 s). 4 detector events in ~32.7 s, max 2 in any 10 s window. The first cutaway (chest window) comes at 13.7 s. |
| 6 | "You" + lethal danger + number in 2 s; first caption names the object | PASS (seed pick) | "This pistol gets **one** shot at **your heart**": the take is picked so "heart" ends by 2.0 s. First captions "This → Pistol". |
| 7 | Title < 8 words, a paradox about something known, no hashtags | PASS | 7 words; breaks "shoot first"; uses the "Why a X does Y" shape of our best title. |
| 8 | Hook question open to ~8 s, real-world picture until answered | PASS | No thud: "does it hit you?" stays open to 13.7 s and "why let him?" to ~19 s. 5-10 s is the real clearing plus a new lethal surprise (your own friend aims at you). |
| 9 | No tail | PASS | Last frame ≤ 0.3 s after "bill"; loops into frame 1. |
| 10 | Lane | PASS | Gun-duel true story (the war/gun lane), not the body lane. |
| 11 | Saturation | PASS (re-check) | No Jackson/Dickinson Short on Zack, youmadeit3d or Moodie on 2026-12-22. Re-check on posting day (TikTok not checked). |
| 12 | 28-36 s, ~90-100 words, separate hook take | PASS | 95 words, ~32-33.5 s; energetic hook take in `vo_hook.txt`. |
| 13 | Script rules | PASS | Concrete threat (a pistol at your heart); a clever no-cost fix (let him fire first); "not a mistake" twist planted at B3 and paid off word for word at B7; famous reveal in the last line ($20); every spoken claim sourced above. |
| 14 | Loop is polish | PASS | The loop costs only a framing choice (ball spot and S01 camera on the last 6 f); no extra shots. |
