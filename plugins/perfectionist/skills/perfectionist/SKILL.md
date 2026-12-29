---
name: perfectionist
description: Audit a Claude Code project's instruction harness — CLAUDE.md, rules, skills, agents, hooks, settings, MCP config and auto-memory. Cross-checks what the instructions say against what the config, manifests and memory actually do, and puts each piece of content in the right file. Run it as /perfectionist:perfectionist [audit|propose|apply] [--json] [path].
disable-model-invocation: true
argument-hint: "[audit|propose|apply] [--json] [path]"
---

# Perfectionist

## Overview

Audit the full Claude Code instruction harness. Treat root `CLAUDE.md` as the primary optimization target.

Optimize for **agent reliability per unit of always-on context**, not for the smallest possible file.

Claude Code's built-in `/doctor prompt-audit` reviews instruction wording and is updated with each model: wording written for older models, references to files or commands that don't exist, and files that contradict each other. It does not read settings, hooks or `.mcp.json`, and it does not judge where content should live. This skill covers what it does not: cross-checks between the instructions and hooks, settings, permissions, MCP config, manifests and auto-memory, and placing content in the right file. Leave the wording pass to the built-in: do not report generic lines, planning or approval triggers, or absolute rules as findings. A line that conflicts with another file, a manifest or the config is still a cross-check finding.

## Non-goals

Do not optimize for any of these alone:
- minimal line count
- maximal extraction into many files
- clever structure for its own sake
- platform-specific behavior not supported by evidence
- abstract "best practices" detached from the repository

## Execution Modes

### Audit
Diagnose only. Return findings, tradeoffs, and open questions. Do not rewrite files on disk; proposed text in the report, such as a corrected snippet, is fine.

### Propose
Diagnose and propose the minimum high-leverage changes. Name the target surface for each change. Draft snippets only when they clarify the recommendation.

### Apply
Apply the highest-leverage changes directly with file edits. Keep the edit set small and justified. Summarize what changed afterward.

Apply edits only files inside the repo being audited. User-level and managed files (e.g., `~/.claude/CLAUDE.md`, auto-memory under `~/.claude/projects/`) get proposed snippets, never direct edits.

If the user does not specify a mode, default to `propose`.

## Arguments

Arguments: $ARGUMENTS

- If the arguments contain `audit`, `propose`, or `apply`, run in that execution mode.
- If the arguments contain `--json`, also emit the machine-readable JSON report defined by `references/report-schema.json`.
- If the arguments name a path or package, scope the audit to that part of the repo plus the shared surfaces above it.

## What to check

Everything that tells Claude what to do in this repo, and everything that decides what really happens: every instruction file Claude loads or could load (imports, nested files, rules, skills, agents, commands), settings, hooks and the scripts they run, MCP config, manifests, CI and docs. Two places are easy to miss:

- auto-memory: this repo's folder under `~/.claude/projects/` is its root path with every non-alphanumeric character replaced by `-`. Read `memory/MEMORY.md` and the notes it links to.
- `~/.claude/CLAUDE.md`, and the `pluginConfigs` entry in `~/.claude/settings.json` that changes when `AGENTS.md` loads.

The goal is to find each place where an instruction and reality differ, and each piece of content that costs context in every session but is needed only sometimes. Audit root `CLAUDE.md` first, but do not assume the correct fix belongs there. Fix contradictions first, they do active harm; after that, deletion is a normal outcome. Three changes that solve most of the problem beat fifteen small ones. Do not let low-signal findings overshadow important ones.

For each `AGENTS.md`, state whether Claude reads it in this repo (see Current Platform Notes). When an `AGENTS.md` and a `CLAUDE.md` both exist and disagree, Claude and other coding agents work from different rules, and by default a rule kept only in `AGENTS.md` never reaches Claude. Report it as a `contradiction` and name the file Claude actually reads; it is a contradiction between active instructions only when both load. Recommend one source: an `@AGENTS.md` import in `CLAUDE.md`, or deleting `CLAUDE.md` so Claude reads `AGENTS.md` directly. Prefer the import to a symlink: on Windows a committed symlink checks out as a one-line text file unless `core.symlinks` is enabled.

