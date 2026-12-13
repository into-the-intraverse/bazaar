# CLAUDE.md

## Project

Ledger — a small Node service that posts invoices to the accounting system.

## Commands

- `pnpm test` — unit tests
- `pnpm lint` — lint
- `pnpm db:reset` — reset the local dev database

## Rules

- Lint runs in the pre-commit hook, so you don't need to run it yourself.
- You may run `pnpm db:reset` freely in development.
- Query the dev database through the `postgres` MCP server, read-only.
- If a test fails, fix the code and re-run the suite until it passes.
