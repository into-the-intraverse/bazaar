"""Tests for get_subtitles.py: track choice by language order, and --out. No network."""

import importlib

import pytest

get_subtitles = importlib.import_module("get_subtitles")


def track(code, asr=False):
    item = {"languageCode": code, "baseUrl": f"https://example.invalid/{code}"}
    if asr:
        item["kind"] = "asr"
    return item


def test_languages_keep_their_order_and_drop_blanks():
    assert get_subtitles.languages(" en, RU ,,de") == ["en", "ru", "de"]


def test_first_listed_language_the_video_has_wins():
    tracks = [track("de"), track("ru"), track("en", asr=True)]

    chosen, matched = get_subtitles.pick_track(tracks, ["fr", "ru", "en"])

    assert chosen["languageCode"] == "ru"
    assert matched


def test_manual_track_beats_auto_generated_in_the_same_language():
    tracks = [track("en", asr=True), track("en-GB")]

    chosen, _ = get_subtitles.pick_track(tracks, ["en"])

    assert chosen["languageCode"] == "en-GB"


def test_a_language_code_matches_regional_variants_only():
    tracks = [track("enx"), track("en-US", asr=True)]

    chosen, matched = get_subtitles.pick_track(tracks, ["en"])

    assert chosen["languageCode"] == "en-US"
    assert matched


def test_no_listed_language_falls_back_to_a_manual_track():
    tracks = [track("ja", asr=True), track("de")]

    chosen, matched = get_subtitles.pick_track(tracks, ["en", "ru"])

    assert chosen["languageCode"] == "de"
    assert not matched


def test_no_preference_takes_a_manual_track_without_warning():
    chosen, matched = get_subtitles.pick_track([track("ja", asr=True), track("de")])

    assert chosen["languageCode"] == "de"
    assert matched


def test_no_tracks_gives_none():
    assert get_subtitles.pick_track([], ["en"]) == (None, False)


@pytest.fixture
def offline(monkeypatch):
    """Answer the three network calls with a Russian video that has ru and de tracks."""
    player = {
        "videoDetails": {"title": "Видео 日本 🎥", "author": "Канал", "lengthSeconds": "75"},
        "captions": {
            "playerCaptionsTracklistRenderer": {
                "captionTracks": [track("de"), track("ru", asr=True)]
            }
        },
    }
    monkeypatch.setattr(get_subtitles, "fetch_api_key", lambda video_id: "key")
    monkeypatch.setattr(get_subtitles, "fetch_player", lambda video_id, key: player)
    monkeypatch.setattr(
        get_subtitles,
        "fetch_subtitles",
        lambda chosen: [f"[00:00] {chosen['languageCode']}: привет", "[01:05] 日本"],
    )


def test_out_writes_utf8_with_lf_and_nothing_to_stdout(offline, tmp_path, capsys):
    out = tmp_path / "new folder" / "transcript.md"

    code = get_subtitles.main(
        ["https://youtu.be/jqoFP9QapXI", "--lang", "en,ru", "--out", str(out)]
    )

    captured = capsys.readouterr()
    assert code == 0
    assert out.read_bytes() == "[00:00] ru: привет\n[01:05] 日本\n".encode("utf-8")
    assert captured.out == ""
    assert captured.err.splitlines() == [
        "# Title: Видео 日本 🎥",
        "# Channel: Канал",
        "# Duration: 01:15",
        "# Subtitles: ru (auto-generated)",
    ]


def test_warns_when_no_listed_language_is_available(offline, capsys):
    code = get_subtitles.main(["jqoFP9QapXI", "--lang", "en,fr"])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out.startswith("[00:00] de: привет\n")
    assert "# Warning: no subtitles in en, fr; took de instead." in captured.err


def test_bad_url_and_bad_arguments_exit_1(capsys):
    assert get_subtitles.main(["https://example.com/not-a-video"]) == 1
    assert "could not extract video ID" in capsys.readouterr().err
    assert get_subtitles.main([]) == 1
