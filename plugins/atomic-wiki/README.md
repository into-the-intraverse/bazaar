# atomic-wiki

atomic-wiki is a Claude Code plugin that runs a structured knowledge pipeline: raw sources drop in, an LLM extracts single-claim notes called atoms, atoms get compiled into coherent wiki pages, and a query skill answers questions against the result. The plugin is pure machinery — skills, scripts, hooks, schema, and templates. Each project that uses it holds its own content (`atoms/`, `wiki/`, `raw/`, `index.md`) at its git root; the plugin never touches that content tree directly except through the skills you invoke.

---

## Install

```
/plugin marketplace add into-the-intraverse/bazaar
/plugin install atomic-wiki@bazaar
```

During development, load the plugin without installing it by pointing Claude Code at the plugin directory:

```
claude --plugin-dir plugins/atomic-wiki   # from a clone of bazaar
```

---

## Set up a project

Run once in the target repository:

```
/atomic-wiki:init
```

This scaffolds `atoms/`, `wiki/`, `raw/`, copies the atom and wiki templates, writes `.gitignore` entries for the generated files (`index.md`, `lint-report.md`), and installs the version-bump pre-commit hook (see below).

After that, the five pipeline skills are available in any Claude Code session opened in that repo:

| Skill | What it does |
|---|---|
| `/atomic-wiki:ingest` | Classify segments of a raw source and extract atoms into the matching branch |
| `/atomic-wiki:factcheck` | Verify atoms' claims against sources, attach found references, propose corrections for factual errors |
| `/atomic-wiki:compile` | Group atoms from a branch into a coherent wiki page |
| `/atomic-wiki:lint` | Programmatic checks + LLM semantic review of the wiki pages |
| `/atomic-wiki:query` | Read `index.md`, load relevant pages, answer a question from the wiki |

---

## Automation

Two plugin hooks run automatically in any wiki project:

- **PostToolUse on `wiki/**/*.md` writes** — reruns `scripts/gen-index.sh` to keep `index.md` fresh.
- **Stop (end of turn)** — reruns `scripts/lint.sh` for the fast programmatic lint pass. When the lint finds errors (broken `[[links]]`, format violations, missing image files), Claude does not stop: it fixes them and tells you what it fixed. Once 8 or more atoms wait for a wiki page, Claude does not stop either: it runs `/atomic-wiki:compile pending` and reports what it compiled. Above 40 you get a one-line message instead and run the compile when you choose. Each problem is raised once, so errors or debt that a pass could not clear do not bring Claude back every turn.

Both hooks no-op when the current working directory is not a wiki project (i.e., when `wiki/` does not exist at the repo root).

The LLM semantic lint inside `/atomic-wiki:lint` is intentionally not run on every Stop — it is slow and expensive. Schedule it instead:

```
/schedule
```

Point the scheduled agent at `/atomic-wiki:lint` with whatever cadence fits your workflow.

---

## Version-bump enforcement

`/atomic-wiki:init` installs a pre-commit hook that rejects any commit where an atom's body changed beyond whitespace without a corresponding `version:` increment in its frontmatter. Git is the audit trail; there is no archive folder.

The hook uses git ≥ 2.54 config-based installation if available, and falls back to writing `.git/hooks/pre-commit` directly. The hook is per-clone — re-run `/atomic-wiki:init` after cloning a wiki project to a new machine.

Pure formatting commits (whitespace cleanup, blank-line normalization) pass without a bump.

---

## Learn more

- **[METHODOLOGY.md](METHODOLOGY.md)** — the reasoning behind the pipeline: why atoms are mutable rather than append-only, why git is the version store, why the wiki is a derived cache and not the source of truth.
- **[reference/SCHEMA.md](reference/SCHEMA.md)** — the full formal spec: atom frontmatter fields, filename rules, wiki page format, branch design criteria, and what the pre-commit hook enforces.
