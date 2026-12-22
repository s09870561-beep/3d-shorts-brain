# Writers' room (script + shot table before any Blender work)

Five agents in `.claude/agents/`, all following `.claude/writers/BRIEF.md`:

| Order | Agent | Writes to `REEL_DIR/writers_room/` |
|---|---|---|
| 1 | `topic-strategist` | `01_topic.md`: is this the best topic? Saturation, scores, titles |
| 2a | `hook-writer` | `02_hooks.md`: 12+ hook packages, ranked |
| 2b | `story-writer` (in parallel with 2a) | `03_story.md`: 3 VO versions + fact table |
| 3 | `visual-director` | `04_visual.md`: frame 1, picture per line, assets, shot table |
| 4 | Script-lock reviews (in parallel): `fact-check-reviewer`, `story-script-reviewer`, `hook-retention-reviewer` (script-only mode: no video yet) | `reviews_fact.md`, `reviews_story.md`, `reviews_hook.md` |
| 5 | `showrunner` | final `SCRIPT.md`, `SHOT_TABLE_v*.md`, `vo_hook.txt`, `vo_body.txt`, `HANDOFF.md`, `05_decisions.md` |

How to run it: tell Claude "run the writers' room on <REEL_DIR>". If a new agent type isn't loaded yet in the session, a general-purpose agent can be told to read `.claude/agents/<name>.md` and act as it.
After the showrunner: the owner approves the shot table and picks the VO by ear, then the teammate builds.
