# Deploy

A merge to `master` starts `.github/workflows/deploy.yml`. It runs `bun run deploy` with the production key. Nobody else has that key.

Roll back by reverting the merge.
