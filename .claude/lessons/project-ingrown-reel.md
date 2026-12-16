---
name: project-ingrown-reel
description: "Ingrown hair reel (our version of Zack D. Films Ewfnd2Fvi3c): FINAL rendered 2026-12-17 (INGROWN_FINAL_1080x1920.mp4 + _nocaps, N=925); user is happy with it"
metadata:
  type: project
---

On 2026-12-16 the user asked to reverse engineer Zack's ingrown hair Short, then said "go with what you want or you recommend, first generate the voice over". Chosen direction: his order of events, plus the cause (sharp shaved tip), a visible stab, a real ending and a razor loop.

**Why:** their call after reading `reference/Ewfnd2Fvi3c/STUDY.md`.

**How to apply:** script, beat sheet and fact table are in `ingrown/SCRIPT.md`. Voice options in `ingrown/VO_LISTEN/` (all Lawrence v4, standard recipe, hook 0.5 spliced on body 0.75):
- `A_MY_PICK.wav` = hook_s37 + body_s23, N=925, 30.83 s
- `B.wav` = hook_s23 + body_s37, N=944
- `C.wav` = hook_s11 + body_s11, N=944

**VO LOCKED 2026-12-16 (user chose A):** `ingrown/ingrown_vo_LOCKED.wav` (read-only, N=925, 30.83 s, -15.5 LUFS, -1.5 dBTP). Words, 13 beats and impact cues in `ingrown/ingrown_timestamps.json` (24 word starts corrected by hand from spectrograms). Stab = f225, rip = f502, snap = f582, tip free = f769. Shot table APPROVED 2026-12-16. Hero frames f225 + f459 (`ingrown/stills/hero_v1/`) and the moving S05 test (`ingrown/previews/S05_stab_test_v1.mp4`, f180-350) await the user's verdict; after that build S01-S03 and S09-S13. Reuse the skin tag world: [[project-skintag-reel]].

**Reusable:** `ingrown/vo_takes/check.py` checks that every word is spoken without Whisper (wav2vec2 greedy transcript against the script).

Spectrogram pages: the PC has no matplotlib installed; run `spec_a.py` with `uv run --no-project --with matplotlib --with numpy --with scipy --with soundfile python ...`.

**Blender status 2026-12-16:** `ingrown/scripts/ing_set.py` builds the whole world and `pose(frame)` drives it (no keyframes). It loads the material helpers from `skintag/scripts/macro_set.py` and `animlib.py`, so do not change those. `still.py` and `preview.py` render in background Blender with `--factory-startup`. S04-S08 are roughed in.
- The hair is a tube trimmed along one fixed path: growing = longer trim, the spear = a slanted trim per angle. The skin is one height function split at y=0, so the front half can slide away with no seam.
- Look approved by the user 2026-12-16, with the request for more light and colour in the background than Zack: `ing_sky.py`, look "candy" (gold horizon, pink, lilac, blue, soft light spots).
- All 13 shots are in `ingrown/scripts/ing_anim.py` (loads `ing_set.py`). Full preview with the locked voice: `ingrown/previews/INGROWN_preview_v1.mp4`, awaiting the user's verdict. Still to do: motion-blur render, sound mix, captions, final.
- Razor: "Realistic Safety Razor" by MasterYogurt (CC BY 4.0, credit in `ingrown/POST.md`), saved as `assets/ingrown/razor_masteryogurt.blend`. Sources in `assets/ingrown/SOURCES.md`.

**Lessons:**
- Sketchfab downloads work through the Blender MCP `import_asset` when the user has Blender open with the MCP server started and Sketchfab switched on, even with the outdated add-on (2.3). The separate Sketchfab plugin keeps its own login.
- Chrome turned into blue plastic under the colourful sky. Fix: give glossy rays a mostly neutral version of the sky with a dark band (Light Path "Is Glossy Ray" in the world).
- The camera is one smooth curve, so changing one camera key also moves the frames next to it. Re-render the neighbours up to the next unchanged key, then run `ingrown/scripts/jumps.py` to find one-frame jumps.
- Check a full contact sheet before showing a preview: it exposed a hero hair lost in the crowd, a static close-up and cells that vanished in one frame.

**FINAL 2026-12-17:** `ingrown/INGROWN_FINAL_1080x1920.mp4` and `_nocaps.mp4` (70 MB, -14.8 LUFS, -2.6 dBTP). Sound mix v1: `ingrown/audio/mix_ingrown.py`, music 865215.
- Full render: `ingrown/scripts/render_full.py` (100 percent, 40 samples, 1-24 blur steps by measured screen speed), then `merge.py`, then `assemble.py`. 925 frames took 6.6 hours (about 3.7 s per blur step).
- Always test a few frames at full size first. It showed a polygon outline, a paper-flat cut face and a grainy pink reflection that the 45 percent preview hid.
- Give Blender an absolute output folder. A relative one is resolved against the drive root and wrote to `C:\render_test`.
- The long stop during the preview was a flat battery (laptop unplugged), not a sleep setting. Keep the charger in.
- **User is happy with the final (2026-12-17).** Render frames, previews and test stills were deleted with their OK (18 GB). Kept: both finals, locked voice, mix, scripts, assets, hero stills. A new sound mix can be muxed onto `_nocaps.mp4`; any picture change needs a new render.
