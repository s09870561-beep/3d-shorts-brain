---
name: project-gpu-pc-blender53
description: "Blender 5.3.x draws no geometry on the GPU PC's Quadro M1200 (only the sky): render 5.3 scenes there with 5.2.4, which matches the 5.3 frames"
metadata:
  type: project
---

Found 2026-12-21 while moving the snow sniper final render to the GPU PC (Quadro M1200, 4 GB).

- **Blender 5.3.1 EEVEE on the Quadro M1200 renders only the world/sky: no geometry at all**, with no error or warning in the log. Even Blender's default cube scene came out as plain sky. The snow sniper f1 came out flat grey (luma 188, std 2) instead of Simo's face. Removing the world showed the geometry, so the sky is drawn over everything. Toggling ray tracing, shadows, volumes, the compositor, depth of field and clip range changed nothing.
- **Fix: render 5.3 scenes on this PC with Blender 5.2.4** (`D:/blender/blender-5.2.4-windows-x64/`). It opens the 5.3 file with a "newer version" warning and matches the other PC's 5.3.1 renders: f1 46.9 dB, f250 (plume) 40.5 dB, f321/f322 handover seamless. About 20-25 % slower per frame than the other PC's numbers (f250 220 s vs 175 s).
- `snowsniper/scripts/drive.py` picks the installed 5.3 (the other PC) or 5.2.4 (this PC).
- **Test one frame of any new Blender version on this PC before a long render.** Compare it against a known-good frame: a log with no errors means nothing here.
- Syncthing (folder `_transfer`) moves heavy files between the PCs; this PC has a symmetric NAT, so it listens on a hand-picked relay (64.235.43.104), which reached ~620 KB/s, the other PC's upload limit.

Related: [[project-render-stability]], [[project-snowsniper-reel]].
