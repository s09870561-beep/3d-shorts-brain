New-Item -ItemType Directory -Force -Path ".claude\rules" | Out-Null

@'
# Voiceover Direction, Pacing & Sound Design Rules

Apply these standards whenever scripting, directing AI voiceover takes, or mixing audio for 9:16 3D reels.

## 1. Human-First AI Voiceover Generation
- Break scripts into 4-6 short emotional chunks (2-3 sentences each); generate 2-3 takes per chunk and save them under `<project>\vo_takes\` to cherry-pick the strongest lines.
- Dial Stability to 35-50% (avoid 70%+ flat news-anchor reads), keep Style near 0%, and spell tricky proper nouns phonetically (e.g., "Coo-Chee" for Cu Chi).
- Use one clear emotion/pacing cue per shift (`[urgent]`, `[quiet, tense]`, `[confident, sly]`)—never stack conflicting cues on one line.
- If a key punchline still sounds robotic, flag it for a quick Speech-to-Speech (Voice Changer) pass using a human guide recording.

## 2. Timeline Pacing & Vocal Cleanup
- Break AI metronome gaps manually: tighten urgent threat gaps to 0.05-0.10s, and leave 0.25-0.35s of breathing room after major twists or visual payoffs so 3D action and SFX land cleanly.
- Vary speed by beat rather than globally (setup lines ~1.12x-1.18x; key reveals ~1.0x-1.05x). Keep subtle natural inhales—never gate out every breath.
- Vocal chain: High-Pass Filter (80-100 Hz) -> De-Esser (5-8 kHz to tame metallic AI sibilance) -> gentle Compression (3:1, 2-3 dB reduction).

## 3. Sound Design & Final Mix Targets
- Lay a subtle continuous ambience/room-tone bed across the entire reel so cuts never drop into dead digital silence.
- Layer hero impacts in 3 parts: low sub-thump + mid-range body (dirt/wood/metal) + crisp high tail (debris/pebbles).
- Duck music cleanly under speech and hard-mute music for 0.3-0.5s on major shock beats (lamp dying, abrupt stops, hard freezes).
- Final mix target: integrated loudness -14.0 to -15.5 LUFS, True Peak <= -1.0 dBTP, with speech clarity leading the mix and heavy SFX/whooshes tucked cleanly underneath.
'@ | Set-Content -Path ".claude\rules\voiceover-and-sfx.md" -Encoding UTF8