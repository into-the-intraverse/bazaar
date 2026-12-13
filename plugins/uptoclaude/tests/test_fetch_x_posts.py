"""Tests for fetch_x_posts.py. HTTP is replaced by a fake `fetch`; nothing goes to the network."""

import importlib
import io
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "uptoclaude" / "scripts"
sys.path.insert(0, str(SCRIPTS))
fetch_x_posts = importlib.import_module("fetch_x_posts")

TOKEN = "s3cr3t-token-value"
ENV = {"X_BEARER_TOKEN": TOKEN}
SINCE, UNTIL = "2026-12-01", "2026-12-13"
AFTER_PERIOD = datetime(2026, 12, 20, tzinfo=UTC)


class FakeX:
    """Answers user lookups and timeline pages like the X API, and records every request.

    users: {username lowercase: user object}
    pages: {user id: [list of posts per page]}; page i > 0 is reached with pagination_token "page<i>".
    errors: {username lowercase or (user id, page index): HTTP status to return instead}
    """

    def __init__(self, users, pages, errors=None):
        self.users = users
        self.pages = pages
        self.errors = errors or {}
        self.requests = []

    def __call__(self, url, headers):
        self.requests.append((url, headers))
        parts = urlsplit(url)
        query = parse_qs(parts.query)
        lookup = re.fullmatch(r"/2/users/by/username/(\w+)", parts.path)
        if lookup:
            name = lookup.group(1).lower()
            if name in self.errors:
                return self.errors[name], {}
            return 200, {"data": self.users[name]}
        timeline = re.fullmatch(r"/2/users/(\d+)/tweets", parts.path)
        assert timeline, f"unexpected request {url}"
        user_id = timeline.group(1)
        token = query.get("pagination_token", [None])[0]
        index = 0 if token is None else int(token.removeprefix("page"))
        if (user_id, index) in self.errors:
            return self.errors[(user_id, index)], {}
        user_pages = self.pages.get(user_id, [[]])
        page = user_pages[index]
        body = {"meta": {"result_count": len(page)}}
        if page:
            body["data"] = page
        if index + 1 < len(user_pages):
            body["meta"]["next_token"] = f"page{index + 1}"
        return 200, body

    def timeline_requests(self, user_id):
        return [
            parse_qs(urlsplit(url).query)
            for url, _ in self.requests
            if urlsplit(url).path == f"/2/users/{user_id}/tweets"
        ]


def user(user_id, username, name):
    return {"id": user_id, "username": username, "name": name}


def post(post_id, created_at, text, **extra):
    return {"id": post_id, "created_at": created_at, "text": text, **extra}


def run(raw, handles, fake, env=ENV, extra=(), **kwargs):
    argv = ["--since", SINCE, "--until", UNTIL, "--out", str(raw), *extra, *handles]
    return fetch_x_posts.main(argv, env=env, fetch=fake, **kwargs)


def posts_file(raw, handle):
    return raw / f"x-{handle.lower()}" / f"{SINCE}--{UNTIL}" / "posts.md"


def test_no_token_exits_2(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {"1": [[post("11", "2026-12-02T10:00:00.000Z", "hi")]]},
    )

    code = run(raw, ["alice"], fake, env={})

    captured = capsys.readouterr()
    assert code == 2
    assert "X_BEARER_TOKEN" in captured.err
    assert fake.requests == []
    assert not raw.exists()


