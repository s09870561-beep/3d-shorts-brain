# Voice-over recipe (use for every new reel)

Based on the take the user picked for the dragon reel on 2026-12-07. Reference sound: `dragon\dragon_vo_v2_LOCKED.wav`.

## 1. The sound we want
A real person calmly telling a friend something interesting. No shouting, no acted emotion, no big mood changes between lines.

## 2. Generate
| Setting | Value |
|---|---|
| Voice | Lawrence, ElevenLabs id `ktkP7Nsj67dw2zcplQYt` |
| Model | `eleven_v4` (never Multilingual v2: rejected as "AI generated") |
| Stability | 0.75 |
| Similarity | 0.75 |
| Tag | one only, at the very start: `[relaxed, natural conversational tone, talking to a friend]` |

Text rules:
- No words in CAPS, no exclamation marks, no second tag, no emotion tags (urgent, tense, awestruck, deadpan).
- Plain short sentences. Blank line between thoughts. Let the words carry the drama.
- This read runs at about 2.7 words/s. For a reel under 40 s, write about 110 words. If it runs long, cut words; do not speed the voice up.

Command (from `dragon\`, copy the script for a new reel):
`python gen_vo_natural.py <name> 0.75 <seed> <textfile> ktkP7Nsj67dw2zcplQYt`

Example text: `dragon\vo_tts_natural_talk.txt`.

## 3. Choose
Make 2-3 takes, put light listening versions in `<reel>\VO_LISTEN\`, and let the user pick by ear. Their ear beats any measurement.

## 4. Edit lightly (script: `dragon\vo_takes\master_A\master_A.py`)
- Always start from the raw mp3, not the listening version.
- No time-stretch, no pitch change, no tone EQ. Only a 60 Hz high-pass.
- Keep natural breaths.
- Pauses: shorten only, never lengthen, and never make them all the same length.
  - About 0.17-0.24 s inside one idea.
  - About 0.24-0.32 s when a new idea starts.
  - As performed before a joke, a twist or a reveal.
- Phrase levels: at most 1.2 dB up or down. Gentle de-ess (max 3.5 dB), gentle 1.8:1 compression.
- Cut the click at the end of the file. Leave about 0.25 s of silence for the loop.
- Finish at -15.5 LUFS, true peak -1.5 dB, 48 kHz 24-bit mono, length a whole number of frames at 30 fps.

## 5. Check
- Whisper must return every word of the script.
- Every cut must sit in silence (below -75 dB).
- Tone within about 1 dB per band of the version the user picked.

## 6. Lock for animation
- Save as `<reel>_vo_LOCKED.wav` (then `_v2_LOCKED`, and so on), read-only. Never overwrite a locked file.
- Place word starts on the spectrogram (`spec_a.py`, `stamps_A.py`). Whisper and ElevenLabs times are too loose to animate to (off by 0.1-0.4 s).
- Write `<reel>_timestamps.json`: words, beats, pauses and impact cues (the loud part of words such as "slams").
- If a voice-over is replaced, move the old audio, timestamps and shot table to `vo_takes\superseded_*` and re-time the shot table.

## 7. The hook gets its own take (added 2026-12-13, meteor reel)
The user rejected the all-calm read because the hook sounded too calm and steady. The calm recipe is for the body; the first line needs energy.
- Generate the hook separately: hook text plus the next sentence (for a natural run-in), Lawrence eleven_v4, **stability 0.5**, tag `[energetic, punchy, gripping storyteller]`. Result: pitch about +2-4 semitones over the calm read and a wider melody, same voice.
- Do not use: `[leaning in, low and urgent...]` or `[quietly intense...]` (deeper and quieter, still calm); `[urgent, alert...]` or `[excited, fast...]` (the model repeated the first line twice). A question form such as "That meteor? Won't hurt you." with an urgent tag gives a raised, near-shouted voice (pitch doubled).
- Splice: `meteor\vo_takes\splice.py <hook take> <body take> <out>` cuts at the quietest point of the pause after the hook (must be under -75 dB), merges the alignment, and checks the tone against the body's own reading of the same words. Then run the normal finish (`meteor\vo_takes\finish.py`).
- Whisper on a phone-quality model can mishear words depending on context (meteor: "Nearly" heard as "Only" on the same body audio in some splices). If one splice passes and another fails on identical body audio, it is Whisper, not the voice.
