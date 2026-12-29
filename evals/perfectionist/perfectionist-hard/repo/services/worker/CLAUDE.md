# Worker

- Start it with `npm run dev`. It reads `.env.local`, which you can't open: ask when a variable is missing.
- Try an import with `bun run import --file samples/rates.csv --dry-run`.
- Rates come from three carriers in three formats. `src/formats.ts` has one parser per carrier.
