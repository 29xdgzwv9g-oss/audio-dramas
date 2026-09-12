from __future__ import annotations

import pytest

from dramakit.estimate import RuntimeEstimate, calibrate, estimate_runtime, within_target
from dramakit.schemas import Line, LineKind, Performer, Scene, Script, TimeOfDay


def _line(
    kind: LineKind,
    *,
    index: int,
    text: str = "",
    speaker: str | None = None,
    performer: Performer | None = None,
    pause_before_ms: int = 0,
    duration_ms: int | None = None,
) -> Line:
    return Line(
        line_id=f"S01E01_01_{index:03d}",
        scene_number=1,
        index=index,
        kind=kind,
        speaker=speaker,
        text=text,
        pause_before_ms=pause_before_ms,
        performer=performer,
        duration_ms=duration_ms,
    )


def _script(lines: list[Line]) -> Script:
    scene = Scene(
        scene_number=1,
        location="loc-office",
        cast=["char-mara"],
        time=TimeOfDay.DAY,
        act="act_one",
        lines=lines,
    )
    return Script(episode_id="S01E01", title="T", scenes=[scene])


def _words(n: int) -> str:
    return " ".join(f"w{i}" for i in range(n))


# --------------------------------------------------------------------------- estimate_runtime


def test_estimate_runtime_matches_hand_calculation(repo):
    series = repo.series
    lines = [
        _line(LineKind.NARRATION, index=1, text=_words(5)),
        _line(
            LineKind.DIALOGUE,
            index=2,
            text=_words(3),
            speaker="char-mara",
            performer=Performer.HUMAN,
            pause_before_ms=500,
        ),
        _line(LineKind.INTERIOR, index=3, text=_words(2), speaker="char-mara", performer=Performer.HUMAN),
        _line(LineKind.SFX, index=4),
        _line(LineKind.MUSIC, index=5),
        _line(LineKind.SILENCE, index=6, duration_ms=1000),
    ]
    script = _script(lines)
    estimate = estimate_runtime(script, series)

    expected_narration = 5 / series.wpm.narration * 60
    expected_dialogue = 3 / series.wpm.dialogue * 60
    expected_interior = 2 / series.wpm.interior * 60
    expected_speech = expected_narration + expected_dialogue + expected_interior
    expected_cue = 2 * series.wpm.seconds_per_cue
    expected_pause = 0.5 + 1.0
    expected_total = expected_speech + expected_cue + expected_pause

    assert estimate.word_count == 10
    assert estimate.speech_seconds == pytest.approx(expected_speech)
    assert estimate.cue_seconds == pytest.approx(expected_cue)
    assert estimate.pause_seconds == pytest.approx(expected_pause)
    assert estimate.total_seconds == pytest.approx(expected_total)
    assert estimate.minutes == pytest.approx(expected_total / 60)
    assert estimate.by_kind_seconds[LineKind.NARRATION] == pytest.approx(expected_narration)
    assert estimate.by_kind_seconds[LineKind.DIALOGUE] == pytest.approx(expected_dialogue)
    assert estimate.by_kind_seconds[LineKind.INTERIOR] == pytest.approx(expected_interior)


def test_estimate_runtime_ignores_cue_kind_for_speech(repo):
    series = repo.series
    script = _script([_line(LineKind.AMBIENCE, index=1)])
    estimate = estimate_runtime(script, series)
    assert estimate.speech_seconds == 0.0
    assert estimate.cue_seconds == pytest.approx(series.wpm.seconds_per_cue)
    assert estimate.word_count == 0


# --------------------------------------------------------------------------- within_target


def test_within_target_boundaries(repo):
    series = repo.series
    target = series.format.runtime_target_minutes
    tolerance = series.format.runtime_tolerance_pct / 100.0

    low_minutes = target * (1 - tolerance)
    high_minutes = target * (1 + tolerance)

    at_low = RuntimeEstimate(0, 0, 0, 0, low_minutes * 60, {})
    at_high = RuntimeEstimate(0, 0, 0, 0, high_minutes * 60, {})
    just_below = RuntimeEstimate(0, 0, 0, 0, low_minutes * 60 - 1, {})
    just_above = RuntimeEstimate(0, 0, 0, 0, high_minutes * 60 + 1, {})
    on_target = RuntimeEstimate(0, 0, 0, 0, target * 60, {})

    assert within_target(at_low, series) is True
    assert within_target(at_high, series) is True
    assert within_target(on_target, series) is True
    assert within_target(just_below, series) is False
    assert within_target(just_above, series) is False