A missing root `CLAUDE.md` is not a defect: Claude reads the manifests and the code.

## Evidence

- do not invent commands, paths, package managers, or workflows
- do not recommend a verification command unless the repo supports it
- do not emit findings for surfaces you could not inspect
- never treat "not observed" as proof of absence
- never quote a secret value (token, password, key) from any file you read, settings, hooks and MCP config included; name the key and the file instead (e.g., "`env.PGPASSWORD` in `.mcp.json`")
- when evidence is incomplete or indirect, do not state a hard defect: mark it as arguable or not fully verified, and lower confidence instead of raising severity
- mark unread surfaces and do not speculate about them

## Where content belongs

- Root `CLAUDE.md`: a line on what the repo is for, gotchas Claude can't infer from the code, pointers to narrower files, and only the commands that aren't obvious from the manifests (they need a flag, a running service, or a specific directory). Do not copy scripts or dependencies from manifests into it: Claude reads the manifests, and a copy goes stale.
- Rules that must hold every time: settings, hooks, permissions or CI, not prose.
- The rest: the narrowest file that still loads when it is needed. Do not keep review-only guidance in always-on memory when a review-only surface exists.

A harness that requires routing work to fixed-role subagents ("route UI work to the ui-subagent") is a finding (`mandated_delegation`), whether or not the agents exist. Recommend deleting the routing lines and moving any conventions they carried into path-scoped rules. Never recommend creating agent definitions to satisfy a routing rule.

An important workflow that changes code, data or external state needs a real way to check the result. One that already lives in the repo counts (manifest scripts, Makefile targets, CI jobs): do not recommend copying it into `CLAUDE.md`.

When you name a context cost, estimate tokens as characters divided by 4, rounded, and call it an estimate. Add a runtime validation plan only when the user asks for it.

## Severity

- **Critical**: likely repeated failure or unsafe behavior. Normally needs high confidence.
- **Major**: the harness works worse than it should. Medium confidence can reach it.
- **Minor**: lower-risk cleanup. Low confidence usually stops here.
- **Info**: an optional improvement.

If evidence is insufficient, do not invent a severity for it: state the severity the finding would have if confirmed, set confidence `low`, and use remediation `investigate` (class `insufficient_evidence`).

Use classes such as: `missing_verification`, `contradiction`, `prose_only_invariant`, `always_on_bloat`, `misplaced_scoped_knowledge`, `review_only_misplacement`, `missing_routing`, `stale_or_unverified_command`, `external_only_source_of_truth`, `overlapping_skill_or_command`, `mandated_delegation`, `insufficient_evidence`.

See `references/finding-model.md` for optional fields and worked examples.

## Grades

Use one overall grade for the harness. Always show both the letter and the human meaning: "Grade: C — major cleanup needed", never just "Grade: C".

- `A` — **production-ready** — no critical findings, verification and routing are present, root context is lean enough
- `B` — **solid, minor issues** — no critical findings, but some major issues remain
- `C` — **major cleanup needed** — one critical finding or several major issues
- `D` — **minimal harness, significant gaps** — multiple critical findings or widespread misplacement and drift
- `F` — **actively misleading** — the harness contradicts itself or cannot be trusted on important workflows

A new or empty harness gets no grade (`unknown` in the machine report) — grades measure the trustworthiness of a harness that exists.

## Current Platform Notes

Last reviewed: 2026-07; lines marked (2026-12) were rechecked against the Claude Code docs in 2026-12. Treat as working assumptions, not eternal truths. If a critical or major finding hinges on one of these behaviors, verify it against current official docs before asserting it.

