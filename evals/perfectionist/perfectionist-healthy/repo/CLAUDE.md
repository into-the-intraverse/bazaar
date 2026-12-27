# Invoice API

- Tests need a running database: `docker compose up -d db`, then `uv run pytest`.
- Amounts are integer cents everywhere. A float here once cost us a day.
- API rules: `.claude/rules/api.md`.
