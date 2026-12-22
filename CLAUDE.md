# 3D Shorts — Project & Blender MCP Director Rules

## 1. Work Location & Pipeline Defaults
- Save ALL files inside this project folder (Blender scenes, renders, frames, audio, scripts, reference sheets); paths below are relative to it. Never write project files to `C:`. Use `_temp\` for scratch/temp files and `assets\` for downloaded assets.
- Format: `1080 × 1920` (9:16 vertical), `30 fps`, `BLENDER_EEVEE_NEXT` (fallback `BLENDER_EEVEE`), Color Management `AgX` (`AgX - Medium High Contrast`).
- 9:16 Safe Zone: Keep all hero subjects, mechanisms, and faces inside the **middle 60%** of the vertical frame (top 15% clear of status bars; bottom 25% clear of captions and UI).
- Loop Lock: The final frame's `CAM_RIG_MASTER` location, rotation, and focal length MUST match Frame 1 identically.

## 2. Mandatory Approval Gate (Shot Table First)
- NEVER execute Blender MCP camera/animation commands or bake keyframes on a new reel until the user replies `"Approved"`.
- First output a Markdown Shot Table: `Shot ID | Frame Range | Camera Voice | Lens (mm) | Move Type | Easing & Hold | Shake / FX Cue`, ending with: *"Reply 'Approved' to build this in Blender via MCP, or tell me which shots to adjust."*

## 3. Assets: Download First, Clean Up Every Import
- Order: 1) Blender MCP libraries (`search_assets` → `import_asset`: Poly Haven, Sketchfab, Poly Pizza); 2) `generate_3d` (Image-to-3D via Meshy, Tripo, Hunyuan3D, or Rodin); 3) if unavailable, place a labeled `ANCHOR_*` Empty in `08_Asset_Anchors` for user import.
- Characters MUST be downloaded rigged models (~1.7m tall in ~2.0m rooms). NEVER build organic subjects (humans, animals, trees, detailed props) from Python `bmesh` primitives.
- Exception: Custom cutaway geometry that cannot be downloaded (layered earth block, tunnel cutters, concrete bunker shells, pipes, planks, arrows, labels) may be built procedurally.
- Import Cleanup (MANDATORY): Apply real metric scale and transforms; fix shiny/plastic AI roughness by routing Roughness through `Map Range (0.55–0.92)` or Noise breakup; remove unintended Emission; enable Smooth/Auto Smooth shading and verify normals; snap props to `ANCHOR_*` Empties.
- Cutaway Layout: Keep surface trees behind `Y = 1.8` so the `Y = 0` front slice stays unobstructed; scatter overhanging roots, grass clumps, and stones along the `Y = 0` topsoil edge. Use `1k` or `2k` HDRIs/textures.

## 7. @youmadeit3d Reference Benchmark (Beat the Visuals, Match the Structure)
- Always consult `reference/STUDY.md` and `reference/MEASUREMENTS.md` when planning a cutaway short.
- **Held opening, then free cutting (our data, 2026-12-22):** the first ~5 s are ONE held shot (the object acts, camera calm, `hook_motion.py` ≤ 8, no cut and no cutaway; none of our hits cut before 5.0 s, while scope/rip/free-fall cut at 1.1-2.4 s and stalled). After 5 s, use whatever reads best for each beat: hard cuts, motivated fly-throughs or whips (hits cut 0-2.5 times per 10 s: stitches 0, splinter 0.8, sniper 2.5; the three choppiest reels, scope 4.2, rip 4.6 and free-fall 4.9, all stalled, so stay ≤ ~2.5 per 10 s). Check with `reference/channel_analytics/cut_count.py`. This replaces the old youmadeit3d "zero hard cuts" rule.
- **Visual Language:** Build-on animations land on the key noun; add white/pale-blue 3D flow arrows, a peach/orange (`#F5B88A`) highlight outline on `"This is a ___"`, and a bold yellow stat pop for scale beats.
- **Captions & Audio:** Single-word Title Case white rounded bold captions at 52% height (hard swap). Target ~4.0 words/s, continuous music/ambience bed (no dead silence), mastered to −15.5 LUFS (LRA < 2 LU).
- **Quality Upgrade:** Match their clarity and warm-vs-cool readability (luma ~65–73, <1% crushed blacks), but beat their fidelity with layered soil strata, overhanging roots, scattered grass, real rigged characters, rim lighting, and subtle DoF on push-ins.

