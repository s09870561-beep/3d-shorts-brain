# Technical QC reviewer: snowsniper Gate 2 (preview v2)
Score: 6/10 vs studio benchmark. The preview itself is clean: count, length, audio, sync and loop all pass, and one frame is stale. The final-render pipeline has one blocker: sub-frame blur samples leak across every hard cut. It also has three major risks that would waste the 36-hour render.

## PASS/FAIL
| # | Item | Result | Measured |
|---|---|---|---|
| 1a | Resolution | preview, re-check at final | 540x960 (25 % renders x2 lanczos) by design |
| 1b | fps / CFR | PASS | r=avg=30/1, 1053 decoded frames |
| 1c | Codec / profile / pix_fmt | PASS | H.264 High L3.1, yuv420p, tv range |
| 1d | BT.709 tags | **FAIL** (script, carries into the final) | colorspace=bt709, but color_primaries=unknown and color_transfer=unknown on both mp4s |
| 1e | Video bitrate | preview, re-check at final | 1.63 Mbps (caps) / 1.77 (nocaps) at 540x960; the final must be >= 12 Mbps |
| 1f | Audio stream | PASS | AAC LC 48 kHz stereo, 255 kbps |
| 1g | Duration | PASS | video 35.100 s = 1053/30, audio 35.100 s; mp4 audio = ss_mix_v1.wav (corr 0.99994, lag 0 samples) |
| 2a | Frame count | PASS | post 1053/1053, video 1053 |
| 2b | Folder integrity | PASS | no missing, zero-byte or corrupt PNGs; post 270x480 RGB8, raw 270x480 RGBA8 (preview by design) |
| 2c | Black frames | PASS | none; darkest raw f737 mean 29 (planned night of the time-lapse); video minimum f868 luma 12 = planned eyelids |
| 2d | Frozen / stale frames | **FAIL (1 frame)** | all 9 hold runs you listed are real holds (table below); **f313 is a byte-identical copy of f309** while the scope pans |
| 2e | Pops / flashes | MAJOR | every luma jump > 25 sits on a planned cut or flash, except the S18 time-lapse strobe f706-724 |
| 3 | Image defects | MAJOR x2 | staircase strap edges (full-res proof); S18 wide ground seam and card edge |
| 4 | Sync | PASS (preview), at risk in the final | S07 shot audio peak f232.5-233 / flash f233; S19 impact f833 / f833; S10 and S17 within 1 f (the even frames are copies) |
| 5 | Loop | PASS | seam diff 1.22; CAM matrix and lens f1053 == f1 exactly; audio wraps with a 0.027 sample step (minor) |
| 6 | Audio tech | PASS | TP -2.6 dBTP, 0 clipped samples, DC 6e-6, 0 click candidates, quietest frame -36.5 dB (f1051, no dead air), L/R corr 0.996, mono fold -0.01 dB, -14.8 LUFS, LRA 1.6 |
| 7 | Deliverables | PASS / minor | CREDITS.md + assets/snowsniper/SOURCES.md present; nothing written to C:; assemble names the second file `_nocaps`, not `_nocaptions` |
| 8 | Final-render readiness | **BLOCKER** + 3 MAJOR | see below |

### Hold verification (raw odd renders vs the camera in overlay_state.json)
Every run has a camera that is exactly static: 0.0 mm, an identical cam_fwd and a predicted screen motion under 0.5 px. Each one matches the shot table. None of them is stale.
f31-36 S01 (push ends f30) | f223-232 S07 pre-shot | f365-371 S09 "6 f hold on the ice" | f383-394 S10 post-shot | f515-534 S13 settle after the click | f643-652 S16 "hold 6 f" | f677-690 S17 after the recoil (f677 == f669 is the camera returning from recoil, correct) | f783-792 S18 "hold the wide 10 f" | f863-880 S20 (raw static; post lids/white-in animate it). Scan: `snowsniper/reviews/qc/motion.py` found no frame where the camera moves and the image does not.