def test_bad_arguments_exit_1_without_token(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX({}, {})
    bad_date = ["--since", "2026-13-45", "--until", UNTIL, "--out", str(raw), "alice"]
    no_out = ["--since", SINCE, "--until", UNTIL, "alice"]

    for argv in (bad_date, no_out):
        assert fetch_x_posts.main(argv, env={}, fetch=fake) == 1
        assert "X_BEARER_TOKEN" not in capsys.readouterr().err
    assert fake.requests == []
    assert not raw.exists()


def test_writes_posts_oldest_first(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX(
        {"anthropicai": user("1", "AnthropicAI", "Anthropic")},
        {
            "1": [
                [
                    post("102", "2026-12-10T18:30:41.000Z", "Newer post"),
                    post("101", "2026-12-02T09:05:00.000Z", "Older post"),
                ]
            ]
        },
    )

    code = run(raw, ["@AnthropicAI"], fake)

    path = posts_file(raw, "AnthropicAI")
    assert code == 0
    assert path.read_text(encoding="utf-8") == (
        "# @AnthropicAI on X, 2026-12-01 to 2026-12-13\n"
        "\n"
        "- Author: Anthropic (@AnthropicAI)\n"
        "- URL: <https://x.com/AnthropicAI>\n"
        "\n"
        "---\n"
        "\n"
        "## 2026-12-02 09:05 UTC\n"
        "\n"
        "Older post\n"
        "\n"
        "<https://x.com/AnthropicAI/status/101>\n"
        "\n"
        "## 2026-12-10 18:30 UTC\n"
        "\n"
        "Newer post\n"
        "\n"
        "<https://x.com/AnthropicAI/status/102>\n"
    )
    out_lines = capsys.readouterr().out.splitlines()
    assert out_lines == [
        f"AnthropicAI: 2 posts -> {path.as_posix()}",
        "TOTAL: 2 posts read",
    ]


def test_drops_retweets_and_replies_to_others_keeps_self_replies(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {
            "1": [
                [
                    post(
                        "14",
                        "2026-12-05T10:00:00.000Z",
                        "Thread part two",
                        in_reply_to_user_id="1",
                        referenced_tweets=[{"type": "replied_to", "id": "11"}],
                    ),
                    post(
                        "13",
                        "2026-12-04T10:00:00.000Z",
                        "Reply to bob",
                        in_reply_to_user_id="2",
                        referenced_tweets=[{"type": "replied_to", "id": "99"}],
                    ),
                    post(
                        "12",
                        "2026-12-03T10:00:00.000Z",
                        "RT @bob: a retweet",
                        referenced_tweets=[{"type": "retweeted", "id": "98"}],
                    ),
                    post("11", "2026-12-02T10:00:00.000Z", "Thread part one"),
                ]
            ]
        },
    )

    code = run(raw, ["alice"], fake)

    content = posts_file(raw, "alice").read_text(encoding="utf-8")
    assert code == 0
    assert "Thread part one" in content
    assert "Thread part two" in content
    assert "a retweet" not in content
    assert "Reply to bob" not in content
    out = capsys.readouterr().out
    assert f"alice: 2 posts -> {posts_file(raw, 'alice').as_posix()}" in out
    assert "TOTAL: 4 posts read" in out


def test_follows_pagination(tmp_path):
    raw = tmp_path / "raw"
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {
            "1": [
                [
                    post("13", "2026-12-04T10:00:00.000Z", "Third"),
                    post("12", "2026-12-03T10:00:00.000Z", "Second"),
                ],
                [post("11", "2026-12-02T10:00:00.000Z", "First")],
            ]
        },
    )

    code = run(raw, ["alice"], fake, now=lambda: AFTER_PERIOD)

    assert code == 0
    first, second = fake.timeline_requests("1")
    assert "pagination_token" not in first
    assert second["pagination_token"] == ["page1"]
    for query in (first, second):
        assert query["start_time"] == ["2026-12-01T00:00:00Z"]
        assert query["end_time"] == ["2026-12-13T23:59:59Z"]
        assert query["exclude"] == ["retweets"]
        assert query["max_results"] == ["100"]
        fields = query["tweet.fields"][0].split(",")
        assert {
            "created_at",
            "in_reply_to_user_id",
            "referenced_tweets",
            "note_tweet",
        } <= set(fields)
    content = posts_file(raw, "alice").read_text(encoding="utf-8")
    assert content.index("First") < content.index("Second") < content.index("Third")


def test_end_time_never_in_the_future(tmp_path):
    raw = tmp_path / "raw"
    fake = FakeX({"alice": user("1", "alice", "Alice")}, {"1": [[]]})
    during_until_day = datetime(2026, 12, 13, 15, 20, 45, tzinfo=UTC)

    assert run(raw, ["alice"], fake, now=lambda: during_until_day) == 0

    (query,) = fake.timeline_requests("1")
    assert query["end_time"] == ["2026-12-13T15:20:15Z"]


def test_cap_stops_and_reports_truncated(tmp_path, capsys):
    raw = tmp_path / "raw"
    three_posts = [
        post(f"{user_id}{n}", f"2026-12-0{n}T10:00:00.000Z", f"post {n} of {user_id}")
        for user_id in ("1", "2")
        for n in (3, 2, 1)
    ]
    fake = FakeX(
        {"alice": user("1", "alice", "Alice"), "bob": user("2", "bob", "Bob")},
        {"1": [three_posts[:3]], "2": [three_posts[3:]]},
    )

    code = run(raw, ["alice", "bob"], fake, extra=["--max-posts", "3"])

    out = capsys.readouterr().out
    assert code == 0
    assert "TRUNCATED: bob" in out.splitlines()
    assert out.splitlines()[-1] == "TOTAL: 3 posts read"
    assert posts_file(raw, "alice").exists()
    assert fake.timeline_requests("2") == []


def test_api_error_exits_3_and_writes_nothing_for_that_handle(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {
            "1": [
                [post("12", "2026-12-03T10:00:00.000Z", "Second")],
                [post("11", "2026-12-02T10:00:00.000Z", "First")],
            ]
        },
        errors={("1", 1): 429},
    )

    code = run(raw, ["alice"], fake)

    assert code == 3
    assert "X API error 429 for alice" in capsys.readouterr().err
    assert not (raw / "x-alice").exists()


def test_zero_posts_writes_no_file(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX({"alice": user("1", "alice", "Alice")}, {"1": [[]]})

    code = run(raw, ["alice"], fake)

    assert code == 0
    assert capsys.readouterr().out.splitlines() == [
        "alice: 0 posts",
        "TOTAL: 0 posts read",
    ]
    assert not (raw / "x-alice").exists()


def test_token_never_printed(tmp_path, capsys):
    raw = tmp_path / "raw"
    users = {"alice": user("1", "alice", "Alice")}
    pages = {"1": [[post("11", "2026-12-02T10:00:00.000Z", "hello")]]}
    ok = FakeX(users, pages)

    assert run(raw, ["alice"], ok) == 0
    success = capsys.readouterr()
    assert all(
        headers["Authorization"] == f"Bearer {TOKEN}" for _, headers in ok.requests
    )
    assert TOKEN not in success.out + success.err
    assert TOKEN not in posts_file(raw, "alice").read_text(encoding="utf-8")

    failing = FakeX(users, pages, errors={"alice": 401})
    assert run(tmp_path / "raw2", ["alice"], failing) == 3
    failure = capsys.readouterr()
    assert "X API error 401 for alice" in failure.err
    assert TOKEN not in failure.out + failure.err


def test_long_post_uses_full_text(tmp_path):
    raw = tmp_path / "raw"
    full_text = "The whole long post, past 280 characters. " + "More words here. " * 20
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {
            "1": [
                [
                    post(
                        "11",
                        "2026-12-02T10:00:00.000Z",
                        "Cut-off preview of a long post…",
                        note_tweet={"text": full_text},
                    ),
                ]
            ]
        },
    )

    assert run(raw, ["alice"], fake) == 0

    content = posts_file(raw, "alice").read_text(encoding="utf-8")
    assert full_text in content
    assert "Cut-off preview" not in content


def test_long_post_uses_full_text_from_note_post(tmp_path):
    raw = tmp_path / "raw"
    full_text = "The whole long post, past 280 characters. " + "More words here. " * 20
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {
            "1": [
                [
                    post(
                        "11",
                        "2026-12-02T10:00:00.000Z",
                        "Cut-off preview of a long post…",
                        note_post={"text": full_text},
                    ),
                ]
            ]
        },
    )

    assert run(raw, ["alice"], fake) == 0

    content = posts_file(raw, "alice").read_text(encoding="utf-8")
    assert full_text in content
    assert "Cut-off preview" not in content