# --------------------------------------------------------------------------- calibrate


def test_calibrate_recovers_planted_rates(repo):
    series = repo.series
    planted_narration = 120.0
    planted_dialogue = 100.0
    planted_interior = 90.0

    def measured(n_words: int, d_words: int, i_words: int) -> float:
        return (
            n_words / planted_narration * 60
            + d_words / planted_dialogue * 60
            + i_words / planted_interior * 60
        )

    observations = [
        (_script([_line(LineKind.NARRATION, index=1, text=_words(600))]), measured(600, 0, 0)),
        (
            _script(
                [_line(LineKind.DIALOGUE, index=1, text=_words(500), speaker="char-mara", performer=Performer.HUMAN)]
            ),
            measured(0, 500, 0),
        ),
        (
            _script(
                [_line(LineKind.INTERIOR, index=1, text=_words(450), speaker="char-mara", performer=Performer.HUMAN)]
            ),
            measured(0, 0, 450),
        ),
        (
            _script(
                [
                    _line(LineKind.NARRATION, index=1, text=_words(300)),
                    _line(
                        LineKind.DIALOGUE,
                        index=2,
                        text=_words(250),
                        speaker="char-mara",
                        performer=Performer.HUMAN,
                    ),
                    _line(
                        LineKind.INTERIOR,
                        index=3,
                        text=_words(225),
                        speaker="char-mara",
                        performer=Performer.HUMAN,
                    ),
                ]
            ),
            measured(300, 250, 225),
        ),
    ]

    calibrated = calibrate(observations, series)
    assert calibrated.narration == pytest.approx(planted_narration, rel=1e-3)
    assert calibrated.dialogue == pytest.approx(planted_dialogue, rel=1e-3)
    assert calibrated.interior == pytest.approx(planted_interior, rel=1e-3)
    assert calibrated.seconds_per_cue == series.wpm.seconds_per_cue


def test_calibrate_refuses_too_few_observations(repo):
    series = repo.series
    observations = [
        (_script([_line(LineKind.NARRATION, index=1, text=_words(100))]), 40.0),
        (_script([_line(LineKind.DIALOGUE, index=1, text=_words(100), speaker="char-mara", performer=Performer.HUMAN)]), 40.0),
    ]
    result = calibrate(observations, series)
    assert result is series.wpm


def test_calibrate_refuses_degenerate_system(repo):
    series = repo.series
    # Every observation only exercises narration: dialogue/interior columns are all zero,
    # so the normal-equations matrix is singular and cannot identify their rates.
    observations = [
        (_script([_line(LineKind.NARRATION, index=1, text=_words(100))]), 50.0),
        (_script([_line(LineKind.NARRATION, index=1, text=_words(200))]), 100.0),
        (_script([_line(LineKind.NARRATION, index=1, text=_words(300))]), 150.0),
    ]
    result = calibrate(observations, series)
    assert result is series.wpm


def test_calibrate_refuses_out_of_range_rate(repo):
    series = repo.series
    # An implausibly fast planted rate (well above 260 wpm) must be rejected wholesale.
    implausible_rate = 900.0

    def measured(n_words: int) -> float:
        return n_words / implausible_rate * 60

    observations = [
        (_script([_line(LineKind.NARRATION, index=1, text=_words(900))]), measured(900)),
        (
            _script(
                [_line(LineKind.DIALOGUE, index=1, text=_words(500), speaker="char-mara", performer=Performer.HUMAN)]
            ),
            500 / 100 * 60,
        ),
        (
            _script(
                [_line(LineKind.INTERIOR, index=1, text=_words(450), speaker="char-mara", performer=Performer.HUMAN)]
            ),
            450 / 90 * 60,
        ),
    ]
    result = calibrate(observations, series)
    assert result is series.wpm
