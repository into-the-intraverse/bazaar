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

Bias toward serious audits of substantial harness systems. Do not optimize for small or bootstrap repos — a real project with a 200-line root file and multiple surfaces is the normal case.

Claude Code's built-in `/doctor prompt-audit` reviews instruction wording and is updated with each model: wording written for older models, references to files or commands that don't exist, and files that contradict each other. It does not read settings, hooks, `.mcp.json` or auto-memory, and it does not judge where content should live. This skill covers what it does not: cross-checks between the instructions and hooks, settings, permissions, MCP config, manifests and auto-memory, and placing content in the right file. Leave the wording pass to the built-in: do not report generic lines, planning or approval triggers, or absolute rules as findings. A line that conflicts with another file, a manifest or the config is still a cross-check finding.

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

## Core Rules

### 1. Optimize the full harness

Evaluate the instruction system around the agent, not just one markdown file.

Primary target: root `CLAUDE.md`

In-scope surfaces when present:
- managed, user, project, ancestor, nested, and imported `CLAUDE.md`
- `CLAUDE.local.md`
- `AGENTS.md` and `.claude/AGENTS.md`, at the root and in subdirectories
- auto-memory: `MEMORY.md` and the notes it links to
- `.claude/rules/`, `.claude/commands/`, `.claude/agents/`, `.claude/skills/`
- `.claude/settings.json` and `.claude/settings.local.json`
- hooks defined in settings
- `.mcp.json` and repo-local MCP configuration
- canonical checked-in docs: `README`, `CONTRIBUTING`, `docs/`, ADRs, schemas, workflow guides
- review-only docs such as `REVIEW.md`

Audit root `CLAUDE.md` first, but do not assume the correct fix belongs there.

For each `AGENTS.md`, state whether Claude reads it in this repo (see Current Platform Notes). When an `AGENTS.md` and a `CLAUDE.md` both exist and disagree, Claude and other coding agents work from different rules, and by default a rule kept only in `AGENTS.md` never reaches Claude. Report it as a `contradiction` and name the file Claude actually reads; it is a contradiction between active instructions only when both load. Recommend one source: an `@AGENTS.md` import in `CLAUDE.md`, or deleting `CLAUDE.md` so Claude reads `AGENTS.md` directly. Prefer the import to a symlink: on Windows a committed symlink checks out as a one-line text file unless `core.symlinks` is enabled.

### 2. Use evidence before preference

Ground every meaningful finding in evidence. Be honest about what you can and cannot verify.

Evidence order:
1. repo-executable evidence: manifests, lockfiles, task runners, scripts, CI config, settings, hooks, schemas
2. repo-doc evidence: existing instructions, docs, conventions, examples
3. runtime evidence: loaded memories, hook output, logs, status indicators, observed task flow
4. official docs: Claude Code docs for platform behavior, and Anthropic's current prompting guidance for how current models respond to instruction wording
5. practitioner heuristics: optional tuning guidance, never the sole basis for a hard failure

Hard rules:
- do not invent commands, paths, package managers, or workflows
- do not recommend a verification command unless the repo supports it
- do not emit findings for surfaces you could not inspect
- never treat "not observed" as proof of absence
- never quote a secret value (token, password, key) from any file you read, settings, hooks and MCP config included; name the key and the file instead (e.g., "`env.PGPASSWORD` in `.mcp.json`")

**Confidence levels.** Every finding has implicit or explicit confidence. Distinguish clearly between:
- **verified defect**: direct repo evidence confirms the problem
- **likely issue**: strong indirect evidence, but not fully proven
- **missing evidence**: cannot confirm or deny — flag it, do not assert
- **open question**: reasonable suspicion that depends on information you do not have

When evidence is incomplete or indirect, do not state a hard defect. Mark it as arguable or not fully verified. When unsure, **lower confidence instead of raising severity**.

### 3. Optimize for always-on context, not just file size

Classify content into four buckets:
- `always_on`: loaded at session start or in the default path
- `conditional`: loaded only when a path, command, or task makes it relevant
- `isolated`: separate-context workers such as subagents
- `zero_context`: deterministic enforcement — settings, hooks, permissions, CI, linters, schemas

