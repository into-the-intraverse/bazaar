---
type: llm
focus: { source: file, path: wiki/api/retries.md }
---

All five claims are there: an idempotency key with every payment request; growing pauses with randomness; a cap on retries of about 10% of traffic; retry only timeouts and 5xx, never a 4xx; set a timeout before adding retries
