@'
# Viral Hook, Build-On Dopamine & Final Delivery Rules

## 1. Pre-Production Topic Validation Gate (Run Before Scripting)
Never start a Blender scene unless the topic passes all 5 checks:
1. One-Set Cutaway: Can the entire story live inside ONE growing 3D cross-section diorama?
2. 6+ Chained Visual Problems: Does Fix A logically trigger visible Problem B (no abstract history facts)?
3. Recognizable Delayed Payoff: Will viewers instantly recognize the final reveal ("Congratulations, you have built...")?
4. Physics "Aha" Twist: Is there one clever engineering detail to re-explain near the end ("is not X by mistake")?
5. Charm Beat: Is there a cozy prop + living animal/quirk right before the final line?

## 2. The 0-3 Second Swipe-Proof Hook Gate
- Frame 1 MUST already contain visual intrigue (cutaway depth, active weather, or threat in frame—never flat empty grass or dark void).
- Camera movement MUST start on Frame 1 (zero static warm-up).
- A major visual event (explosion flash, sudden rain/fire, ground breaking, fast drop) MUST land within the first 0.5-1.0s (Frames 15-30).

## 3. Build-On Animation & Graphic Overlay Spec ("The Dopamine Engine")
NEVER pop objects in with raw hide_viewport/hide_render toggles. Every fix lands on the exact spoken key noun using physical motion over 8-18 frames:
- **Stacking / Placement (stones, logs, props):** Fly in along a short parabolic arc with 2-frame overshoot/settle bounce + small dust puff on contact.
- **Growth / Terrain (mounds, plants, piles):** Scale up from Z = 0.01 with subtle ease-out bounce.
- **Carving / Excavation (pits, tunnels, channels):** Extrude/scale boolean cutters along the actual dig direction (downward or sideways).
- **Liquids / Gases (water trap, mist, smoke):** Rising liquid mesh or scrolling procedural flow shader that visibly reacts to obstacles.
- **3D Flow Arrows:** Thick beveled white 3D arrows (pale blue `#9FD8FF` for cool air/water) animating smoothly along a Curve modifier.
- **Highlight Outline ("This is a ___"):** Draw-on peach/orange (`#F5B88A`) emissive curve/grease-pencil outline tracing the named object for 1.2-1.8s.
- **Scale Stat Pop:** Bold yellow text with dark outline (e.g., "100+ KM") popping in near top-center for ~1.5s on the scale-up beat.

## 4. Final Assembly, Captions & Automated QA Gate (Remotion / FFmpeg)
- **Word-Synced Captions:** Extract exact word timestamps via Whisper; render 1 word at a time, Title Case, heavy rounded white sans (Fredoka/Baloo style), thin dark outline + soft drop shadow, hard swap, positioned at 52-58% height (keep active hero cutaway framed slightly above or below so captions never block key mechanics).
- **Audio QA Check:** Run FFmpeg `loudnorm` / `ebur128` verification before export—confirm integrated loudness `-15.5 LUFS (±0.5)`, Loudness Range `< 2.0 LU`, True Peak `<= -1.0 dBTP`, and continuous subtle ambience bed (zero dead digital drops below -40 dB).
- **Final Export:** 1080x1920, 30 fps (or 60 fps for ultra-smooth continuous glides), high-bitrate H.264/AV1 + 48 kHz stereo audio, ending with a clean 1.0-1.5s visual tail after the final spoken word (or exact Frame 1 loop match).
'@ | Set-Content -Path ".claude\rules\dopamine-and-delivery.md" -Encoding UTF8