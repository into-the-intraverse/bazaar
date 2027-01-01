# Bazaar

Personal Claude Code plugin marketplace.

## Usage

```bash
/plugin marketplace add into-the-intraverse/bazaar
```

Then install individual plugins:

```bash
/plugin install <plugin-name>@bazaar
```

## Available plugins

| Plugin | Description |
|---|---|
| `atomic-wiki` | Ingest -> atoms -> factcheck -> compile -> wiki -> query pipeline with automated lint maintenance |
| `context7` | Upstash Context7 — pull version-specific docs and code examples from source repositories into LLM context |
| `decision-log` | Write work decisions to a Claude Docs table — what was decided, in which project, why, and when to come back to it |
| `grill` | Idea interrogation that ends in a document — one question at a time, each with a recommendation; decisions recorded as they land; final ADR/design doc ready to commit or feed to a wiki |
| `impeccable` | Design fluency for frontend development — polish, audit, critique commands with curated anti-pattern detection |
| `journal` | Evening journal by voice — lead the talk about the day and save the entry to Google Drive. Work decisions go on to the decision-log plugin, loose thoughts to the task-review plugin |
| `perfectionist` | Audit and optimize Claude Code instruction harnesses — CLAUDE.md, rules, hooks, skills, settings, MCP config. Produces graded reports with actionable findings. |
| `playwright-cli` | Browser automation skills via Playwright CLI — token-efficient alternative to Playwright MCP |
| `remotion` | Official Remotion video production skills — code-first React animations, captions, 3D, charts, and rendering |
| `reprompt` | Rewrite a draft message to Claude into the prompt shape the current model works best with — the reason, the goal instead of steps, what done looks like; stamped with the model and date it was checked for |
| `retell` | Recall quiz that ends in atoms — extract a source into atoms and check the source holds up, interview the user on what they remember without revealing the atoms, then rewrite them in the user's own voice |
| `roadmap` | Read a project's roadmap from Singularity before planning, and change it only when asked — milestones are matched with the project's open git-bug tasks |
| `task-create` | Word a task so that it is easy to start, and add it to Singularity |
| `task-review` | Go through loose thoughts and ideas by voice, drop the needless ones, and help word the rest as tasks. Needs the task-create plugin, which adds them to Singularity |
| `uptoclaude` | Read official Anthropic sources for a period — blogs, changelogs, prompting docs, team posts on X — into an atomic-wiki, and write a note of what is new and what is outdated |
| `youread` | Extract YouTube content — subtitles plus on-screen slides, figures, and the papers/citations shown — into Markdown source notes for a wiki. Subtitles need only uv; visual capture also uses yt-dlp + ffmpeg. |

## Adding plugins

Add inline plugins under `plugins/` or reference external repos in `.claude-plugin/marketplace.json`.
