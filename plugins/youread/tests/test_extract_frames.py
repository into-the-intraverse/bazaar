"""Tests for extract_frames.py: which sample a visual is taken from, and when it is stamped."""

import importlib

extract_frames = importlib.import_module("extract_frames")

CELLS = extract_frames.GRID**2


def shown(level, samples):
    return [bytes([level]) * CELLS] * samples


def moments(frames, sample_s=2):
    found = extract_frames.select_candidates(frames, sample_s)
    return [(k["start"], k["t"], k["dur"]) for k in found]


def test_a_visual_is_stamped_at_its_first_sample_and_taken_from_its_last():
    assert moments(shown(0, 5) + shown(100, 4)) == [(0, 8, 10), (10, 16, 8)]


def test_a_visual_shown_again_keeps_the_time_of_its_first_showing():
    frames = shown(0, 5) + shown(100, 4) + shown(0, 3)

    assert moments(frames) == [(0, 8, 16), (10, 16, 8)]


def test_a_visual_held_for_minutes_is_stamped_when_it_came_on_screen():
    frames = shown(0, 3) + shown(100, 60)

    assert [start for start, _, _ in moments(frames)] == [0, 6]
