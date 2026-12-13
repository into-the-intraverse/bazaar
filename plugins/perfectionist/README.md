# perfectionist

A Claude Code skill that audits and optimizes instruction harnesses — root `CLAUDE.md`, `AGENTS.md`, rules, skills, agents, hooks, settings, MCP config, auto-memory, and canonical docs.

Optimizes for **agent reliability per unit of always-on context**, not for the shortest file.

**Run it:**
- `/perfectionist:perfectionist audit` — full harness sweep: contradictions between instructions and config, stale commands, context bloat, missing verification, and the 3–5 changes that matter most.
- `/perfectionist:perfectionist propose apps/web` — scope the audit to one package plus the shared files above it.
- `/perfectionist:perfectionist apply --json` — apply the top changes and also emit the machine-readable report.

It is a slash command you run yourself. The skill sets `disable-model-invocation: true`, so Claude never starts it on its own, and asking in plain words does not load it.

## Quick Start

### Claude Code — via marketplace

Install from the [bazaar](https://github.com/into-the-intraverse/bazaar) marketplace:

```bash
/plugin marketplace add into-the-intraverse/bazaar
/plugin install perfectionist@bazaar
```

Then run `/perfectionist:perfectionist audit` in your project.

### Claude Code — manual (personal)

```bash
git clone https://github.com/into-the-intraverse/bazaar.git
cp -r bazaar/plugins/perfectionist/skills/perfectionist ~/.claude/skills/perfectionist
```

A personal skill has no plugin prefix, so run `/perfectionist audit`.

---

## What It Does

The perfectionist inspects the full harness surface:

| Surface | What it checks |
|---|---|
| Root `CLAUDE.md` | always-on bloat, copies of manifest facts, missing gotchas, stale commands |
| `AGENTS.md` | whether Claude reads it at all (by default only when no `CLAUDE.md` exists), and rules that disagree with `CLAUDE.md` so Claude and other agents follow different instructions |
| `.claude/rules/` | misplaced scoped knowledge, rules missing a `paths:` scope |
| `.claude/skills/` | overlapping triggers, vague descriptions |
| `.claude/agents/` | instructions that require routing work to fixed-role agents |
| `.claude/settings.json` | permissions that contradict the instructions, enforcement gaps that should be config, not prose |
| Hooks | hooks that cannot run, prose-only invariants that should be deterministic |
| `.mcp.json` | servers the instructions name but the config does not define |
| Auto-memory | memory notes that contradict the repo's instructions, or cautions that no longer hold |
| `REVIEW.md` | review-only guidance polluting normal sessions |
| `README`, `docs/` | duplicated content, external-only sources of truth |

It never prints secret values from settings, hooks or MCP config; it names the key and the file.

It produces a verdict-first report with:
- **Verdict** — 2–4 sentences on whether the harness is trustworthy, plus a grade (A–F with human meaning)
- **Top findings** — max 5, prioritized by severity, in plain language; one line counts the rest
- **Recommended changes** — specific, actionable, max 7
- **Open questions** — only blocker-level
- **Wording pass** — a pointer to `/doctor prompt-audit` (see below)
- **Appendix** — harness map, validation plan, evidence (only when needed)
- **Machine-readable JSON report** — with `--json`

The report adapts its template to the scenario: default audit, a repo with no instruction files yet, or contradiction debug.

### Pairs with `/doctor prompt-audit`

perfectionist does not judge wording. Generic lines ("write clean code"), planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's built-in `/doctor prompt-audit`, which is updated with each model. Run it yourself: a skill cannot start it, so perfectionist's report only points to it. The built-in does not read settings, hooks, `.mcp.json` or auto-memory, and it does not judge where content should live. perfectionist covers those, along with contradictions between the instructions and the manifests, agents and config.

## Modes

| Mode | What it does | When to use |
|---|---|---|
| `audit` | Diagnose only. No file changes. | First pass, understanding the current state |
| `propose` | Diagnose + draft minimum high-leverage changes. | Default. Most common use. |
| `apply` | Diagnose + edit files directly (repo files only; user-level configs and auto-memory get snippets, never edits). | When you're ready to commit changes |

```
/perfectionist:perfectionist audit
/perfectionist:perfectionist propose
/perfectionist:perfectionist apply --json
```

If you don't specify a mode, the perfectionist defaults to **propose**.

## Core Philosophy

1. **Evidence over opinion** — findings are grounded in repo files, not abstract best practices.
2. **Always-on context accounting** — distinguishes real context savings from cosmetic reorganization.
3. **Right surface for the job** — routes guidance to rules, hooks, skills, docs, or settings instead of piling everything into `CLAUDE.md`.
4. **Fix contradictions, then cut** — contradictions are fixed first. After that, deleting what the current model doesn't need is a normal outcome.
5. **Verification is non-negotiable** — important workflows need a concrete proof path. A script in the manifests or a CI job counts; it does not need to be copied into `CLAUDE.md`.
6. **Honest confidence** — when evidence is incomplete, lower confidence instead of raising severity. Distinguish verified defects from likely issues and open questions.

## Repo Structure

```
.claude-plugin/
└── plugin.json                       # Plugin metadata
skills/
└── perfectionist/
    ├── SKILL.md                      # Core skill (control plane, under 500 lines)
    └── references/
        ├── scenario-templates.md     # Templates for empty repos and contradiction debugs
        ├── finding-model.md          # Optional finding fields, tags, worked examples
        ├── examples.md               # Annotated before/after examples
        └── report-schema.json        # Machine-readable output schema
fixtures/                             # Fake harnesses for testing the skill
├── agents-md/
├── bloated-monorepo/
├── contradiction/
├── cross-surface/
└── empty-bootstrap/
```

`SKILL.md` is the control plane — compact core logic under 500 lines (hook-enforced: warning at 450 lines, block at 500).
`references/` files load on demand only when the perfectionist needs detailed schemas or examples.

## Example Output

Given a bloated `CLAUDE.md` with review checklists, service sections, routing to agents that don't exist, and wiki-only references, the perfectionist might produce:

```
# Verdict
The root CLAUDE.md is a 210-line dumping ground. Three review checklists (~70 lines) and
six service sections (~55 lines) load in every session but matter only for reviews or for
one service. Delete the agent routing, then move the checklists and service sections out of root.

Grade: D — minimal harness, significant gaps (C for several major issues, one step down
because review-only and per-service content dominates root memory)

## Top findings
| Severity | Problem                                   | Action                                                   |
|----------|-------------------------------------------|----------------------------------------------------------|
| major    | Review checklists in always-on memory     | Move into REVIEW.md; add one-line pointer in root        |
| major    | Service-specific sections in root         | Move into path-scoped rule files                         |
| major    | Required routing to fixed-role subagents  | Delete the Agents section                                |
| major    | References to tools Claude can't use      | Delete Notion/Slack/Confluence refs or replace with docs |
| minor    | Lint before commit is prose only          | Add a pre-commit hook that runs lint, then delete the line |

1 more finding: the Commands list copies package.json.
```

## Requirements

- Claude Code with skills support.
- No external dependencies. The skill is pure markdown + JSON schema.

## Contributing

Issues and PRs welcome. The skill follows its own philosophy:
- Changes should be grounded in evidence (real failure modes, not theoretical improvements).
- Keep `SKILL.md` under 500 lines. Push detail to `references/`. A PostToolUse hook warns at 450 lines and blocks at 500.
- Test changes by running the skill against each directory under `fixtures/`; findings should match the corresponding example in `references/examples.md`. The `cross-surface` fixture needs an auto-memory note seeded first; its example says how.

## License

MIT
