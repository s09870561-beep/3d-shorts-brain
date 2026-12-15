---
name: feedback-full-resolution-only
description: "Final renders must be full resolution and full quality, never lowered; work around crashes instead (one Blender process per frame, smaller internal RT buffer)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 664b84bf-5499-443f-8ac2-dc58450ba26c
  modified: 2026-11-24T20:27:28.494Z
---

Final renders must always be **full resolution (1080×1920) and full quality**. Never drop resolution to avoid a crash. If the system crashes, find a workaround, even if it takes much longer.

**Why:** the user said so explicitly on 2026-11-25, during the Derinkuyu final render.

**How to apply:** use the workaround that worked on this PC (4 GB GPU):
- render each frame in a **fresh background Blender process**; rendering consecutive frames in one process crashes on the second frame
- keep the output at full resolution, but set the EEVEE ray-tracing buffer `resolution_scale` to 2. Measured as identical to full ray tracing (mean difference 0.05/255).
- use a resumable manager script with automatic retries (`derinkuyu/scripts/render_final.ps1`), launched detached so it survives the session ending

Related: [[project-render-stability]]
