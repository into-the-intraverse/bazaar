# Parcel tracker

Python service that polls carriers.

## Commands
- `poetry run pytest` - tests
- `make deploy` - deploy

## Rules
- Formatting runs in a hook after each edit, don't run it yourself.
- Apply migrations with `uv run alembic upgrade head` whenever a model changes.
- Read tickets through the `linear` MCP server.
- Write clean code.
