# AGENTS.md

Courier — delivery-tracking API (Node, TypeScript).

- This repo uses pnpm. Do not run npm or yarn here: they write a second lockfile.
- Integration tests need the database from docker-compose: run `docker compose up -d db` before `pnpm test:integration`.
- Format with Biome (`pnpm format`). Prettier was removed.
