New-Item -ItemType Directory -Force -Path ".claude\rules" | Out-Null

@'
# Viral 3D Cutaway Scriptwriting Rules

Follow these rules whenever writing or rewriting a voiceover script for a 9:16 3D cutaway short.

## 1. The Core Viral Structure (Second-Person "You Build It")
- **POV & Tone:** Always write in second-person ("you"). Never sound like a history lecture. No dates, no historical figures, and NEVER reveal the real-world name of the place/object until the final line.
- **Beat Blueprint:**
  1. **Hook (0-3s):** "If you [simple action] to [survive/solve threat], you have a [humble thing]." (Start with immediate stakes—zero warm-up).
  2. **Causal Problem -> Fix Loop (x6-7):**
     - "But [concrete, visible problem]."
     - "So you [one physical object or modification]."
     - Every ~2nd fix, name the real engineering term: "This is a [technical name]." (Triggers the peach `#F5B88A` highlight outline on screen).
     - **Chain the stakes:** Fix A must logically trigger Problem B (e.g., dig deeper -> red dirt pile outside; cook food -> smoke above trees).
  3. **Scale-Up (Optional):** "Now you [expand/multiply] until [big visual stat]." (Triggers the bold yellow stat pop).
  4. **The "Aha" Twist:** "And [earlier detail] is not [X] by mistake." Explain the clever physics or trap in 1-2 short sentences so the viewer feels smart.
  5. **The Charm Beat:** "Add a [cozy prop], a [daily prop], and a [cute animal/quirk that lives there]."
  6. **Delayed Payoff:** "Congratulations, you have built [the real-world landmark/thing]."

## 2. Visual-First & Noun-Sync Discipline
- **Show, Don't Explain:** Every problem MUST be visually obvious on a muted phone screen (smoke, collapsing dirt, dying flame, dripping water, stuck soldier). Delete any sentence that cannot be animated.
- **One Object Per Fix:** Each fix must be a single physical object or carving action that can animate in within ~1.5 seconds.
- **Land on the Key Noun:** Structure sentences so the visual build event hits directly on the key noun ("lid", "fire", "water", "termite mounds").

## 3. Pacing, Word Count & Readability
- **Target Length:** 260-280 words for a 68-70s short (~3.9-4.0 words/sec, ~235 wpm), ending 1.0-1.5s before the video ends. (Only use 180-200 words if the user explicitly asks for a shorter 50-55s cut).
- **Sentence Length:** Strictly 6-14 words per sentence. Use short, concrete, everyday words (Grade 5-6 reading level). Ban academic jargon, passive voice, and long clauses.
- **Break Repetitive Rhythm:** Keep the "But / So" causal engine, but vary sentence length slightly so the voice doesn't sound like a robotic loop.

## 4. Voiceover-Ready Formatting
- Write numbers as spoken words ("over a hundred kilometers", not "100+ km" in the VO text).
- Spell tricky proper nouns phonetically in a separate TTS-ready copy if needed (e.g., "Coo-Chee" for Cu Chi).
- Use crisp periods and em-dashes to force natural 0.2-0.3s micro-pauses on twists and reveals.

## 5. Mandatory Script Deliverable Format
When asked to write a script for a new topic, ALWAYS output:
1. **Clean Copy-Paste VO Script** (with word count and estimated runtime at 4.0 words/s).
2. **Beat & Visual Sync Table:** `Beat | VO Line | Key Noun (Build Trigger) | 3D Cutaway Visual Event | Graphic/Highlight Cue`
3. **Packaging:** Title (`How a [Humble Thing] Becomes [The Real Thing]`), 2-line description, and 6-7 relevant hashtags.
'@ | Set-Content -Path ".claude\rules\script-writing.md" -Encoding UTF8