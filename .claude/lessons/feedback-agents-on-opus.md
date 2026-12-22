---
name: feedback-agents-on-opus
description: "Owner wants video production on Opus: all 20 studio agents carry model: opus"
metadata:
  type: feedback
---

The owner said on 2026-12-22 that Opus is the right model for our video production. All 20 agents in `.claude/agents/` carry `model: opus`; do the same for any new one, and run build sessions with `/model opus`.

**Why:** without the line, an agent uses whatever model the session is set to, which can differ between the two laptops.
