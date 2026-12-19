---
name: project-render-stability
description: "On this PC (Quadro M1200 4 GB, 16 GB RAM) Blender GUI renders crash on heavy scenes; render with background blender -b while the GUI is closed"
metadata:
  node_type: memory
  type: project
  originSessionId: 664b84bf-5499-443f-8ac2-dc58450ba26c
  modified: 2026-12-02T21:25:20.841Z
---

**Hardware:** Quadro M1200 (4 GB VRAM), 16 GB RAM. Since 2026-12-03: fixed 12–16 GB pagefile on D: (commit limit ~30 GB) and Windows GPU timeout TdrDelay = 60 s. Before that the 2 s TDR silently killed heavy EEVEE draws (exit 127, nvlddmkm event); that was likely behind many earlier "crashes". See [[project-dam-pipeline]].

**What crashes (seen 2026-11-24 on the Derinkuyu reel):**
- **Rendering inside the open Blender GUI.** Blender crashed twice once the scene had about 450 objects: 9 or more rigged characters, volumes, and 41 boolean cutters.
- **A second background Blender while the GUI is open.** It ran out of GPU memory while compiling shaders.
- **Whisper medium.** It crashes with commit-memory errors when Blender is also open.

**What works:**
- With the GUI closed, `blender.exe -b <file> --python <settings.py> -s A -e B -a` renders reliably (EEVEE, 50%, 16 samples ≈ 0.5–1.5 s per frame).
- Keep each MCP call under 180 s. Rebuild in one call; render check frames in small batches.

**Per-frame budget (cave reel, 2026-12-01, 1080x1920 / 24 spp EEVEE):** measure frame 2 of a single `-a` run (frame 1 = ~40 s shader compile); `bpy.ops.render.render` stills rebuild everything and overstate cost. The 90 s -> ~18 s wins were: instanced alpha-leaf pine SOURCE meshes `visible_shadow=False` (setting it on the instancer empty does nothing), shadows off on interior-only fill lights, zero-energy lights `hide_render`, `use_persistent_data`, noise Detail <= 4, no 3D smooth-Voronoi inside a Bump height graph (bump evaluates it 3x). Never unshadow a light outside/behind the rock (rim sun lit every floor through the rock). Volumes/motion blur/RT cost only ~1-2 s each.

**Thermal drift:** after hours of back-to-back renders the same frame measured 21-23 s vs 19-20 s on a cooled GPU (frame-1 compile 57 s -> 118 s). Benchmark on a rested GPU, and expect Gate-6 sustained times ~10% above benchmark.

**Why:** these crashes cost restarts, and the user has to click "Connect to MCP server" again after every Blender restart.

**How to apply:** for clips and final renders, save the file and use background Blender. Only use the GUI and MCP for building and for quick single-frame checks.

Related: [[reference-studies]]

**Render speed (2026-12-18, Lucas reel).**
- A final render must have the GPU to itself. Measured: ~12 s/frame alone, ~22 s/frame while the MCP GUI Blender sat in Material Preview (VRAM 3.85 / 4 GB) and test renders ran.
- One frame stalled 42 min when VRAM overflowed.
- Before a long render: save, switch the GUI viewport to Solid and load the startup file (`wm.read_homefile()`), and run no look / test renders until DONE.txt.
- Chunk restarts cost only ~20 s each.
- **The user said the current sample counts are perfect (48 Lucas / 64 DNA): do not lower samples for speed.** Speed comes from an idle GPU, from locking the look before the final render (Lucas restarted 3× = ~3 h lost), and from re-rendering only changed frames.

**Silent frame stalls (2026-12-18, Lucas).** EEVEE in `blender -b` sometimes hangs on a single frame for 40–105 minutes without crashing (lucas f214 took 42 min, f299 took 1 h 45 min; normal is 13 s–10 min). A retry-on-crash loop doesn't catch this. `_temp/render_watchdog.sh` kills the background renderer when no new frame PNG has appeared for 25 min. The queue's retry loop then restarts the chunk, and render_final.py skips frames already written. Run it next to every overnight queue.

**Repeatable crash after the first frame (2026-12-19, Lucas f605–630).** Each fresh `blender -b` rendered its first frame in the range fine, then crashed (EXCEPTION_ACCESS_VIOLATION in `eevee::Instance::render_read_result`) on the next one. All 3 retries of chunk 601–630 died the same way, leaving a 25-frame gap. The camera was clean (no NaN, not straight down), so the likely cause is persistent data carried between frames. Fix: render such a range one frame per process (about 20 s of extra startup per frame, same quality); see `_temp/queue2.sh`. After every chunked run, count the frames against the full range before muxing; a finished run doesn't mean every frame exists.

**Drive D: filled up (2026-12-19).** Three reels of full-res PNGs (about 3 MB each), backups of superseded frames, and 5.3 GB of `.blend1` files left 4 MB free in the middle of the sky-bullet render. Blender's save fails as "RuntimeError: Error: No error". Check `df -m /d` before every long render: a 1,000-frame reel needs about 3.5 GB, plus about 100 MB per mux. Hard-link unchanged frames into a partial-re-render folder (`os.link`) instead of copying them. Count missing frames against the frame list, never with `ls | wc -l`, because links or failed frames fool a file count. `_temp/sky_finish.sh` waits while free space is under 400 MB instead of crashing chunk after chunk.

**Disk cleanup (2026-12-19, user approved).** Drive D: hit 0.4 GB free mid-render. Freed 18.6 GB: 33 `.blend1` autosave copies (6.1 GB, the biggest easy win), superseded frame folders (frames replaced by a later render pass), old backup .blends in `_temp`, and the frame folders of finished reels whose final video exists. Keep the final mp4s, the current reels' frames, and the Whisper models. Check `df` before every long render and clean up finished reels' frames at release time. **Trap:** a frame folder can hold a file the render still reads (DNA's `render_full/blur_plan.json`, the motion-blur plan); deleting the folder broke the next render. Delete only the images in a frame folder (`find -name '*.png' -delete`), never the folder itself, and grep the scripts for the folder's path before removing anything.
