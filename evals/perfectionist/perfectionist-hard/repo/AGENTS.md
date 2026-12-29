# Freight desk

Notes for coding agents.

- `packages/client/src/gen/` is generated from `services/api/openapi.yaml`. Do not edit it by hand: change the YAML and run `bun run gen`. A hand edit is lost on the next release and has broken two partners.
- Money is integer cents. `rate_per_mile` is tenths of a cent.
