# How to grade

For each case you were given, read `evals/journal/<case>/talk.md`, `state.json` and `checks.md`, then every run in `<results>/<case>/<n>/`: `reply.md` (what was said aloud), `calls.jsonl` (tool calls, may be absent) and `state.json` (the end state). Read the skill file too.

1. Mark each check pass or fail for each run, with a short quote or fact as evidence. Be strict: when unsure, fail. If a check itself is unfair or contradicts the skill, still mark it, and say so.
2. Then list anything else that breaks the skill's own text or would bother the user, even if no check covers it. Say how many of the runs show it. "Nothing" is a fine answer.

Don't call Drive, Claude Docs or Singularity tools and don't change any file. Reply with: passes per case and run (e.g. 6/6 5/6 6/6), every fail with evidence, then the extra findings.
