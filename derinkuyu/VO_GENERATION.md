# Derinkuyu: ElevenLabs Voice-over Sheet (Liam, 3 parts)

**Voice:** Liam, ElevenLabs default voice, ID `TX3LPaxmHKxFdv7VOQHJ`.
Brian was dropped because he is too deep and slow for this style.

**Copy-paste text:** `vo_parts/A_hook.txt`, `B_main.txt` and `C_ending.txt`. The older 7-part split (`P1…P7`) is there for re-rolling a single sentence.
**Takes:** save to `vo_takes/` as `A_hook_t1.mp3`, `B_main_t1.mp3` and so on.

## Target, measured from the reference narrator

| Item | Target |
|---|---|
| Pitch | median **125 Hz** (120–129 Hz), mid-range, not deep |
| Pitch movement | **about 4 semitones**: lively and conversational |
| Pace | **4.0 words/s**; gaps between words 0.02–0.05 s |
| Loudness | voice-over −16 LUFS |

## Global settings: the same for all 3 parts

| Setting | Value | Why, for Liam |
|---|---|---|
| Model | **Eleven Multilingual v2** | Most consistent tone between separate generations. |
| Speed | **1.15** | Liam is naturally quicker than Brian. Use 1.20 only if the hook measures under 3.4 words/s. |
| Similarity | **75%** | |
| Style exaggeration | **0%** | Liam is already energetic, and style adds over-acting. |
| Speaker boost | **On** | |
| Output | WAV / PCM 44.1 kHz, or MP3 192 kbps | |

Stability is the only setting that changes per part, and only by about ±5%.

## Parts

| Part | Stability | Plays over | Delivery | Takes |
|---|---|---|---|---|
| **A_hook** (23 words) | **40%** | Sunlit hillside, family digging, raiders walking in | Most energy, curious, starts strong on "If you dig" | 8–10 |
| **B_main** (174 words) | **45%** | Stone door, air shafts, well, stables, the pull-out down 85 m | Steady explainer, even energy | 3–4 |
| **C_ending** (69 words) | **50%** | Crawl tunnel, goat, lamps fading, wall breaking, final wide shot | Knowing on the twist, warm on "Congratulations" | 4–6 |

**How to adjust:**
- If Liam sounds **hyped or "YouTuber-ish"**, raise stability by 5–10%.
- If he sounds **flat**, lower it by 5%. Don't go below 35%: under that the tone drifts between parts.

## Text rules

- Paste each part as **one paragraph**: no line breaks, no "…" or "—".
- If one sentence in B comes out wrong, re-generate just that sentence from `P2–P5` with the same settings, and I'll splice it in.
- "Deh-rin-koo-YOO" is the pronunciation respelling. If he says it wrong, try `Dehrinkooyoo`, then `Derin Kuyu`.

## Re-roll a take if

- a word is mispronounced or stressed oddly
- there's a breath or click at the start or end
- there's a pause longer than about 0.4 s inside a sentence
- the energy is clearly different from the other parts

## Post-processing (I do this once the takes are in `vo_takes/`)

1. Transcribe every take with Whisper and flag mispronunciations.
2. Measure pitch, pitch movement and pace against the target above.
3. Trim the silences; join A, B and C with a 0.05 s gap. Shorten pauses over 0.25 s down to 0.12 s.
4. Apply `atempo`, up to a maximum of 1.20, to reach about 4.0 words/s. If the read is still over about 70 s, allow the video to run to 72 s rather than speed it up further.
5. Apply a 60 Hz highpass and a light de-ess, then loudnorm to −16 LUFS, true peak −1.5.
6. Generate word timestamps; they drive the captions and the beat-sheet keyframes in `SCRIPT.md`.
