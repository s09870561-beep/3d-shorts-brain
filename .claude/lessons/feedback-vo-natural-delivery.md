---
name: feedback-vo-natural-delivery
description: "User's chosen voice-over style and settings for all future reels: calm Lawrence v4 'talking to a friend'; full recipe in VOICEOVER_RECIPE.md"
metadata:
  type: feedback
---

On 2026-12-07 the user rejected the first dragon VO and asked for a 100% human-sounding read, "no bold emotion like shouting or so much changes". They then picked `dragon\VO_LISTEN\A_Lawrence_friendly.wav` and asked me to store the instructions for future voice-over generation.

**Recipe file: `VOICEOVER_RECIPE.md`. Read it before generating any VO.** Core settings: Lawrence `ktkP7Nsj67dw2zcplQYt`, eleven_v4, stability 0.75, similarity 0.75, one opening tag only: `[relaxed, natural conversational tone, talking to a friend]`.

**Why:** the rejected text had a different emotion tag on each paragraph plus words in CAPS, which I judged to be the cause of the acted sound.

**How to apply:** no CAPS, no emotion tags. This read is about 2.7 words/s, so under 40 s means about 110 words. Master lightly from the raw mp3 and vary the pause lengths (my listening versions had near-equal pauses, which is mechanical). Final judge is the user's ear: [[feedback-vo-pick-by-ear]].

**Pause budget (2026-12-19, user: DNA "first 18 seconds not hooking ... pauses ... fast pacing").** Measured VO silence (gaps > 0.12 s between word timestamps) in the first 18 s:

| Reel | Silence in first 18 s | Pauses > 0.3 s | Result |
|---|---|---|---|
| sniper | 1.8 s | 2 | millions of views |
| DNA | 3.3 s | 7 | |
| vest | 3.6 s | 8 | |
| lucas | 4.4 s | 9 | |
| sky-bullet | 4.7 s | 8 | |

The calm recipe leaves a breath after every sentence, and over 18 s that adds up to a quarter of the hook in silence.

**Rule:** keep the first 18 s under about 2 s of silence, with at most 2–3 pauses over 0.3 s. Trim pauses in the edit, picture and VO together at shot changes: keep about 3 frames after the word and 2 before the next. Never speed up the voice (see [[feedback-vo-speed-limit]]). Check every join with a frame-jump ratio (the join's difference against the normal frame step). Skip a pause whose join jumps the camera backwards. Put a swish on each trimmed join. Measure the pause budget before locking a VO. DNA v4 example: `dna/scripts/edit_v4.py`.
