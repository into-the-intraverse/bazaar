# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""
Extract subtitles from a YouTube video using only the standard library.
No API keys or external packages required.

Usage:
    uv run get_subtitles.py <youtube_url_or_video_id> [--lang en,ru] [--out FILE]

--lang: subtitle languages in order of preference, comma-separated. The first one the video has
wins, a manual track before an auto-generated one. With none of them (or no --lang), the first
manual track of any language wins, else the first track; stderr then carries a warning.
--out: write the subtitles to FILE, UTF-8 with LF line endings, instead of to stdout.

Output: timestamped subtitle lines, "[MM:SS] text".
stderr: the metadata header (# Title:, # Channel:, # Duration:, # Subtitles:) or an error.
Exit code 1 + message to stderr if subtitles are unavailable.
"""

import argparse
import json
import re
import sys
import urllib.request
import urllib.error
from pathlib import Path


def extract_video_id(url_or_id):
    """Extract VIDEO_ID from various YouTube URL formats or a bare ID."""
    if re.fullmatch(r"[\w-]{11}", url_or_id):
        return url_or_id

    patterns = [
        r"(?:youtube\.com/watch\?.*?v=)([\w-]{11})",
        r"(?:youtu\.be/)([\w-]{11})",
        r"(?:youtube\.com/shorts/)([\w-]{11})",
    ]
    for pat in patterns:
        m = re.search(pat, url_or_id)
        if m:
            return m.group(1)
    return None


def fetch_api_key(video_id):
    """Fetch the public INNERTUBE_API_KEY from the YouTube watch page."""
    req = urllib.request.Request(
        f"https://www.youtube.com/watch?v={video_id}",
        headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"},
    )
    html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="replace")
    m = re.search(r'"INNERTUBE_API_KEY":\s*"([^"]+)"', html)
    if not m:
        raise RuntimeError("Could not find INNERTUBE_API_KEY on the YouTube page.")
    return m.group(1)


def fetch_player(video_id, api_key):
    """Call the InnerTube player endpoint and return the parsed response."""
    payload = json.dumps({
        "context": {
            "client": {
                "clientName": "ANDROID",
                "clientVersion": "20.10.38",
            }
        },
        "videoId": video_id,
    }).encode()

    req = urllib.request.Request(
        f"https://www.youtube.com/youtubei/v1/player?key={api_key}",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "com.google.android.youtube/20.10.38",
        },
    )
    return json.loads(urllib.request.urlopen(req, timeout=15).read().decode())


def caption_tracks(player):
    """Extract the caption track list from a player response."""
    captions = player.get("captions")
    if not captions:
        return []
    renderer = captions.get("playerCaptionsTracklistRenderer")
    if not renderer:
        return []
    return renderer.get("captionTracks", [])


def video_metadata(player):
    """Extract title / channel / duration from a player response."""
    details = player.get("videoDetails", {})
    length = details.get("lengthSeconds")
    return {
        "title": details.get("title"),
        "channel": details.get("author"),
        "duration_s": int(length) if length and length.isdigit() else None,
    }


def languages(value):
    """The --lang value as a list of lowercase codes, in the order given."""
    return [code.strip().lower() for code in value.split(",") if code.strip()]


def speaks(track, lang):
    """True when the track is in `lang`: the same code, or a regional variant such as en-US."""
    code = track.get("languageCode", "").lower()
    return code == lang or code.startswith(lang + "-")


def manual_first(tracks):
    """The first manual track (no kind=asr), else the first auto-generated one."""
    manual = [t for t in tracks if t.get("kind") != "asr"]
    return manual[0] if manual else tracks[0]


def pick_track(tracks, preferred=()):
    """Pick the track of the first preferred language the video has; else any track.

    Returns (track, matched): matched is False when no preferred language was available.
    """
    if not tracks:
        return None, False
    for lang in preferred:
        found = [t for t in tracks if speaks(t, lang)]
        if found:
            return manual_first(found), True
    return manual_first(tracks), not preferred


def fetch_subtitles(track):
    """Download subtitle text from a caption track and return timestamped lines."""
    base_url = track["baseUrl"]
    # Ensure json3 format
    sub_url = base_url.replace("&fmt=srv3", "") + "&fmt=json3"
    req = urllib.request.Request(
        sub_url,
        headers={"User-Agent": "com.google.android.youtube/20.10.38"},
    )
    sub_data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())

    lines = []
    for ev in sub_data.get("events", []):
        segs = ev.get("segs")
        if not segs:
            continue
        text = "".join(s.get("utf8", "") for s in segs).strip()
        if not text or text == "\n":
            continue
        ms = ev.get("tStartMs", 0)
        mm = ms // 60000
        ss = (ms % 60000) // 1000
        lines.append(f"[{mm:02d}:{ss:02d}] {text}")
    return lines


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Extract subtitles from a YouTube video.")
    parser.add_argument("url", help="YouTube URL or video ID")
    parser.add_argument(
        "--lang",
        type=languages,
        default=[],
        help="languages in order of preference, comma-separated, e.g. en,ru",
    )
    parser.add_argument("--out", type=Path, help="write the subtitles to this file (UTF-8)")
    return parser.parse_args(argv)


def main(argv):
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        return 1 if stop.code else 0

    video_id = extract_video_id(args.url)
    if not video_id:
        print(f"Error: could not extract video ID from '{args.url}'", file=sys.stderr)
        return 1

    api_key = fetch_api_key(video_id)
    player = fetch_player(video_id, api_key)
    tracks = caption_tracks(player)

    meta = video_metadata(player)
    if meta["title"]:
        print(f"# Title: {meta['title']}", file=sys.stderr)
    if meta["channel"]:
        print(f"# Channel: {meta['channel']}", file=sys.stderr)
    if meta["duration_s"]:
        mm, ss = divmod(meta["duration_s"], 60)
        print(f"# Duration: {mm:02d}:{ss:02d}", file=sys.stderr)

    if not tracks:
        print("No subtitles available for this video.", file=sys.stderr)
        return 1

    track, matched = pick_track(tracks, args.lang)
    lang = track.get("languageCode", "unknown")
    kind = "auto-generated" if track.get("kind") == "asr" else "manual"
    print(f"# Subtitles: {lang} ({kind})", file=sys.stderr)
    if not matched:
        wanted = ", ".join(args.lang)
        print(f"# Warning: no subtitles in {wanted}; took {lang} instead.", file=sys.stderr)

    text = "\n".join(fetch_subtitles(track)) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    # Titles and subtitles are not ASCII-only; a Windows pipe defaults to the ANSI code page.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