def test_token_with_trailing_cr_is_stripped(tmp_path):
    raw = tmp_path / "raw"
    fake = FakeX(
        {"alice": user("1", "alice", "Alice")},
        {"1": [[post("11", "2026-12-02T10:00:00.000Z", "hello")]]},
    )

    assert run(raw, ["alice"], fake, env={"X_BEARER_TOKEN": TOKEN + "\r"}) == 0

    assert fake.requests
    assert all(
        headers["Authorization"] == f"Bearer {TOKEN}" for _, headers in fake.requests
    )


def test_token_with_control_character_exits_2(tmp_path, capsys):
    raw = tmp_path / "raw"
    fake = FakeX({"alice": user("1", "alice", "Alice")}, {"1": [[]]})

    code = run(raw, ["alice"], fake, env={"X_BEARER_TOKEN": "leakme\x07parttwo"})

    captured = capsys.readouterr()
    assert code == 2
    assert "X_BEARER_TOKEN" in captured.err
    for part in ("leakme", "parttwo"):
        assert part not in captured.out + captured.err
    assert fake.requests == []


def test_network_error_exits_3_without_details(tmp_path, capsys):
    raw = tmp_path / "raw"

    def offline(url, headers):
        raise URLError("getaddrinfo failed")

    code = run(raw, ["alice"], offline)

    captured = capsys.readouterr()
    assert code == 3
    assert captured.err == "X API error network for alice\n"
    assert not raw.exists()


