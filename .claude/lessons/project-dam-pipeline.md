---
name: project-dam-pipeline
description: "Dam reel (finished): hard-won crash/memory lessons (commit limit, GPU timeout, DDS, world volume), animation and music-editing lessons"
metadata:
  node_type: memory
  type: project
  originSessionId: f58ae697-6518-4d4b-9f6d-dcd8746609fd
  modified: 2026-12-09T09:32:33.844Z
---

Reel #5 "How to Invent a Dam" is finished: `dam/dam_FINAL_1080p.mp4` (+ `_clean`). Build scripts in `_temp/dam_build/` (dm_*), reusable as templates.

**Crash / memory lessons:**
- EEVEE Next WORLD volume is infinite and swallows sky and sun → black frame. Use a bounded volume box.
- Silent black frames / "C9999 out of memory" / Malloc null = system COMMIT exhaustion, not VRAM. Check commit headroom before blaming VRAM.
- Silent exit 127 with no crash file + an nvlddmkm System event = Windows GPU timeout (TDR). Alpha-tested shadows on big leaf sets were the trigger.
- Convert textures to BC1/BC3 DDS with mips (`dds_make.py`, `dds_batch.py`): ~4x less VRAM. PH 1k glTF foliage has no alpha in the JPG: bake the Alpha map into BC3 (`dds_alpha.py`).
- Alpha-tested leaf shadows on millions of faces redraw every sample (24 min a still): use solid leaf shadows (`dm_perf.apply`).
- Big foliage: distance LOD (full LOD0 only near the hero). Motion blur adds ~600 MiB (velocity copies of GN instances). Shadow pool 256 (128 drops shadows).
- Renders crash after 3–4 frames while the Blender GUI holds ~1.2 GB VRAM: close it or render 1–2 frames per process.

**Animation lessons:**
- Animation scripts must run on a fresh build, never on a saved, already-keyed file (they read rest transforms).
- Objects placed with `ob.location` in a background build are saved with a stale `matrix_world`; use `matrix_basis` for pivot math.
- Auto-framing cameras with az > 0 look past the y=0 cut into the sky void; keep az in (-180, 0).
- AgX turns bright red/orange emission salmon-pink: keep emission ~1 with a deep red base.
- Big shadowless area lights inside a haze box make a milky scene: set the light's `volume_factor` 0.

**Audio lessons:**
- ElevenLabs key lives in the Windows USER env (read via winreg). SFX API pcm_48000 = 16-bit stereo; prompts need "no bass, bright, close foley" and 2–3 rounds; QC spectra. The key lacks music permission.
- Music bar-editing: anchor downbeats on a known bar, never on librosa's "first beat"; equal-power crossfades on correlated material peak +3 dB, normalise for correlation.
- Adobe Podcast enhanced VO was 0.79 samples late and 6.65 dB quieter: align and level-match before blending.

See [[project-render-stability]], [[project-blender52-gotchas]], [[project-gate7-audio-captions]].
