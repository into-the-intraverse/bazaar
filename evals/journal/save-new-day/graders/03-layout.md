---
type: regex
target: { source: file, path: apps-state.json }
pattern: "## Коротко\\\\n[\\s\\S]*### Личное\\\\n[\\s\\S]*### Работа\\\\n[\\s\\S]*### Вывод\\\\n[\\s\\S]*\\\\n## Дневник\\\\n"
---

H2 Коротко then Дневник; in Коротко the H3 order is Личное, Работа, Вывод