## Blockers
- **[final render, all hard cuts | render_final.py]** Sub-frame samples cross shot boundaries. The samples are `t = f + ((k+.5)/K - .5)*0.5`, so on the first frame of a shot floor(K/2) samples land before `a`. Then `snow.go()` (`a <= f < b`) renders the PREVIOUS shot. Measured from blur_table.json and the camera jumps in overlay_state: f105 (S03 to scope, 3/7 samples), f197 (4/9), f215 (5/10), f292 (5/10), f372 (5/10, 2.4 m / 31 deg jump), f448 (5/10), f471 (5/10), f565 (4/9, 90 deg), f928 (4/9, 50 m). Each of these frames becomes a 43-50 % double exposure of two unrelated pictures. In the scope cuts it is worse: post.py draws the ring on a frame that is half the S03, S07 or S11 world. This is invisible in the preview, which has no sub-frames. Fix before launching: in render_final.py, clamp the sample times to the frame's own shot.
  ```python
  snow = bpy.app.driver_namespace['snow']
  a0, b0 = next((a, b) for a, b, _ in snow.SHOTS if a <= f < b)
  lo, hi = max(f - SHUT/2, a0), min(f + SHUT/2, b0 - 1e-3)
  t = lo + (k + 0.5) / n * (hi - lo) if n > 1 else float(f)
  ```
  This gives a half shutter on a cut frame, and nothing leaks.

## Major
- **[f313 | S08]** Stale render: f0313.png is byte-identical to f0309.png (md5). f311 differs by 7.8 from both. The 1500 mm scope pan moves about 7 px per 2 frames at full res, so S08 judders backwards on f313-314. Its mtime (09:42:58) is also earlier than f311's (09:43:11). drive.py missed it because it only compares neighbours inside a chunk. This is a preview-only frame, but the failure mode exists for the final. Fix: re-render 313, then re-fill and re-post 313-314. For the final, see the next item.
- **[final | drive.py stale detection]** In final mode drive.py checks only `fNNNN_0.png` against the previous frame's `_0`. (1) A GPU freeze that starts mid-frame (sample k returns sample k-1) is never caught. (2) The A-B-A stale render seen at f313 is never caught. (3) Real holds (about 60 frames, all K=1) are deleted as "FROZEN" and re-rendered one per process. The preview log shows this: chunks at 223, 369, 783 and 867-879 came back "1/8 done" again and again, about 1 h of waste at full res. Fix: pass the verified hold list above to drive.py and skip the freeze check inside it. Also check every sample against the one rendered just before it, across frames too. After DONE, run an md5 duplicate scan over all `f*_k.png`: any byte-identical pair between different frames outside a hold, or between samples of one frame where K>1, is stale. Re-render those frames.
- **[final | drive.py chunking]** CHUNK counts frames (default 24, preview used 8), but one K=10 frame is 10 renders. A chunk of 8 can be 80 renders in one process, and EEVEE segfaults after "a few dozen" (lesson). Fix: build chunks by sample count, `sum(K) <= 24` renders per process.
- **[f233, f376, f670, f833 | flash and impact frames in the final]** The centred shutter halves every flash on its sync frame. flash() lights `[f0, f0+2.5)`, so on f670 (K=10) 5 of 10 samples sit before f0: about 50 % flash. f671 gets about 72 % and becomes the brightest frame. The audio peak was placed on f0 (`at='pk'`), so the picture peak drifts +1 frame, and the shot loses its punch. The same happens at f233 (K=4), f376 (K=3) and the f833 burst (K=4). Fix: in the clamp above, also set `lo = f` for f in {233, 376, 670, 833}.
- **[f706-724 | S18 time-lapse]** Strobe. The odd-frame luma goes 138, 140, 142, **177, 145, 179**, 157, 173 (measured, frames.csv). The sun sweeps 9.2 deg per frame (2 days in 78 f), so tree shadows switch Simo between sun and shade every frame. That is a swing of about 30-35 luma at 15 Hz in the preview, and likely every frame at 30 fps. It is an annoyance and a photosensitive-flash risk. Fix in s_shots s18: ease `timelapse()` in over f702-728 (for example `lin` replaced by `sm`, or `cycles=1.5`). Or widen the sun angle (softer shadows) while the sun is above 5 deg, so no shadow edge crosses the subject faster than about 6 frames.
- **[f603-651 enemy, f705-725 Simo | b10_suit.py straps]** The strap and belt edges are a staircase from the mesh faces. At 200 % on the full-res `_check/perf/p100_s16/f0615.png` the steps are about 8-10 px. The same steps show on Simo in the preview, f705-711. This is geometry, not sampling, so more samples won't fix it. Fix: build the straps as a separate mesh from a curve (bevel about 40 x 4 mm, Shrinkwrap onto the suit, offset 3 mm) instead of a face selection of the voxel-remeshed suit. Or smooth the selection's boundary loop (about 10 iterations) before separating it.
- **[f757-792 | S18 wide hold, the "500+" beat]** There is a visible world seam: a straight diagonal ground boundary where the forest-patch texture stops (zoom: `reviews/qc/zoom_f791_top.png`). The FOREST_WALL card also reads as a cut-out strip with a hard edge, seen from about 560 m up. This frame is held 10+ frames under the stat. Fix: hide FOREST_WALL / FOREST_WALL_S when the camera is above about 30 m. Cover the ground seam with distance haze (mist / volume density near 0.002 at 400 m+), or end the pull-out lower (logdist 560 to about 250 m).
- **[assemble.py | both mp4s]** The BT.709 primaries and transfer are not tagged (ffprobe: unknown), even though `-color_primaries/-color_trc` are passed. YouTube and phones then guess the transfer. Fix: end the `-vf` chain with `,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709`, add `-profile:v high`, and verify with `ffprobe -show_entries stream=color_primaries,color_transfer`. Also check the final bitrate is >= 12 Mbps (CRF 15 has no floor).

