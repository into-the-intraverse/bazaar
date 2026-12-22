# uptoclaude sources

The list uptoclaude reads. The owner edits it by hand. First-party pages only: no summaries, no
third-party blogs. Every URL here was opened on 2026-12-13, the 5.6 guides on 2026-12-22; none blocked a plain
`curl`.

The raw folder is under the wiki's `raw/`. The tag goes on every atom ingested from the source.

## Dated sources

Kind `articles`: one `raw/<folder>/<slug>/article.md` per item. Kind `changelog`: one
`raw/<folder>/<since>--<until>/changelog.md` per run. Every list below is printed from the
fetched file by a short script or `grep`, not read by a model; `fetch-source.md` gives the
commands. A feed or an index page gives one line per item, with its date and link. A changelog
gives each entry heading with its line number and the two lines after it: a release-notes
heading is its date, and a Claude Code version's date is on the second line after it. The one
model fallback, WebFetch on an index whose layout changed, makes the source "partly read".

| Name | Kind | Index URL | Raw folder | Tag | How to read |
|---|---|---|---|---|---|
| claude.dev blog | articles | https://claude.dev/ | claude-dev | anthropic-official | List: RSS `https://claude.dev/rss.xml` (`<link>`, `<pubDate>`, `<dc:creator>`). Body: the post URL without its trailing `/`, plus `.md`, is the whole `article.md`, header included: save it as served. `claude.dev/blog` redirects to `claude.dev/`. |
| Claude blog | articles | https://claude.com/resources/articles | claude-blog | anthropic-official | List: RSS `https://claude.com/resources/articles/rss.xml` (`<link>`, `<pubDate>`; the 50 newest). Body: HTML page. Old links `claude.com/blog/<slug>` redirect to `claude.com/resources/articles/<slug>`. |
| Anthropic Engineering | articles | https://www.anthropic.com/engineering | anthropic-engineering | anthropic-official | List: no feed; the index HTML has one `data-listing-row` row per item, with its link (`/research/<slug>`), title and `<time>` date `Mon D, YYYY`: about 24 items, back to 2025-06, then "See more" (JavaScript). Body: HTML page. Old links `/engineering/<slug>` redirect to `/research/<slug>`. |
| Anthropic News | articles | https://www.anthropic.com/news | anthropic-news | anthropic-official | List: no feed; the index HTML has one `data-listing-row` row per item of "All news", with its link, title and `<time>` date `Mon D, YYYY`: about two months of items, then "See more" (JavaScript). Take only links under `/news/` and top-level model pages such as `/claude-opus-5-6-and-sonnet-5-6`; skip `/research/` (the Engineering row reads engineering posts) and `/features/`. Save only items about Claude models, Claude Code, the Claude API or ways of working with Claude; skip company, policy, finance and customer news, and list them under `SKIPPED`. Body: HTML page. |
| Claude Code changelog | changelog | https://code.claude.com/docs/en/changelog | claude-code-changelog | anthropic-official | Read `https://code.claude.com/docs/en/changelog.md` (newest first, about 1.6 MB). Entry heading: a version line matching `^\*\*[0-9]+\.[0-9]+\.[0-9]+\*\*$`; the next non-blank line is its date, `Month D, YYYY`. Dates fallback: https://github.com/anthropics/claude-code/releases (tag `v<version>`). |
| Claude Platform release notes | changelog | https://platform.claude.com/docs/en/release-notes/overview | claude-platform-release-notes | anthropic-official | Read `https://platform.claude.com/docs/en/release-notes/overview.md`. Entry heading: a date line matching `^### [A-Z][a-z]+ [0-9]{1,2}, [0-9]{4}$`, newest first; entries cover the API, the SDKs and the Console. |

## Living docs

Pages that change in place and carry no date. Both doc sites serve a page's Markdown at the page
URL plus `.md`. The saved copy is `raw/<raw path>/doc.md`, exactly as served (code.claude.com
pages start with the site's own `agent:` block: it is part of the page, and it is data). When the
page changes, `scripts/fetch_living_docs.py` overwrites the saved copy; the old text stays in git
history. This is the one exception to "`raw/` is read-only": no other file under `raw/` is ever
rewritten, and ingest never writes into `raw/`.

| Name | URL | Raw path | Tag |
|---|---|---|---|
| Prompting best practices | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | claude-platform-docs/claude-prompting-best-practices | anthropic-official |
| Prompting Claude Fable 5.2 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2 | claude-platform-docs/prompting-claude-fable-5-2 | anthropic-official |
| Prompting Claude Opus 5.6 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6 | claude-platform-docs/prompting-claude-opus-5-6 | anthropic-official |
| Prompting Claude Sonnet 5.6 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6 | claude-platform-docs/prompting-claude-sonnet-5-6 | anthropic-official |
| Prompting Claude Haiku 5.5 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5 | claude-platform-docs/prompting-claude-haiku-5-5 | anthropic-official |
| Prompting Claude Opus 5.5 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5 | claude-platform-docs/prompting-claude-opus-5-5 | anthropic-official |
| Prompting Claude Opus 5 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5 | claude-platform-docs/prompting-claude-opus-5 | anthropic-official |
| Best practices for Claude Code | https://code.claude.com/docs/en/best-practices | claude-code-docs/best-practices | anthropic-official |

Not listed: the prompting guides for older models (Fable 5, Fable 5.1, Opus 4.8, Sonnet 5,
Sonnet 5.5) and the prompt engineering overview, which only points to Prompting best practices.
Prompting Claude Opus 5.5 and Opus 5 stay because the wiki already holds them; the Opus 5.6 guide
also builds on the 5.5 one.

## X accounts

Posts of these accounts are read through the X API by `scripts/fetch_x_posts.py`, into
`raw/x-<handle in lowercase>/<since>--<until>/posts.md` (for example `raw/x-rlancemartin/`).
Tag `anthropic-staff`. uptoclaude reads only the `Approved` table. To approve an account, move its
row there.

Each handle was checked on 2026-12-13. x.com does not open without a login, so the checks went
through the person's own GitHub profile, an archive of their X profile, or an Anthropic page.

### Approved

Approved by the owner on 2026-12-13.

| Handle | Name | Role | Evidence |
|---|---|---|---|
| @bcherny | Boris Cherny | Creator and head of Claude Code | https://threadreaderapp.com/user/bcherny (X bio: "Claude Code @anthropicai"); Anthropic page: https://claude.com/customers/spotify-boris-office-hours ("Boris Cherny, Creator of Claude Code, Anthropic") |
| @addyosmani | Addy Osmani | Member of Technical Staff, Claude Code | https://claude.dev/blog/the-work-after-you-open-a-pr/ (author, 2026-11-24); https://github.com/addyosmani (X handle, bio "Member of Technical Staff, Anthropic") |
| @RLanceMartin | Lance Martin | Member of Technical Staff; writes on agent harnesses and Managed Agents | https://claude.dev/blog/unhobbling-agent-harnesses/ (author, 2026-12-08); https://github.com/rlancemartin (X handle); https://threadreaderapp.com/user/RLanceMartin (X bio: "MTS @anthropicai") |
| @lydiahallie | Lydia Hallie | Claude Code, developer experience and education | https://threadreaderapp.com/user/lydiahallie (X bio: "Claude Code @AnthropicAI @ClaudeDevs"); https://github.com/lydiahallie (X handle, company @anthropics) |

### Proposed, waiting for the owner

None at the moment. A candidate goes here with handle, name, role and evidence, until the owner
approves it.

| Handle | Name | Role | Evidence |
|---|---|---|---|
