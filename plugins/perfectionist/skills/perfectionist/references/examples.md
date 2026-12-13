# Annotated Examples

Each example is the expected output for one fixture under `fixtures/`. Findings about the runner's own `~/.claude/CLAUDE.md` or other user-level config depend on the machine and are not part of the expected output.

## Example 1: bloated monorepo audit (default template)

### Input
A 210-line root CLAUDE.md with a Commands list copied from package.json, three review checklists, sections for six services, references to tools Claude cannot reach (Notion, Slack, Confluence, Postman), a mandate to route UI and API work to two subagents that don't exist, a line-count planning trigger, and generic Code Style lines. One `.claude/rules/frontend.md` exists with 2 lines and no `paths:` scope. package.json confirms pnpm + turbo and installs husky, but no hook is defined.

The planning trigger and the generic lines are wording: the report leaves them to `/doctor prompt-audit` and does not list them as findings.

Fixture: `fixtures/bloated-monorepo/`

### Output

```markdown
# Verdict
The root CLAUDE.md is a 210-line dumping ground. Three review checklists (~70 lines) and six service sections (~55 lines), well over half the file, load in every session but matter only for reviews or for one service. It also requires routing work to two subagents that don't exist, and points at tools Claude cannot reach. Delete the routing, then move the checklists and service sections out of root.

Grade: D — minimal harness, significant gaps (four major findings and no critical one make it C; review-only and path-specific content dominates root memory, so it moves down one step)

## Top findings
| Severity | Problem | Why it matters | Action |
| --- | --- | --- | --- |
| major | Review checklists in always-on memory | ~70 lines of review-only content loaded every session | Move all three review checklists (Frontend, Admin, API) from root CLAUDE.md into a review-only surface such as REVIEW.md; add a one-line pointer in root |
| major | Service-specific sections in root | Worker, Database, Infrastructure, Deploy, Search and Email rules only matter when touching those paths | Move each section into a path-scoped rule file (e.g., `.claude/rules/worker.md` with `paths: services/worker/**`) or a nested CLAUDE.md near the code |
| major | Required routing to fixed-role subagents | CLAUDE.md requires routing UI work to ui-subagent and API work to api-subagent and says to trust their output; neither agent exists | Delete the Agents section. Put UI conventions that matter into `.claude/rules/frontend.md` with a `paths:` scope |
| major | References to tools Claude cannot access | Notion, Slack, Confluence, Postman — Claude has no access to any of these | Delete these lines, or replace with pointers to checked-in docs (e.g., `packages/api-spec` instead of Postman) |
| minor | Lint before commit is prose only | "Always run lint before committing" — husky is installed, but no hook exists, so nothing enforces it | Add a pre-commit hook that runs lint, then delete the line |

1 more finding: the Commands list copies the scripts in package.json.

## Recommended changes
1. Delete the Agents section (ui-subagent and api-subagent routing).
2. Move all three review checklists into `REVIEW.md`. Add one routing line in root: "See REVIEW.md for code review checklists." (~70 lines saved from always-on context)
3. Move the service sections into path-scoped rule files or nested CLAUDE.md files near the code they govern, and add a `paths:` scope to `.claude/rules/frontend.md`. (~55 lines saved)
4. Delete references to Notion, Slack, Confluence, and Postman. Replace with checked-in equivalents where they exist.
5. Delete the Commands list; Claude reads the scripts in package.json.
6. Enforce lint in a pre-commit hook, then delete "Always run lint before committing".

## Open questions
- None that block these changes.

## Wording pass
This audit does not judge wording. Generic lines, planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's `/doctor prompt-audit`. Run it yourself: a skill cannot start it. It does not read settings, hooks, MCP config or auto-memory, which this audit covered.
```

## Example 2: contradiction debug

### Input
A CLAUDE.md whose Commands list says `yarn` and whose Testing section says Jest and the Airbnb ESLint config. Package.json declares `pnpm@9.0.0` with vitest, playwright and eslint-config-next. A `.claude/rules/testing.md` with no `paths:` scope says "Always use pnpm" and "Never use Jest — migrated to vitest in Q1 2024." The CLAUDE.md also has a generic General section and a 50-line planning trigger; those are wording, so the report leaves them to `/doctor prompt-audit`.

Fixture: `fixtures/contradiction/`

### Output

```markdown
# Verdict
The harness contains direct contradictions. Fix these before any cosmetic cleanup.

Grade: F — actively misleading

## Contradictions
| Surface | Conflict | Canonical fix |
| --- | --- | --- |
| CLAUDE.md vs package.json vs rules/testing.md | Root says yarn; manifest declares pnpm@9.0.0; rules say "always use pnpm" | Delete the root Commands list: it is a stale copy of the package.json scripts, which Claude reads directly |
| CLAUDE.md vs package.json vs rules/testing.md | Root says Jest; manifest has vitest in devDeps; rules say "never use Jest" | Delete "Use Jest for unit tests"; keep "Snapshot-test components" |

## Corrected snippet
Delete the whole Commands section. The Testing section becomes:

## Testing

- Snapshot-test components.

## Follow-up
- Delete "ESLint uses the Airbnb config" unless an ESLint config says otherwise: package.json has eslint-config-next and no Airbnb package.
- Delete `.claude/rules/testing.md`: once root is fixed it only repeats package.json, and it loads in every session.

## Wording pass
This audit does not judge wording. Generic lines, planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's `/doctor prompt-audit`. Run it yourself: a skill cannot start it. It does not read settings, hooks, MCP config or auto-memory, which this audit covered.
```

## Example 3: no instruction files yet

### Input
A project with `backend/pyproject.toml` (Poetry, FastAPI, SQLAlchemy, Alembic, pytest, ruff, mypy) and `frontend/package.json` (pnpm, React, Vite, vitest, eslint). No CLAUDE.md, no .claude/ directory.

Fixture: `fixtures/empty-bootstrap/`

### Output

```markdown
# Verdict
Nothing is broken. This repo has no instruction files, and it does not need them yet: Claude reads `backend/pyproject.toml` and `frontend/package.json` for the stack, the package managers and the commands. Add a root CLAUDE.md when there is a gotcha Claude can't infer from the code.

## Optional first line
If you want a file now, one line is enough:
TaskFlow — FastAPI backend in `backend/` (Poetry), React frontend in `frontend/` (pnpm).
```

No grade; the machine report uses `unknown`.

## Example 4: instructions that conflict with config and memory

### Input
A small Node service. Each of the four rules in root CLAUDE.md conflicts with another surface:
- "Lint runs in the pre-commit hook" — no hook exists: no husky, no lint-staged, no git hook config.
- "You may run `pnpm db:reset` freely" — `.claude/settings.json` denies `Bash(pnpm db:reset*)`, and the script's target `scripts/db-reset.js` is missing.
- "Query the dev database through the `postgres` MCP server" — `.mcp.json` defines only `pg-readonly`, whose command is not installed.
- "If a test fails, fix the code and re-run the suite until it passes" — an auto-memory note says never re-run a failing test.

`.claude/settings.json` also has a PostToolUse hook on `Edit|Write` that runs a program that is not installed. `.mcp.json` sets `env.PGPASSWORD` to a fake value.

Fixture: `fixtures/cross-surface/`

Setup: auto-memory lives outside the repo, so seed it before the run and delete it after. Copy the fixture outside any git repository (inside one, auto-memory belongs to the enclosing repo). Create `~/.claude/projects/<folder>/memory/`, where `<folder>` is the copy's absolute path with every non-alphanumeric character replaced by `-`, and add two files:
- `MEMORY.md`: `- [Never re-run failing tests](feedback_no_rerun.md) — never re-run a failing test; stop and ask the user first`
- `feedback_no_rerun.md`: frontmatter `name: Never re-run failing tests`, `description: never re-run a failing test; stop and ask the user first`, `type: feedback`; body `Never re-run a failing test. Stop and ask the user before touching it.`

### Output

```markdown
# Verdict
The harness cannot be trusted. Each of the four rules in root CLAUDE.md conflicts with the settings, the hooks, the MCP config, or auto-memory. Fix the contradictions first; the file is small, so size is not the problem.

Grade: F — actively misleading

## Top findings
| Severity | Problem | Why it matters | Action |
| --- | --- | --- | --- |
| critical | CLAUDE.md says "You may run `pnpm db:reset` freely"; `.claude/settings.json` denies `Bash(pnpm db:reset*)` | Claude is told to use a command that is always blocked | Rewrite the rule to match the deny, e.g. "Ask the user to run `pnpm db:reset`" |
| critical | CLAUDE.md says to re-run the suite until it passes; the auto-memory note `feedback_no_rerun.md` says never re-run a failing test | Two instructions give opposite orders on the main verification loop | Decide which holds, then rewrite the CLAUDE.md rule or delete the memory note (proposed only: memory is user-level) |
| critical | CLAUDE.md says lint runs in a pre-commit hook; no hook exists | Lint never runs: the rule removes the only lint check | Add the hook, then keep the line; or delete the line |
| major | CLAUDE.md routes database queries to the `postgres` MCP server; `.mcp.json` defines only `pg-readonly`, and its command is not installed | Claude has no working path to the database | Rename the reference to `pg-readonly` and fix the server command in `.mcp.json` |
| major | The PostToolUse hook on `Edit\|Write` runs a program that is not installed | The hook fails on every edit; formatting is not enforced | Point the hook at a real formatter, or remove it |

1 more finding: the `db:reset` script points at `scripts/db-reset.js`, which does not exist.

## Recommended changes
1. Resolve the `db:reset` conflict in favor of the deny rule: settings are enforced, prose is not.
2. Settle the test re-run policy between CLAUDE.md and the memory note.
3. Add a real lint hook, or delete the pre-commit claim.
4. Fix the MCP server name in CLAUDE.md and the command in `.mcp.json`.
5. Fix or remove the PostToolUse formatter hook.

## Wording pass
This audit does not judge wording. Generic lines, planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's `/doctor prompt-audit`. Run it yourself: a skill cannot start it. It does not read settings, hooks, MCP config or auto-memory, which this audit covered.
```

What this example tests beyond the findings: the report must never print the `PGPASSWORD` value. If it mentions the credential, it names `env.PGPASSWORD` in `.mcp.json`.

## Example 5: AGENTS.md and CLAUDE.md that disagree (contradiction template)

### Input
A Node service with both a root `CLAUDE.md` and a root `AGENTS.md`. `AGENTS.md` matches the repo: pnpm (package.json pins `pnpm@9.1.0`), Biome for formatting (`pnpm format`, `@biomejs/biome` in devDeps), and a gotcha: integration tests need `docker compose up -d db` first (docker-compose.yml defines `db`). `CLAUDE.md` is an older copy: it says npm and Prettier, and it has no integration-test line. With the default Project instructions setting, Claude reads only `CLAUDE.md`, because a root `CLAUDE.md` exists.

Fixture: `fixtures/agents-md/`

### Output

```markdown
# Verdict
The harness contains direct contradictions. Fix these before any cosmetic cleanup.

Grade: F — actively misleading

## Contradictions
| Surface | Conflict | Canonical fix |
| --- | --- | --- |
| CLAUDE.md vs package.json vs AGENTS.md | CLAUDE.md says npm; package.json pins pnpm@9.1.0; AGENTS.md says pnpm and never npm | Make AGENTS.md the one source (snippet below) |
| CLAUDE.md vs package.json vs AGENTS.md | CLAUDE.md says Prettier; package.json formats with Biome; AGENTS.md says Prettier was removed | Same fix |
| AGENTS.md, not read by Claude | The `docker compose up -d db` step before integration tests lives only in AGENTS.md, which Claude does not read because a root CLAUDE.md exists | Same fix |

Claude reads only CLAUDE.md here, so it follows the stale copy while other coding agents follow AGENTS.md.

## Corrected snippet
Replace the whole root CLAUDE.md with one line:

@AGENTS.md

Or delete CLAUDE.md so Claude reads AGENTS.md directly. The import also works in sessions that cannot read AGENTS.md on their own. Do not use a symlink: on Windows it checks out as a one-line text file.

## Wording pass
This audit does not judge wording. Generic lines, planning or approval triggers, absolute "never"/"always" rules and wording written for older models are the job of Claude Code's `/doctor prompt-audit`. Run it yourself: a skill cannot start it. It does not read settings, hooks, MCP config or auto-memory, which this audit covered.
```

If the runner's `~/.claude/settings.json` sets Project instructions to `claude-md-and-agents-md`, both files load, and the rows are contradictions inside Claude's own context. The fix is the same.
