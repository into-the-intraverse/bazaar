---
paths:
  - "services/worker/**"
---

- A job may run twice. Make each one safe to repeat.
- Rates come in at night in batches of up to 40,000 rows: stream them.
