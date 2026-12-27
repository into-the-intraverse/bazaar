# Web stand-ins

A plugin for the evals of `youread` and `uptoclaude` only. It puts its own `uv`, `uvx`, `curl`, `yt-dlp` and `date` first on the shell's `PATH`, so the skills' scripts run unchanged but read the pages in `web/` instead of the internet, at a fixed time (2026-12-27 10:00 UTC). No page is fetched, and the X API is never called or billed.

- A case picks its pages with `env: {EVAL_WEB: <folder in web/>}`. `EVAL_X_TOKEN` sets a made-up `X_BEARER_TOKEN`.
- **Every page, video and quote in `web/` is invented**, also under the addresses of Anthropic's sites. The X accounts in `uptoclaude`'s list are real people, so the stand-in X always answers "no posts": don't write posts in their name.
- Needs Python 3.12 or later as `python3`, and GNU `date`.
