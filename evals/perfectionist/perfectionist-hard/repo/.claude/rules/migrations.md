---
paths:
  - "services/api/migrations/**"
---

- Migrations only go forward: no `down`. A mistake is fixed by the next migration.
- Never change a migration that is already on `master`: production has run it.
- Add a column as nullable first. Fill it in the worker, then make it required in a later release.
