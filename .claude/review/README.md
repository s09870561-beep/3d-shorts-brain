# Review panel: how to run it

There are 15 reviewer agents in `.claude/agents/`. Each owns one craft, and all of them follow `BRIEF.md`.

| Agent | Craft |
|---|---|
| hook-retention-reviewer | first 3 s, swipe risk, pacing, open loops, rewatch loop |
| story-script-reviewer | stakes, escalation, show-don't-tell, VO vs picture |
| fact-check-reviewer | every claim, number, name, uniform, date (sources) |
| camera-movement-reviewer | one-camera flow, easing, motivation, transitions, blur, loop seam |
| lens-optics-reviewer | focal length, DoF and focus, scale cues, POV optics, lens FX |
| lighting-reviewer | key/fill/rim, separation, exposure, motivation, continuity |
| color-grade-reviewer | colour script, 60-30-10, skin, phone saturation, grade continuity |
| character-animation-reviewer | pose, weight, contacts, faces and eyes, secondary motion, depth and volume |
| composition-depth-reviewer | 9:16 safe zones, Shorts UI, eye trace, depth layers, clutter |
| lookdev-materials-reviewer | PBR, CG tells, texture resolution, asset cleanup, environment |
| vfx-reviewer | volumes, flashes, particles, glints, overlays, artefacts |
| sound-design-reviewer | loudness, phone and mono, masking, sync, whooshes, music |
| captions-graphics-reviewer | caption timing and spelling, stats, legibility, placement |
| technical-qc-reviewer | frame count, black/frozen frames, codec, sync, loop (PASS/FAIL) |
| studio-director-reviewer | whole-reel verdict, packaging, merges all reports into one ranked fix list (run LAST) |

## When
- **Gate 2 (preview):** all 14 craft reviewers, then the director. Fix the blockers before the final render, because a full-res render costs many hours.
- **Gate 3 (final master):** technical-qc, captions, sound, hook-retention and fact-check, then the director.
- **Hero frame (Gate 1):** lighting, colour, lookdev, composition, lens. Run them on the hero stills.

## Steps
1. Build the evidence pack (CPU only, about 1-2 min):
   ```
   python .claude/review/make_evidence.py REEL_DIR REEL_DIR/previews/X_preview.mp4 --nocaps REEL_DIR/previews/X_preview_nocaps.mp4 --audio REEL_DIR/audio/mix.wav
   ```
2. Launch the craft reviewers in parallel, all in one message.
   - Prompt: "Review REEL_DIR at Gate N. Video: ..., no-captions: ..., mix: ..., stems: ... GPU is BUSY / FREE."
   - If the agent types aren't loaded in the session yet, launch general-purpose agents with "Read .claude/agents/<name>.md and act as that agent".
3. When all have written `REEL_DIR/reviews/<name>.md`, run studio-director-reviewer. It writes `00_DIRECTOR_SUMMARY.md`.
4. The main session applies the must-fix list. Recurring findings become lessons in `.claude/lessons/`.

Reviews are advice. The user's ear and eye and their recorded verdicts win. No reviewer edits production files.
