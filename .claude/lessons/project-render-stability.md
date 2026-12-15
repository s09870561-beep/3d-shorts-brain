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
