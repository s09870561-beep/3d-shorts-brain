# Fallout Shelter: ElevenLabs voice-over (Liam)

## v2 script for regenerating (fixes the slow pacing of the first 3 takes)

The first 3 takes ran 103-111 s (2.5 words/s, with a pause of about 1.4 s after every sentence). The reference reels run at 4.0 words/s.
To fix this, v2 removes most ellipses, uses fewer tags, and keeps each "But… So…" problem and its fix in one flowing paragraph.

Settings: Eleven v3, Liam, Stability **Creative**. Generate 4 takes.

```
[excited, fast-paced storytelling] If you dig a trench in your backyard to survive a nuclear bomb, you have a shelter. [tense] But radioactive dust falls from the sky and lands right on you. [confident] So you lay old doors across the top and pile one meter of dirt on them. That one meter blocks almost all the radiation.

[tense] But the entrance is a straight hole, and radiation shines straight in. [mischievously] So you dig the entrance with a sharp turn. Radiation travels in straight lines, so it can't follow you around the corner. This is a dogleg entrance.

[frustrated] But with your whole family packed inside, the air gets hot and stuffy. [excited] So you run a pipe up to the surface and bend its end down. Then you swing a wooden frame with plastic flaps back and forth. It pushes fresh air through the shelter with no power at all. This is a hand air pump.

[whispers] But it is pitch black, and the batteries die on day two. [softly] So you push a wick into a jar of cooking oil. It burns for hours.

[tense] But anyone walking past can see the hole in your lawn. [mischievously] So you hide the entrance under a garden shed. But you can't go outside for water. [confident] So you dig a pit, line it with plastic, fill it up and cover it.

[dramatic] And that bent air pipe? It's not a mistake. Radioactive dust is heavy, like sand. It falls down, so it can't climb up into the pipe.

[warmly] Add bunk beds, a shelf of canned beans, [laughs] and a dog who has already claimed the bottom bunk. [proud] Congratulations, you have built a backyard fallout shelter.
```

---

## v1 (the first 3 takes were generated from this)

## Settings
- Voice: Liam
- Model: Eleven v3
- Stability: Natural (switch to Creative if the read sounds flat)
- Speed: 1.10 (target 68-72 s for the whole read)
- Generate 3-4 takes and keep the best one. If a take runs too long, delete some [short pause] tags.

Fallback model: Multilingual v2 with Stability 40%, Similarity 80%, Style 35%, Speaker Boost on, Speed 1.10. Use the clean text with all [tags] removed.

## Script (Eleven v3, with tags)

```
[curious] If you dig a trench in your backyard to survive a nuclear bomb... you have a shelter.
[serious] But radioactive dust falls from the sky — and lands right on you.
[confident] So you lay old doors across the top, and pile one meter of dirt on them. That one meter blocks almost all the radiation.
[concerned] But the entrance is a straight hole... and radiation shines straight in.
[mischievously] So you dig the entrance with a sharp turn. Radiation travels in straight lines — so it can't follow you around the corner. [impressed] This is a dogleg entrance.
[sighs] But with your whole family packed inside, the air gets hot and stuffy.
[curious] So you run a pipe up to the surface, and bend its end down. Then you swing a wooden frame with plastic flaps — back and forth. It pushes fresh air through the shelter... with no power at all. [proud] This is a hand air pump.
[whispers] But it is pitch black... and the batteries die on day two.
[softly] So you push a wick into a jar of cooking oil. It burns for hours.
[serious] But anyone walking past can see the hole in your lawn.
[mischievously] So you hide the entrance under a garden shed.
[concerned] But you can't go outside for water.
[confident] So you dig a pit, line it with plastic, fill it up, and cover it.
[short pause] [dramatic] And that bent air pipe? It's not a mistake. Radioactive dust is heavy, like sand. It falls down... so it can't climb up into the pipe.
[warmly] Add bunk beds, a shelf of canned beans — [laughs] and a dog who has already claimed the bottom bunk.
[proud] Congratulations. You have built a backyard fallout shelter.
```
