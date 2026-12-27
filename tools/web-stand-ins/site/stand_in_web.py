"""The web of one eval case: pages from web/<EVAL_WEB>/, YouTube from its youtube.json, an empty X.

A page is the file web/<EVAL_WEB>/<host>/<path>; `index.html` for a path that ends in `/`, and
`<path>.html` for a page without an extension. A file that holds only `HTTP <code>` answers with
that error. Everything else is a 404. Nothing here opens a connection.
"""

import io
import json
import os
import urllib.error
from email.message import Message
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

NOW = "2026-12-27T10:00:00+00:00"
WEB = Path(__file__).resolve().parent.parent / "web" / os.environ.get("EVAL_WEB", "none")


class Response(io.BytesIO):
    def __init__(self, url: str, body: bytes) -> None:
        super().__init__(body)
        self.url, self.status = url, 200

    def geturl(self) -> str:
        return self.url


def videos() -> dict:
    path = WEB / "youtube.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def youtube(url: str, body: bytes | None) -> bytes | None:
    """The three answers get_subtitles.py asks for, or None for a video that does not exist."""
    parts = urlsplit(url)
    query = parse_qs(parts.query)
    if parts.path == "/youtubei/v1/player":
        video = videos().get(json.loads(body or b"{}").get("videoId"))
        if not video:
            return b"{}"
        base = f"https://www.youtube.com/api/timedtext?v={video['id']}"
        tracks = [
            {"languageCode": t["lang"], "baseUrl": f"{base}&lang={t['lang']}"}
            | ({"kind": "asr"} if t["auto"] else {})
            for t in video["subtitles"]
        ]
        details = {
            "title": video["title"],
            "author": video["channel"],
            "lengthSeconds": str(video["seconds"]),
        }
        answer = {"videoDetails": details}
        if tracks:
            answer["captions"] = {"playerCaptionsTracklistRenderer": {"captionTracks": tracks}}
        return json.dumps(answer).encode()
    video = videos().get(query.get("v", [""])[0])
    if not video:
        return None
    if parts.path == "/api/timedtext":
        track = next(t for t in video["subtitles"] if t["lang"] == query["lang"][0])
        events = [{"tStartMs": s * 1000, "segs": [{"utf8": text}]} for s, text in track["lines"]]
        return json.dumps({"events": events}).encode()
    return b'{"INNERTUBE_API_KEY": "stand-in"}'


def x_api(url: str) -> bytes:
    """Every account exists and has posted nothing in the period."""
    path = urlsplit(url).path
    if "/users/by/username/" in path:
        handle = path.rsplit("/", 1)[1]
        user = {"id": "1", "name": handle, "username": handle}
        return json.dumps({"data": user}).encode()
    return b'{"meta": {"result_count": 0}}'


def fetch(url: str, body: bytes | None = None) -> bytes:
    """The body of the page at url; raises HTTPError as urllib does."""
    parts = urlsplit(url)
    host, path = parts.hostname or "", parts.path or "/"
    found: bytes | None = None
    if host in ("www.youtube.com", "youtube.com"):
        found = youtube(url, body)
    elif host == "api.x.com":
        found = x_api(url)
    elif ".." not in path:
        file = WEB / host / path.lstrip("/")
        if path.endswith("/"):
            file = file / "index.html"
        elif not file.is_file():
            file = file.with_name(file.name + ".html")
        if file.is_file():
            found = file.read_bytes()
    code = 404
    if found and found.startswith(b"HTTP "):
        found, code = None, int(found.split()[1])
    if found is None:
        raise urllib.error.HTTPError(url, code, "stand-in", Message(), None)
    return found


def urlopen(request, data=None, timeout=None, **_):
    url = request if isinstance(request, str) else request.full_url
    body = data if isinstance(request, str) else request.data
    return Response(url, fetch(url, body))