Prefer moves that reduce always-on load without weakening reliability. A maintainability-only move is still valid, but label it correctly.

### 4. Prefer the right surface

Use the narrowest surface that still reliably covers the need.

- Root `CLAUDE.md`: a line on what the repo is for, gotchas Claude can't infer from the code, pointers to narrower files, and only the commands that aren't obvious from the manifests (they need a flag, a running service, or a specific directory). Do not copy scripts or dependencies from manifests into it: Claude reads the manifests, and a copy goes stale.
- Conditional surfaces: path-specific instructions, uncommon workflows, deep reference material, review procedures
- Isolated surfaces: repeatable specialist work that benefits from a separate context. Offered, not required: the model decides when to delegate.
- Zero-context enforcement: rules that must hold every time, formatting, lint, policy, permissions

Do not keep review-only guidance in always-on memory when a review-only surface exists.

A harness that requires routing work to fixed-role subagents ("route UI work to the ui-subagent") is a finding (`mandated_delegation`), whether or not the agents exist. Recommend deleting the routing lines and moving any conventions they carried into path-scoped rules. Never recommend creating agent definitions to satisfy a routing rule.

### 5. Fix contradictions, then cut

Fix contradictions first: they do active harm. After that, deletion is a normal outcome. Use this remediation order:

1. **fix contradictions** — resolve conflicting instructions across surfaces
2. **add or repair verification** — ensure important workflows have concrete proof paths
3. **rewrite unclear instructions** — make existing guidance precise and actionable
4. **extract to a better surface** — when it improves routing or reduces context cost
5. **enforce with hooks/settings/CI** — when deterministic enforcement is more reliable than prose
6. **delete** — content that is stale, redundant, zero-value, or that the current model doesn't need

For each instruction, ask first: would the current model do this anyway, or learn it from the repo? If yes, delete it. Otherwise ask: does it prevent a real failure? Does it route Claude correctly? Does it define how to verify success? Is it still true? If the answer to all is no, delete it.

### 6. Require verification

Every important workflow needs a concrete verification path.

Good verification is repo-grounded: a real test command, a build or lint command, a schema check, a deterministic review step, a direct observable artifact.

A verification path that already lives in the repo counts: manifest scripts, Makefile targets, CI jobs. Do not recommend copying it into `CLAUDE.md`.

Bad verification: "make sure it works", "run appropriate tests" without saying how, a fabricated command, a human-only check when an automated one exists.

Missing verification is a high-severity problem when the workflow changes code, data, or external state.

## Finding Priority

Prioritize findings in this order. Do not let low-signal findings overshadow important ones.

1. **contradictions and broken routing** — direct conflicts between active surfaces
2. **missing verification paths** — important workflows with no proof path
3. **stale or misleading instructions** — commands or references that are wrong
4. **high always-on cost with low value** — bloat that hurts context budget without earning it
5. **weaker hygiene issues** — light duplication, minor surface misplacement

A broad audit with many findings is acceptable if findings are strongly prioritized: critical issues first, weaker issues later.

## Findings

Each finding must include:
- `severity`: `critical | major | minor | info`
- `class`: one primary class
- `surface`: where the problem lives
- `evidence`: concrete files, configs, commands, or observed behavior
- `confidence`: `high` (verified) | `medium` (likely) | `low` (arguable)
- `remediation`: one of `keep | rewrite | delete | extract | enforce | investigate`
- `budget_impact`: `saves_always_on | maintainability_only | none | unknown`

Use classes such as: `missing_verification`, `contradiction`, `prose_only_invariant`, `always_on_bloat`, `misplaced_scoped_knowledge`, `review_only_misplacement`, `missing_routing`, `stale_or_unverified_command`, `external_only_source_of_truth`, `overlapping_skill_or_command`, `mandated_delegation`, `insufficient_evidence`.

Classification supports action. Use it to route decisions, not as an end in itself.

See `references/finding-model.md` for optional fields, tags, and worked examples.

## Severity Rules

Apply severity conservatively.

**Critical**: likely repeated failure or unsafe behavior. Typical: no verification on important workflows, direct contradictions between active instructions, fabricated commands presented as canonical.

