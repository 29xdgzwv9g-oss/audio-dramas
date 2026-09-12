"""Runtime estimation and speech-rate calibration.

`estimate_runtime` turns a parsed `Script` into a predicted running time before anything is
synthesised, so pacing problems surface at the draft stage rather than after a render bill.
`calibrate` closes the loop: once episodes have measured durations, it refits the per-kind
words-per-minute constants those estimates depend on.
"""

from __future__ import annotations

from dataclasses import dataclass

from .schemas import LineKind, Script, Series, WordsPerMinute

_SPOKEN_KINDS = (LineKind.NARRATION, LineKind.DIALOGUE, LineKind.INTERIOR)
_CUE_KINDS = {LineKind.SFX, LineKind.MUSIC, LineKind.AMBIENCE}

#: Below this many observations, a least-squares fit is not meaningfully constrained.
_MIN_OBSERVATIONS = 3
_MIN_WPM = 60.0
_MAX_WPM = 260.0


@dataclass(frozen=True)
class RuntimeEstimate:
    word_count: int
    speech_seconds: float
    cue_seconds: float
    pause_seconds: float
    total_seconds: float
    by_kind_seconds: dict[LineKind, float]

    @property
    def minutes(self) -> float:
        return self.total_seconds / 60.0


def _rate_for(series: Series, kind: LineKind) -> float:
    return {
        LineKind.NARRATION: series.wpm.narration,
        LineKind.DIALOGUE: series.wpm.dialogue,
        LineKind.INTERIOR: series.wpm.interior,
    }[kind]


def estimate_runtime(script: Script, series: Series) -> RuntimeEstimate:
    by_kind_seconds: dict[LineKind, float] = {}
    speech_seconds = 0.0
    for kind in _SPOKEN_KINDS:
        words = script.word_count_of_kind(kind)
        rate = _rate_for(series, kind)
        seconds = (words / rate * 60.0) if rate else 0.0
        by_kind_seconds[kind] = seconds
        speech_seconds += seconds

    cue_seconds = 0.0
    pause_seconds = 0.0
    for line in script.lines():
        if line.kind in _CUE_KINDS:
            cue_seconds += series.wpm.seconds_per_cue
        pause_seconds += line.pause_before_ms / 1000.0
        if line.kind is LineKind.SILENCE and line.duration_ms:
            pause_seconds += line.duration_ms / 1000.0

    total_seconds = speech_seconds + cue_seconds + pause_seconds
    return RuntimeEstimate(
        word_count=script.word_count(),
        speech_seconds=speech_seconds,
        cue_seconds=cue_seconds,
        pause_seconds=pause_seconds,
        total_seconds=total_seconds,
        by_kind_seconds=by_kind_seconds,
    )


def within_target(estimate: RuntimeEstimate, series: Series) -> bool:
    target = series.format.runtime_target_minutes
    tolerance = series.format.runtime_tolerance_pct / 100.0
    low = target * (1 - tolerance)
    high = target * (1 + tolerance)
    return low <= estimate.minutes <= high


def _cue_and_pause_seconds(script: Script, series: Series) -> float:
    seconds = 0.0
    for line in script.lines():
        if line.kind in _CUE_KINDS:
            seconds += series.wpm.seconds_per_cue
        seconds += line.pause_before_ms / 1000.0
        if line.kind is LineKind.SILENCE and line.duration_ms:
            seconds += line.duration_ms / 1000.0
    return seconds


def _solve_3x3(matrix: list[list[float]], vector: list[float]) -> list[float] | None:
    """Gaussian elimination with partial pivoting. `None` if singular or ill-conditioned."""
    n = 3
    augmented = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    scale = max((abs(v) for row in matrix for v in row), default=0.0) or 1.0
    threshold = scale * 1e-9

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(augmented[r][col]))
        if abs(augmented[pivot_row][col]) < threshold:
            return None
        augmented[col], augmented[pivot_row] = augmented[pivot_row], augmented[col]
        pivot = augmented[col][col]
        for row in range(col + 1, n):
            factor = augmented[row][col] / pivot
            for c in range(col, n + 1):
                augmented[row][c] -= factor * augmented[col][c]

    solution = [0.0] * n
    for i in reversed(range(n)):
        residual = augmented[i][n] - sum(augmented[i][j] * solution[j] for j in range(i + 1, n))
        solution[i] = residual / augmented[i][i]
    return solution


def calibrate(observations: list[tuple[Script, float]], series: Series) -> WordsPerMinute:
    """Refit per-kind words-per-minute from measured episode durations.

    Solved as ordinary least squares in seconds-per-word (linear in the regressors), then
    converted back to words-per-minute, because words-per-minute itself enters the runtime
    model as a reciprocal and would make the system nonlinear.
    """
    if len(observations) < _MIN_OBSERVATIONS:
        return series.wpm

    rows: list[list[float]] = []
    targets: list[float] = []
    for script, measured_seconds in observations:
        row = [float(script.word_count_of_kind(kind)) for kind in _SPOKEN_KINDS]
        target = measured_seconds - _cue_and_pause_seconds(script, series)
        rows.append(row)
        targets.append(target)

    normal_matrix = [[0.0] * 3 for _ in range(3)]
    normal_vector = [0.0, 0.0, 0.0]
    for row, target in zip(rows, targets):
        for i in range(3):
            normal_vector[i] += row[i] * target
            for j in range(3):
                normal_matrix[i][j] += row[i] * row[j]

    solution = _solve_3x3(normal_matrix, normal_vector)
    if solution is None:
        return series.wpm

    rates: list[float] = []
    for seconds_per_word in solution:
        if seconds_per_word <= 0:
            return series.wpm
        rates.append(60.0 / seconds_per_word)

    if any(rate < _MIN_WPM or rate > _MAX_WPM for rate in rates):
        return series.wpm

    narration, dialogue, interior = rates
    return WordsPerMinute(
        narration=narration,
        dialogue=dialogue,
        interior=interior,
        seconds_per_cue=series.wpm.seconds_per_cue,
    )