class FakeResponse(io.BytesIO):
    """What urlopen returns: a readable body with a status."""

    status = 200


def test_http_get_lets_url_error_reach_main_as_network_error(
    tmp_path, capsys, monkeypatch
):
    def unreachable(request, timeout):
        raise URLError("timed out")

    monkeypatch.setattr(fetch_x_posts.urllib.request, "urlopen", unreachable)

    with pytest.raises(URLError):
        fetch_x_posts.http_get("https://api.x.com/2/users/by/username/alice", {})
    argv = ["--since", SINCE, "--until", UNTIL, "--out", str(tmp_path / "raw"), "alice"]
    assert fetch_x_posts.main(argv, env=ENV, now=lambda: AFTER_PERIOD) == 3
    assert capsys.readouterr().err == "X API error network for alice\n"


def test_http_get_returns_status_of_http_error(monkeypatch):
    def rate_limited(request, timeout):
        raise HTTPError(
            request.full_url, 429, "Too Many Requests", None, io.BytesIO(b"{}")
        )

    monkeypatch.setattr(fetch_x_posts.urllib.request, "urlopen", rate_limited)

    status, _ = fetch_x_posts.http_get(
        "https://api.x.com/2/users/by/username/alice", {}
    )
    assert status == 429


def test_http_get_keeps_token_off_redirects(monkeypatch):
    sent = []

    def answer(request, timeout):
        sent.append(request)
        return FakeResponse(json.dumps({"data": {"id": "1"}}).encode())

    monkeypatch.setattr(fetch_x_posts.urllib.request, "urlopen", answer)

    result = fetch_x_posts.http_get(
        "https://api.x.com/2/users/by/username/alice",
        {"Authorization": f"Bearer {TOKEN}"},
    )

    assert result == (200, {"data": {"id": "1"}})
    (request,) = sent
    assert request.unredirected_hdrs == {"Authorization": f"Bearer {TOKEN}"}
    assert "Authorization" not in request.headers
