# Freight desk

Books truck loads for small carriers. Three parts: `services/api` (HTTP API), `services/worker` (rate imports, invoices), `packages/client` (typed client for partners).

@docs/api-errors.md

## Commands

- `bun run lint` checks everything and is what CI runs.
- `bun run test:unit` needs nothing running.
- `bun run test:int` needs the database: start it with `docker compose up -d db` first. It listens on 5433, not 5432, because many of us have a local Postgres.

## Gotchas

- Money is integer cents everywhere. `rate_per_mile` is the one exception: tenths of a cent.
- A load has two dates that look alike: `pickup_at` is local time of the warehouse, `booked_at` is UTC.
- Partner names go through `services/api/src/partners.ts`. The same carrier exists under up to four names.
- Migrations have their own rules in `.claude/rules/migrations.md`. They load when you work on one.

## Boundaries

- `infra/prod/` is off limits. A hook blocks every change there; change `infra/staging/` and ask for a review.
- Deploys run only from CI after a merge. Never deploy from a laptop or a session.
- Secrets live in 1Password. `.env` files are blocked for you in the settings.
- Errors from production: read them through the `sentry` MCP server.