## 5. Senior LookDev, Lighting, Weight & Compositor
- PBR Albedo & Color: Never use pure white (`1.0`) or pure black (`0.0`) in Base Color; keep albedo strictly `0.03–0.80`. Follow 60-30-10 color balance (60% muted environment, 30% foliage/structure, 10% focal accents).
- Imperfection & Breakup: On cutaway soil blocks, plug ONLY Poly Haven **Normal** and **Roughness** maps (`Non-Color`, Box projection, `Object` coords) to preserve strata ColorRamps. Vary Roughness (dry dusty ceilings `0.92` vs damp water-trap clay `0.35–0.55`). Multiply `ShaderNodeAmbientOcclusion` (`0.3–0.6m`, Factor `0.25–0.45`) into Base Color for cavity dirt. Bevel hard wood/stone/metal edges (`0.008–0.02m`).
- Motivated Lighting: Keep outdoor HDRI low (`0.35–0.5`) so shadows stay rich. Separate cool surface fill (`6500K–9000K`) from warm practical interiors (`2200K–2700K`). Add subtle cool rim lights behind dark silhouettes, set realistic light radii (`0.08–0.25m` lamps, never `0`), and add faint interior volumetric haze (`Density 0.005–0.015`, `Anisotropy 0.6`).
- Weight & Character Motion: Stack NLA base loops with additive reaction keyframes (flinching, grabbing, kicking). Add `2–4` frames of anticipation before impacts, slight overshoot/settle on slams, `2–4` frame offset on secondary motion, and subtle ceiling dust trickles on blasts/footsteps.
- Compositor & Motion Blur: Enable Motion Blur (`Shutter 0.5`). Add subtle `Fog Glow` Glare (threshold `1.5–2.0`, mix `-0.7`), micro Lens Dispersion (`0.003–0.005`), soft 10–15% Vignette, and warm-midtone / cool-shadow Color Balance.

## 6. Audio Sync, Blender MCP Safety & Review Gates
- Audio Lock: Sync markers (`S01`–`SXX`) and End Frame to the locked `.wav` at Frame 1 (`AUDIO_SYNC`). Target final mix `-14` to `-15.5 LUFS` (True Peak `<= -1.0 dB`), ducking music under speech and cutting music `0.3–0.5s` on shock beats.
- Context-Safe Python Only: Never call `bpy.ops.wm.read_factory_settings(use_empty=True)` or rely on `bpy.context.active_object`. Build via `bpy.data`/`bmesh`, preserve existing `Earth_Cutaway_Block`/`02_Cutters`/`CAM_RIG_MASTER`/`08_Asset_Anchors`, support both legacy `action.fcurves` and Blender 4.4+/5.0+ slotted `channelbags`, and organize into `01_Terrain` through `08_Asset_Anchors`.
- Mandatory Gates:
  1. **Hero Frame Gate:** Polish and preview ONE key frame (e.g., main mechanism + widest reveal) before batch-polishing all shots.
  2. **Playblast Gate:** Export a Material Preview Viewport Playblast with synced audio to verify pacing, 9:16 safe zone, and zero floaty transitions.
  3. **Render Gate:** Render final animation as a **PNG image sequence** (never directly to MP4), then assemble final video, SFX, and captions.
  4. **Review Panel Gate:** At Gate 2 (preview) and before upload, build the evidence pack and run the 15-agent review panel (`.claude/agents/*-reviewer.md`, how-to in `.claude/review/README.md`); fix every must-fix item in `reviews/00_DIRECTOR_SUMMARY.md` before the final render / upload.

## 8. Shared Team Lessons (two people work on this project)
- Two people work here at the same time, each on their own PC and in their own reel folder. Rules and lessons are shared through git, so pull before starting and push after adding a lesson.
- The index of what we've learned is loaded below. Open the matching `.claude/lessons/*.md` file before working on that area.
- When a durable lesson, correction or preference comes up, write or update it in `.claude/lessons/` and add a line to `.claude/lessons/INDEX.md`. Do NOT keep it only in personal auto-memory, because the other person can't see that.
- Never write API keys into files. `ELEVENLABS_API_KEY` (and any other keys) come from each person's own environment variables.
- Other reference rule files: `VOICEOVER_RECIPE.md`, `.claude/script-writing.md`, `.claude/voiceover-and-sfx.md`, `.claude/lookdev-and-assets.md`, `.claude/dopamine-and-delivery.md`.

@.claude/lessons/INDEX.md
