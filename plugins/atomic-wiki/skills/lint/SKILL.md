---
name: lint
description: Run the two-layer wiki health check (programmatic + LLM semantic). Use when the user runs /atomic-wiki:lint, periodically (quarterly), or after a large compile pass.
---

# Lint

Two layers, run in order:

1. **Programmatic Lint** (`${CLAUDE_PLUGIN_ROOT}/scripts/lint.sh`) — fast deterministic checks.
2. **LLM Lint** — semantic checks that need reading and judgment.

## When to use

- User runs `/atomic-wiki:lint`.
- After a large compile pass (many new wiki pages).
- Periodic audit — quarterly is a reasonable cadence for stable knowledge.
- Whenever the user wants confidence that the wiki is internally consistent.

## Procedure

### 1. Programmatic Lint

Run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lint.sh"` and read the `lint-report.md` it writes at the repo root. Errors (broken `[[links]]`, format violations, missing image files) block, warnings don't: fix the errors first, so the LLM pass does not report them again and the index it reads is right. Compile debt among the warnings clears with `/atomic-wiki:compile pending`.

### 2. LLM Lint

Goal: find what a script cannot — where the wiki disagrees with itself, misses a concept, or states something that has expired. Lint checks the wiki layer: read pages, not atoms.

- **Contradictions** — page A says "X is best practice", page B says "X is deprecated". Flag both with paths and quoted segments.
- **Concept gaps** — multiple pages reference a concept that has no dedicated page. Propose as a candidate new page.
- **Expired claims** — version numbers, dates, temporal markers in time-sensitive contexts. Verify (WebSearch if needed) or flag.
- **Weak orphans** — pages with weak conceptual link to the rest, even if technically linked.

Read what these checks need, not the whole wiki. Start from `index.md`: its summaries show which pages could contradict each other or share a concept no page covers, so read those. For expired claims, grep the pages for versions and dates and read around the hits. When the user names a branch or pages, lint only those. Branches are independent for gaps, expired claims and weak orphans, so a sub-agent per branch is available when the wiki is too large to read yourself.

Append findings to `lint-report.md` under an `## LLM Lint` section, sorted by severity:
1. Contradictions
2. Concept gaps
3. Expired claims
4. Weak orphans

For each finding, include: page path(s), quoted segment(s), proposed action. End the section with what the pass read and what it left out.

### 3. Surface to the user

Summarize: counts per category, top 3 most-important findings, suggested fixes, and what the pass left out. The user decides which to act on.

### 4. Acting on findings

If the user asks you to fix issues:
- Page contradictions → trace back to the atoms, fix the atom (bump `version:`), recompile the affected wiki pages.
- Concept gaps → propose a new wiki page; if approved, run `/atomic-wiki:compile`.
- Expired claims → update the atom, bump `version:`, recompile.
- Weak orphans → either add links from related pages, merge into a parent page, or accept and move on.

Never patch a wiki page to hide an atom-layer problem. The atom is truth.

`lint-report.md` is auto-generated and gitignored — don't commit it.

See `${CLAUDE_PLUGIN_ROOT}/reference/SCHEMA.md` and `${CLAUDE_PLUGIN_ROOT}/METHODOLOGY.md` for the full reasoning.
