# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Fetch the X posts of some accounts for a period into raw notes for an atomic-wiki.

Usage:
    uv run fetch_x_posts.py --since YYYY-MM-DD --until YYYY-MM-DD --out <raw dir> [--max-posts N] <handle>...

The token is read only from X_BEARER_TOKEN. Writes <raw dir>/x-<handle>/<since>--<until>/posts.md
for each handle that has posts. Exit codes: 0 ok (also when the post cap cut the run short),
1 bad or missing arguments, or an unexpected error (an uncaught exception),
2 X_BEARER_TOKEN missing or not a usable token,
3 X API error or network failure (stderr: "X API error <status or network> for <handle>").
"""

# X API v2, checked on 2026-12-13 against:
#   https://docs.x.com/x-api/users/get-posts.md             GET /2/users/{id}/tweets (OpenAPI 2.175)
#   https://docs.x.com/x-api/users/get-user-by-username.md  GET /2/users/by/username/{username}
#   https://docs.x.com/x-api/posts/timelines/integrate.md   fields, pagination, exclude, volume limits
#   https://docs.x.com/x-api/getting-started/pricing.md     $0.005 per post, $0.010 per user returned
# - Host https://api.x.com; both endpoints accept an app-only Bearer token.
# - The user lookup returns id, name and username by default.
# - start_time, end_time: ISO 8601 date-time, start before end. exclude: replies, retweets.
#   Only retweets are excluded: excluding replies would also drop self-replies (threads).
# - max_results: 5 to 100. A page's meta.next_token goes into pagination_token; the last page has none.
# - The timeline reaches only the 3,200 most recent posts; older ones come back as an empty page.
# - tweet.fields=created_at,in_reply_to_user_id,referenced_tweets,note_tweet, as the timelines guide,
#   the fields guide and the changelog write it. A post over 280 characters has its full text in
#   note_tweet.text; its top-level text is shortened.
# - Billing is per resource returned, so the script asks for fields, never for expansions.
# - Unconfirmed: the OpenAPI reference (2.175) names these post.fields, note_post and referenced_posts,
#   and lists in_reply_to_user_id only as an expansion, while every guide uses tweet.fields.
#   The full text is therefore read from note_tweet or note_post, whichever the response carries.
# - Unconfirmed: whether end_time is inclusive, and whether it may lie in the future. The script
#   never sends a future end_time: when the until day has not ended, it sends now minus 30 s.

import argparse
import http.client
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

API = "https://api.x.com/2"
TWEET_FIELDS = "created_at,in_reply_to_user_id,referenced_tweets,note_tweet"
PAGE_MIN, PAGE_MAX = 5, 100

Fetch = Callable[[str, dict[str, str]], tuple[int, dict]]


class ApiError(Exception):
    """An X API request that did not succeed: its HTTP status, or "network"."""

    def __init__(self, status: int | str) -> None:
        super().__init__(status)
        self.status = status


def http_get(url: str, headers: dict[str, str]) -> tuple[int, dict]:
    """GET url and return the HTTP status and the parsed JSON body; an HTTP error returns its status.

    The headers are not sent on to a redirect target, so the token never leaves for another host.
    """
    request = urllib.request.Request(url)
    for name, value in headers.items():
        request.add_unredirected_header(name, value)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as err:
        err.close()
        return err.code, {}


def get_json(fetch: Fetch, url: str, headers: dict[str, str]) -> dict:
    """Return the body of a successful response; a non-200 status or errors without data raise ApiError."""
    try:
        status, body = fetch(url, headers)
    except (OSError, http.client.HTTPException, ValueError) as err:
        # No connection, a timeout, a dropped connection, or a body that is not JSON.
        # Neither the exception text nor the URL is shown.
        raise ApiError("network") from err
    if status != 200 or ("errors" in body and "data" not in body):
        raise ApiError(status)
    return body


def read_timeline(
    fetch: Fetch,
    headers: dict[str, str],
    user_id: str,
    start_time: str,
    end_time: str,
    budget: int,
) -> tuple[list[dict], bool]:
    """Read the user's posts in the time window until the pages end or `budget` posts are read.

    Returns every post the API returned, and whether the timeline was read to the end.
    """
    params = {
        "start_time": start_time,
        "end_time": end_time,
        "exclude": "retweets",
        "tweet.fields": TWEET_FIELDS,
    }
    posts: list[dict] = []
    while True:
        params["max_results"] = str(min(PAGE_MAX, max(PAGE_MIN, budget - len(posts))))
        url = f"{API}/users/{user_id}/tweets?{urllib.parse.urlencode(params)}"
        body = get_json(fetch, url, headers)
        posts.extend(body.get("data", []))
        next_token = body.get("meta", {}).get("next_token")
        if not next_token:
            return posts, True
        if len(posts) >= budget:
            return posts, False
        params["pagination_token"] = next_token


def is_own_post(post: dict, user_id: str) -> bool:
    """True for a post the user wrote: not a retweet, not a reply to someone else (a reply to self is a thread)."""
    if any(ref.get("type") == "retweeted" for ref in post.get("referenced_tweets", [])):
        return False
    return post.get("in_reply_to_user_id", user_id) == user_id


def posted_at(post: dict) -> datetime:
    return datetime.fromisoformat(post["created_at"]).astimezone(UTC)


def render(handle: str, name: str, since: str, until: str, posts: list[dict]) -> str:
    """The posts.md text: a header, then the posts oldest first."""
    lines = [
        f"# @{handle} on X, {since} to {until}",
        "",
        f"- Author: {name} (@{handle})",
        f"- URL: <https://x.com/{handle}>",
        "",
        "---",
    ]
    for post in sorted(posts, key=lambda p: (posted_at(p), int(p["id"]))):
        note = post.get("note_tweet") or post.get("note_post") or {}
        text = note.get("text") or post["text"]
        lines += [
            "",
            f"## {posted_at(post):%Y-%m-%d %H:%M} UTC",
            "",
            text,
            "",
            f"<https://x.com/{handle}/status/{post['id']}>",
        ]
    return "\n".join(lines) + "\n"


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch X posts of some accounts for a period into raw notes."
    )
    parser.add_argument(
        "--since",
        required=True,
        type=date.fromisoformat,
        help="first UTC day, YYYY-MM-DD",
    )
    parser.add_argument(
        "--until",
        required=True,
        type=date.fromisoformat,
        help="last UTC day, YYYY-MM-DD",
    )
    parser.add_argument("--out", required=True, help="raw dir of the wiki")
    # A page asks for at least 5 posts (the API's max_results minimum), so a run can
    # read up to 4 posts past --max-posts. Accepted.
    parser.add_argument(
        "--max-posts",
        type=int,
        default=1500,
        help="stop after this many posts read (default 1500, about $7.50)",
    )
    parser.add_argument(
        "handles",
        nargs="+",
        type=lambda h: h.removeprefix("@"),
        help="X handles, with or without @",
    )
    return parser.parse_args(argv)


def utc_now() -> datetime:
    return datetime.now(UTC)


def time_window(since: date, until: date, now: datetime) -> tuple[str, str]:
    """start_time and end_time for the API: whole UTC days, but never later than 30 s before now."""
    end = min(
        datetime.combine(until, time(23, 59, 59), UTC), now - timedelta(seconds=30)
    )
    return f"{since.isoformat()}T00:00:00Z", end.strftime("%Y-%m-%dT%H:%M:%SZ")


def main(
    argv: list[str],
    env: Mapping[str, str] = os.environ,
    fetch: Fetch = http_get,
    now: Callable[[], datetime] = utc_now,
) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as stop:
        # argparse exits 0 after --help and 2 on a usage error; 2 is kept for a missing token.
        return 1 if stop.code else 0
    # A token read from a CRLF file ends in "\r"; one that still holds whitespace or a
    # control character would make http.client raise an error that quotes it.
    token = env.get("X_BEARER_TOKEN", "").strip()
    if not token or any(ch.isspace() or not ch.isprintable() for ch in token):
        print(
            "X_BEARER_TOKEN is not set or not a usable token: X posts are not read.",
            file=sys.stderr,
        )
        return 2
    headers = {"Authorization": f"Bearer {token}"}
    since, until = args.since.isoformat(), args.until.isoformat()
    start_time, end_time = time_window(args.since, args.until, now())
    total = 0
    truncated: list[str] = []
    for handle in args.handles:
        if total >= args.max_posts:
            truncated.append(handle)
            print(f"{handle}: 0 posts")
            continue
        try:
            user = get_json(
                fetch,
                f"{API}/users/by/username/{urllib.parse.quote(handle, safe='')}",
                headers,
            )["data"]
            posts, complete = read_timeline(
                fetch, headers, user["id"], start_time, end_time, args.max_posts - total
            )
        except ApiError as err:
            print(f"X API error {err.status} for {handle}", file=sys.stderr)
            return 3
        total += len(posts)
        if not complete:
            truncated.append(handle)
        kept = [post for post in posts if is_own_post(post, user["id"])]
        if not kept:
            print(f"{handle}: 0 posts")
            continue
        path = Path(args.out) / f"x-{handle.lower()}" / f"{since}--{until}" / "posts.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            render(handle, user["name"], since, until, kept),
            encoding="utf-8",
            newline="\n",
        )
        print(f"{handle}: {len(kept)} posts -> {path.as_posix()}")
    if truncated:
        print(f"TRUNCATED: {', '.join(truncated)}")
    print(f"TOTAL: {total} posts read")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
