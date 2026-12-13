# Scenario Templates

Two templates that replace the default audit template in `SKILL.md` when the scenario fits.

## No instruction files yet

Use when the repo has no `CLAUDE.md`, `.claude/` directory, or other instruction files. No grade.

```
# Verdict
Nothing is broken. This repo has no instruction files, and it does not need them yet: Claude reads [the manifests that exist] for the stack and the commands. Add a root CLAUDE.md when there is a gotcha Claude can't infer from the code.

## Optional first line
[At most one line on what the repo is for. Omit this section when the manifests already make it clear.]

## Findings
[Only when user-level memory, auto-memory or settings conflict with the repo. Otherwise omit.]

## Open questions
- [Only when a gotcha is suspected but not confirmed]
```

## Contradiction debug

Use when direct contradictions between active surfaces are the main problem.

```
# Verdict
The harness contains direct contradictions. Fix these before any cosmetic cleanup.

Grade: [letter] — [human meaning]

## Contradictions
| Surface | Conflict | Canonical fix |
| --- | --- | --- |
| ... | ... | ... |

## Corrected snippet
[Short corrected snippet. Where the contradiction comes from a copy of manifest facts, delete the copy instead of correcting it.]

## Follow-up
- [Optional next step]

## Wording pass
[The same section as in the default template]
```