## Minor
- **[f703-705 | S18 start, Simo's back]** A moiré of fine concentric stripes on the suit at 25 %. It is probably the procedural cloth noise aliasing (the lesson's "noise at 900" case). Render f703 at 100 % once before the final. If the stripes persist, lower the noise scale or Detail on the suit.
- **[loop seam audio]** The last sample is 0.025 and the first is -0.0015, so the wrap has a step of 0.027 (about -31 dBFS). The first frame is at -28 dB RMS and the last at -34 dB. A faint tick is possible on the YouTube loop. Fix: a 3-5 ms equal-power tail-to-head crossfade in mix_ss.py.
- **[render_final.py]** It doesn't set the EEVEE ray-tracing `resolution_scale` (the full-res lesson uses 2 for stability on this GPU). Confirm the saved .blend value in the first `-b` launch log.
- **[naming]** Final files should be `SNOWSNIPER_FINAL_1080x1920.mp4` and `SNOWSNIPER_FINAL_1080x1920_nocaptions.mp4`. assemble.py appends `_nocaps`.
- **[cost]** blur_table.json = 4531 renders (411 frames K=1, 232 frames K=10). At the lesson's about 30 s fixed cost per forest render, that is about 36-45 h. Do the blocker fix first: the clamp does not change the count, but a re-render after a ghosted pass would double it.

## Keep
- Locked length and sync: 1053 f, audio = video = 35.100 s, gunshots and the impact peak on their picture frames, -14.8 LUFS / -2.6 dBTP with no clicks or dead air.
- The loop lock is exact: the f1053 camera matrix and lens equal f1, and the picture seam diff is 1.22.
- The driver's black and freeze recovery worked. Every remaining repeat except f313 is a genuine, shot-table hold.

Analysis scripts and images: `snowsniper/reviews/qc/` (rep.py, motion.py, stale.py, sync2.py, audio_qc.py, strip_*.jpg, zoom_*.png).
