# Start here: building "Why the Winner Let Him Shoot First"

You build the reel on your laptop. The owner's PC is busy rendering, so they only approve, choose the voice and do the final render.

## 1. Set up (once)
1. In `D:\3d shorts`, run `git pull`.
2. Wait for Syncthing to finish `_transfer\heartbullet_ASSETS_FOR_TEAMMATE.zip`, then unzip it into `D:\3d shorts`. It holds the hand rig, the skeleton, the Nathan and Manuel characters and three sounds. The Eric character is not in it: use the copy from the snow sniper / DNA kits on your laptop, or download "Eric Rigged 001" (Renderpeople) from Sketchfab.
3. Check that `ELEVENLABS_API_KEY` is set in your own environment. Never write the key into a file.
4. Open Blender 5.3 with the Blender MCP add-on connected.
5. Open Claude Code in `D:\3d shorts`, start a **new** session, and choose Opus with `/model opus`.

## 2. Paste this into Claude

> Read heartbullet/HANDOFF.md, heartbullet/SCRIPT.md, heartbullet/SHOT_TABLE_v2.md and heartbullet/writers_room/05_decisions.md. I am the teammate: this laptop builds the reel, and the owner's PC renders it. Follow the "Teammate's laptop" steps in HANDOFF.md in order. Start with steps 1-3: re-check the two facts, collect the library assets, and make the voice takes. The owner approved SHOT_TABLE_v2.md and the title on 2026-12-22. Do not animate or place cameras until the owner has picked the voice takes and the VO is locked. Stop at every gate and show me the result. Never lower the quality. Save the .blend after every build script.

## 3. What to send the owner, and when
Put files in `_transfer\heartbullet\` (git ignores audio, images and video), then message them.

| When | Send | Wait for |
|---|---|---|
| Voice takes ready | 3-4 hook takes, 2-3 body takes | Their pick |
| Gate A | Frame 1 still | OK |
| Gate B | `hook_block_v1.mp4` (the first ~6 s) + the hook_motion and cut_count numbers | OK |
| Gate 2 | Full preview with captions and temp sound + the review panel summary | OK |
| Done | The packed scene for the final render | - |

If the opening fails Gate B (motion above 8, or a cut before 5.1 s), fix it before building anything else. The first second decides whether this reel works.