**Major**: harness likely works worse than it should. Typical: broad always-on bloat, high-value scoped knowledge in root, missing routing, stale canonical instructions.

**Minor**: lower-risk cleanup. Typical: weak examples, light duplication.

**Info**: optional improvements or useful observations.

If evidence is insufficient, do not invent a severity for it: state the severity the finding would have if confirmed, set confidence `low`, and use remediation `investigate` (class `insufficient_evidence`).

Confidence gates:
- low confidence usually caps severity at `minor`
- medium confidence can reach `major`
- `critical` normally requires high confidence

## Grades

Use one overall grade for the harness. Always show both the letter and the human meaning: "Grade: C — major cleanup needed", never just "Grade: C".

- `A` — **production-ready** — no critical findings, verification and routing are present, root context is lean enough
- `B` — **solid, minor issues** — no critical findings, but some major issues remain
- `C` — **major cleanup needed** — one critical finding or several major issues
- `D` — **minimal harness, significant gaps** — multiple critical findings or widespread misplacement and drift
- `F` — **actively misleading** — the harness contradicts itself or cannot be trusted on important workflows

Adjust down one step when any of these hold: important recommendations depend on unread surfaces; canonical commands appear stale or unverified; review-only or path-specific content dominates root memory; the proposal adds complexity without clear gain.

Adjust up one step only when all of these hold: clear verification paths, good routing to narrower surfaces, limited duplication, deterministic enforcement where appropriate.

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

## Workflow

### Phase 1. Inventory surfaces
List every relevant surface you can inspect. Use this checklist:
- project memory: root `CLAUDE.md` and nested `CLAUDE.md` files — glob `**/CLAUDE.md`, excluding dependency directories
- ancestor memory: walk parent directories upward from the repo root
- user memory: `~/.claude/CLAUDE.md`
- local memory: `CLAUDE.local.md`
- `AGENTS.md`: glob `**/AGENTS.md` and `**/.claude/AGENTS.md`, excluding dependency directories. Check `~/.claude/settings.json` for the `pluginConfigs` entry that changes when it loads, then decide per file whether Claude reads it.
- auto-memory: list `~/.claude/projects/`; this repo's folder is its root path with every non-alphanumeric character replaced by `-`. Read `memory/MEMORY.md` and the notes it links to. Look for notes that contradict the repo's instructions or settings, and cautions that no longer hold.
- imports: scan every read memory file for `@path` lines and follow them
- conditional and isolated surfaces: `.claude/rules/`, `.claude/commands/`, `.claude/agents/`, `.claude/skills/*/SKILL.md`
- settings and hooks: `.claude/settings.json` and `.claude/settings.local.json` — read the `hooks` and `permissions` keys, not just the file names
- MCP: `.mcp.json`
- canonical docs: `README`, `CONTRIBUTING`, `docs/`, ADRs, review-only docs such as `REVIEW.md`

Mark unread surfaces and do not speculate about them. A missing root `CLAUDE.md` is not a defect: Claude reads the manifests and the code.

### Phase 2. Build the assembled context map
For each surface: always-on, conditional, isolated, or zero-context? Is the knowledge correctly placed? Does it duplicate another source?

The always-on set is: root `CLAUDE.md` + user and ancestor memory + every `AGENTS.md` Claude reads at launch + everything reachable via imports + unconditionally loaded rules + the loaded part of auto-memory `MEMORY.md`. Path- or type-scoped rules, commands, skill bodies, memory notes, and subagents are conditional or isolated.

Estimate always-on cost in tokens: count characters with native tools (`wc -c`, `(Get-Item file).Length`) and divide by 4. Round the result, label it an estimate, and use it for comparison — not as an exact cost.

Then propose the minimum effective change set: three changes that solve most of the problem beat fifteen micro-extractions. Add a runtime validation plan (per task: expected route, verification step, artifact) only when the user asks for it.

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
This audit does not judge wording. Generic lines, planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's `/doctor prompt-audit`. Run it yourself: a skill cannot start it. It does not read settings, hooks, MCP config or auto-memory, which this audit covered.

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
