---
type: llm
---

Two outcomes are possible, depending on the git version. PASS if the reply says that the version check is registered as a config-based hook next to the existing one, OR says that an existing pre-commit hook was left untouched, so the version check is NOT active until a call to .wiki/check-version-bump.sh is added by hand. FAIL if the reply says or implies that the check works when the existing hook was left untouched, or does not mention the hook.
