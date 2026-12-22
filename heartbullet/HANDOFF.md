# Heart bullet: who does what

Two laptops: the **teammate's laptop builds**, the **owner's laptop renders**. Pull before starting and push after every step.

## Teammate's laptop (creation)

1. `git pull`. Read `SCRIPT.md`, then `reference/channel_analytics/RETENTION_2026-12-22.md`.
2. **VO:** generate the hook take (energetic, stability 0.5, see `.claude/lessons/feedback-hook-needs-energy.md`) and 2-3 body takes from `vo_tts_v1.txt` (`VOICEOVER_RECIPE.md`). Put listening copies in `heartbullet/VO_LISTEN/`. **The owner picks by ear** before anything is locked.
3. **Shot table:** the owner replies "Approved" on `SHOT_TABLE_v1.md` (or asks for changes) before any Blender animation is built.
4. **Gate before building the whole reel:** block only frames 1-60, render a 2 s playblast, and run `python reference/channel_analytics/hook_motion.py` on it: the result must be ≤ 8, with the ball ≥ 50 % of the frame width on f1.
5. **Assets first:** library anatomy (ribs, heart, knee), flintlock pistols and coats from Sketchfab/BlenderKit/Poly Haven; Eric rig for the two duellists; the body-cutaway shader from the vest/skin-tag reels. The lead ball, forceps and the note frame can be built procedurally.
6. Gate 2 preview + review panel (`.claude/review/README.md`). Also check the retention rules in `SCRIPT.md`: no 4-8 s cliff, and no tail after "twenty-dollar bill".
7. Pack the scene for the render laptop (copy `_tools/pack_snowsniper.py` to a heart-bullet version) and send it through Syncthing `_transfer/`.

## Owner's laptop (render)

- If this is the GPU PC with the Quadro M1200, **render 5.3 scenes with Blender 5.2.4**. Test frame 1 against a frame from the build laptop first (`.claude/lessons/project-gpu-pc-blender53.md`).
- Background render, PNG sequence, never lower the samples or resolution; run `_temp/render_watchdog.sh` beside it (`.claude/lessons/project-render-stability.md`).
- Then sound, captions (sniper typography) and the final master, then post. **Read stayed % at 48 h:** ≥ 82 % → make a sequel; < 77 % → drop this topic family.
