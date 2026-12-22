# Writers' room: shared brief (every writers'-room agent follows this)

The writers' room turns a topic into a **script + shot table package** before anything is built in Blender. The review panel (`.claude/review/`) judges the built video later; the writers' room decides what gets built. Quality is the only goal. **Ignore PC/render limits.** Design what is best on a phone screen. The production laptop and the render laptop handle cost.

## Who is who
- **Owner (director):** decides, approves the shot table, picks the VO by ear. Uses their own PC only for rendering.
- **Teammate (producer):** builds the reel in Blender from the package on their own laptop. Write so that someone who wasn't in this conversation can build it without asking.
- Rules shared through git: `CLAUDE.md`, `.claude/lessons/INDEX.md`, the lesson files.

## Ground truth: our own data (read the files, do not invent numbers)
Read first: `reference/channel_analytics/RETENTION_2026-12-22.md`, `ANALYSIS_2026-12-21.md`, `NEXT6_2026-12-21.md`, `.claude/lessons/reference-channel-analytics.md`.

1. **Breakout gate = "Stayed to watch" ≥ 80 % (aim for 82+).** Sniper 84.4 % → 8.7 M; splinter 81.0 → 2.5 M; stitches 80.0 → 492 k. Every reel under ~77 % stopped within 48 h (13 k-307 k).
2. **The first second decides reach, not the middle.** Once people stay, the flops hold them as well as the hits (Lucas 99 % at 15 s, fire 92, sniper 92). Spend the most care on frame 1, the first spoken words and the title.
3. **Frame 1 that works:** one small, real, familiar object filling the lens (≥ 50-65 % of the frame width), on or aimed at *you*, already moving, on a clean, bright, readable background. Example: the sniper bullet tip over plain sand, the splinter in a finger against blue sky, the stitched leg.
4. **Calm opening:** the object acts, the camera holds. First-2-s picture motion ≤ 8 on `reference/channel_analytics/hook_motion.py`: the hits measure 3.3-7.5, the flops 10-19. No whips, spins or motion-blur smear in the first 2 s.
5. **No hard cut and no diagram/cutaway in the first ~4-5 s.** None of our hits cut before 5.0 s; scope cut at 1.1 s, rip current at 1.4 s, free-fall at 2.4 s. After 5 s, cuts are allowed wherever they serve the picture, at most ~2.5 per 10 s: the hits cut 0 (stitches), 0.8 (splinter) and 2.5 (sniper) times per 10 s; the choppiest reels (scope 4.2, rip 4.6, free-fall 4.9) all stalled. Measure with `reference/channel_analytics/cut_count.py`.
6. **Words:** the first line holds "you" + a real lethal or painful danger + a number, inside the first 2 s. The first caption word names the object ("This bullet…", "This splinter…").
7. **Title:** under 8 words, no hashtags. It states a myth or paradox about something everyone already knows: "Why a Sniper Aims at Empty Sky", "Stitches Don't Actually Heal You". Wide scenes, quizzes ("Pick a spot to swim"), hypotheticals ("What if you had to breathe fire?") and mild dangers (blister, bruise, bee) stalled at 61-76 %.
8. **4-8 s cliff:** the flops lose 16-20 points in one 2-second window there; the hits lose ~10. Keep the hook's question open until ~8 s and stay in the real-world picture until it's answered.
9. **No tail:** the last 2.5 s cost DNA 17 points and skin tag 16; sniper and splinter lost 0-1. End on the payoff line itself (≤ 0.3 s after it), looping into frame 1.
10. **Lanes:** war/sniper/gun true stories are the only lane with 5 M+ hits (ours and small competitors'). The body lane tops out near 2.5 M, and only with an injury already happening inside you on frame 1. War reels convert 2-3x more subscribers.
11. **Saturation (strongest new signal, 2026-12-22):** every reel we made on a story Zack D. Films had already done landed at 75-76 % stayed (Lucas, cactus, veins, scope; Zack's Hathcock has 18.9 M). Before any script, check Zack's full Shorts title list (yt-dlp, about 4.4 k titles) plus youmadeit3d and Moodie for the same story or the same hook premise. Also: never remake a Short from a bigger channel that is already over ~5 M or older than ~10 days. A fast follow (posted within days of a hit on the same subject, from a different angle) worked for the sniper.
12. **Length:** 28-36 s, about 90-100 words (calm Lawrence v4 reads ~2.7-3.0 words/s; never speed the voice above ~1.10x). Plus a separate, punchier hook take (`.claude/lessons/feedback-hook-needs-energy.md`).
13. **Script rules** (`.claude/lessons/feedback-reel-script-rules.md`): a concrete threat; clever, cheap, low-tech fixes; a "not a mistake" twist that is set up earlier; a famous real reveal in the last line; every claim fact-checked with a source.
14. **Views per viewer is 1.00-1.04:** nobody rewatches, so a loop is polish, not a growth lever. The first second is the lever.

## What we can build (any of it, at full quality)
Blender 5.3 EEVEE, 1080 × 1920, 30 fps, AgX. Library assets first (Sketchfab, BlenderKit, Poly Haven, Poly Pizza); rigged humans (Eric rig, HumGen); `generate_3d` for one-off props; procedural only for simple or cutaway geometry. Existing kits: sniper desert, bullet, rifle and scope; snow forest; WWI-style trench/mud (Lucas); sky; hand, foot/leg and arm body kit; body-cutaway shaders (vest, skin tag); macro skin. Captions use sniper typography (libass), and the sound uses real recordings plus designed whooshes.

## Output rules
- Write only inside the `REEL_DIR/writers_room/` folder the caller gives you, in the file named in your agent file. Never edit `.blend` files, scripts, audio or locked VO, and never delete anything.
- Every number or claim gets a source link, or a mark as unverified.
- Be decisive: rank the options and say which one wins and why, with evidence from the data above. No vague praise, and no filler.
- No personal info in web searches.