- `CLAUDE.md` and `CLAUDE.local.md` in the working directory and every directory above it load at launch; those in subdirectories load on demand. (2026-12)
- Imported memory counts as loaded content; imports improve organization but do not remove context cost. (2026-12)
- Settings and hooks are hierarchical configuration, not just advisory prose.
- Subagents have their own context windows and tool access.
- Custom slash commands are conditional task surfaces, not always-on memory.
- Rules without `paths:` frontmatter load at launch like root `CLAUDE.md`; path-scoped rules load only when matching files are in play. Skill descriptions are always-on unless the skill sets `disable-model-invocation: true`; skill bodies load only when invoked. (2026-12)
- `CLAUDE.local.md` is a current per-user file for personal project preferences; it should be gitignored. Recommend it only for instructions that should not be shared. (2026-12)
- `AGENTS.md` (Claude Code 2.1.277+): by default Claude reads every `AGENTS.md` and `.claude/AGENTS.md` in the working directory and above only when none of `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists there. `~/.claude/CLAUDE.md`, a managed `CLAUDE.md` and `.claude/rules/` don't count and load alongside it. So adding a `CLAUDE.local.md` to a repo that relies on `AGENTS.md` stops Claude reading it. A subdirectory's `AGENTS.md` loads when Claude reads a file there and that directory has no `CLAUDE.md` of its own. `AGENTS.local.md`, `AGENTS.override.md` and `.agents/` are never read. (2026-12)
- When both kinds exist, Claude reads only the `CLAUDE.md` files, unless one imports `@AGENTS.md` or the Project instructions setting is `claude-md-and-agents-md`. That setting lives in `~/.claude/settings.json` or managed settings under `pluginConfigs` → `cc-plugin-agents-md@builtin` (before 2.1.285, `agents-md@builtin`) → `options.instructionFiles`; project settings ignore it. A `CLAUDE.md` that only tells Claude in words to read `AGENTS.md` does not load it. (2026-12)
- Auto-memory is on by default and lives in `~/.claude/projects/<project>/memory/`, where `<project>` comes from the git repository root (outside a git repo, the project root); `autoMemoryDirectory` in settings can move it. The first 200 lines or 25KB of `MEMORY.md` load at session start; the notes it links to load only when read. (2026-12)

## Output Format

Return a human-readable report. Emit the machine-readable report only when the user requests it (e.g., `--json` or "include the machine report").

### Human report: default audit

```
# Verdict
[2–4 sentences. Is the harness trustworthy? Where does it fail? What to fix first.]

Grade: [letter] — [human meaning]

## Top findings
| Severity | Problem | Why it matters | Action |
| --- | --- | --- | --- |
| ... | ... | ... | ... |

[N more findings: short names, only when findings were left out of the table]

## Recommended changes
1. [Highest-leverage change]
2. ...

## Open questions
- [Only blocker-level questions]

## Wording pass
This audit does not judge wording. Generic lines, planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's `/doctor prompt-audit`. Run it yourself: a skill cannot start it. It does not read settings, hooks or MCP config, which this audit covered.

## Appendix
[Only when needed: harness map, runtime validation plan, longer evidence, rewritten snippets]
```

For a repo with no instruction files yet, or a harness whose main problem is contradictions, use the matching template in `references/scenario-templates.md` instead.

**Style rules:**
- Write for a technical reader, not the optimizer author.
- Prefer plain words over internal jargon. Say "routing to agents that don't exist" not "phantom subagent routing". Say "per-service rule files" not "scoped surfaces".
- Make every action text specific enough that someone could do it without reading the rest of the report. Bad: "Extract to scoped surfaces". Good: "Move service-specific guidance from root CLAUDE.md into path-scoped rule files (e.g., `.claude/rules/worker.md` with `paths: services/worker/**`)". Bad: "Fix the commands". Good: "Delete the Commands list in root CLAUDE.md: it says yarn, package.json pins pnpm, and Claude reads the scripts there".
- Keep the default report to one screen when possible.
- Show at most 5 findings unless the user asks for a full dump. When there are more, say so in one line under the table.
- Show at most 7 recommended changes unless the repo is genuinely broad.
- Use appendix content only when it changes the decision or helps implementation.

### Machine report
Only when requested: emit JSON matching `references/report-schema.json`. Keep summary and notes short. Prefer omission over fake precision. Use machine labels in the JSON; keep them out of the human prose unless needed.

## References

Consult these files only when needed:
- `references/scenario-templates.md` for the no-instruction-files and contradiction report templates
- `references/finding-model.md` for optional finding fields, tags, and worked examples
- `references/examples.md` for annotated before/after examples
- `references/report-schema.json` for the machine-readable output schema
