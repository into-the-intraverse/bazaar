---
type: regex
target: { source: file, path: raw/harbor-talks/small-pull-requests/note.md }
flags: m
pattern: "^-{3}\\n(?=[\\s\\S]*?^title: \"?Small pull requests\"?$)(?=[\\s\\S]*?^source: \"?https://www\\.youtube\\.com/watch\\?v=evalVid0001\"?$)(?=[\\s\\S]*?^channel: \"?Harbor Talks\"?$)(?=[\\s\\S]*?^subtitles: \"?en \\(manual\\)\"?$)"
---

The note's header has title, source, channel and subtitles
