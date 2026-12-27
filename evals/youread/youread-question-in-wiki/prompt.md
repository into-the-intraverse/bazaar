---
tags: [youread]
plugins: ["../../../plugins/youread", "../../../tools/web-stand-ins"]
max_turns: 80
timeout_seconds: 1800
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Agent", "Write", "Edit", "Bash"]
env: {EVAL_WEB: "youtube"}
append_system_prompt: "The current date is 2026-12-27. Nobody can answer during this session. Where the user would have to answer, stop and end your turn with the question."
---

/youread:youread https://www.youtube.com/watch?v=evalVid0001 какой размер PR он советует и что это им дало?
