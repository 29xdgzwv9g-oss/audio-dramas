"""Anti-repetition selection over the premise space.

Implements ``selection_rule`` from ``framework/story-engines.yaml``. Without this a
fixed-cast show's effective premise space collapses to about a dozen episodes, endlessly
re-skinned; with usage tracked, it comfortably outlasts a ten-season run.
"""

from __future__ import annotations

import itertools
import math
import random
import re
from collections.abc import Iterable

from .framework import load_story_engines
from .loader import SeriesRepo
from .schemas import EndingType, EscalationShape, LedgerCell, LedgerEntry, UsageLedger

#: Fixed so two calls against the same repo state produce the same suggestions.
_SHUFFLE_SEED = 20240101
#: Keeps generation fast even for a large cast; `next_cell_suggestions` breaks early.
_CANDIDATE_CAP = 3000

_SCALAR_AXES = ("story_engine", "theme_facet", "primary_location")
_ENUM_AXES = ("escalation_shape", "ending_type")
#: Axes a cell may legitimately leave unset. Scored when present, ignored when not, so an
#: unspecified value neither counts against a candidate nor escapes balancing once chosen.
_NULLABLE_AXES = ("cold_open_shape",)

_NON_WORD_RE = re.compile(r"[^a-z0-9 ]")
_WHITESPACE_RE = re.compile(r"\s+")


def _normalize(text: str) -> str:
    lowered = _NON_WORD_RE.sub("", text.lower())
    return _WHITESPACE_RE.sub(" ", lowered).strip()


def trigrams(text: str) -> set[str]:
    normalized = _normalize(text)
    if not normalized:
        return set()
    if len(normalized) < 3:
        return {normalized}
    return {normalized[i : i + 3] for i in range(len(normalized) - 2)}


def trigram_similarity(a: str, b: str) -> float:
    ta, tb = trigrams(a), trigrams(b)
    if not ta and not tb:
        return 1.0
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def logline_conflicts(
    repo: SeriesRepo, logline: str, *, threshold: float | None = None
) -> list[tuple[str, float]]:
    limit = (
        threshold if threshold is not None else repo.series.dedupe.logline_similarity_threshold
    )
    scored = (
        (entry.episode_id, trigram_similarity(logline, entry.logline))
        for entry in repo.ledger.entries
        if entry.logline
    )
    conflicts = [(episode_id, score) for episode_id, score in scored if score >= limit]
    return sorted(conflicts, key=lambda pair: pair[1], reverse=True)


def axis_usage(repo: SeriesRepo) -> dict[str, dict[str, int]]:
    ledger = repo.ledger
    return {
        axis: ledger.axis_counts(axis)
        for axis in (*_SCALAR_AXES, *_ENUM_AXES, *_NULLABLE_AXES, "pairing")
    }


def _preceding_entry(repo: SeriesRepo) -> LedgerEntry | None:
    entries = repo.ledger.entries
    return entries[-1] if entries else None


def is_core_duo(repo: SeriesRepo, pairing: list[str]) -> bool:
    cast = sorted(c.character_id for c in repo.main_cast())
    return repo.series.narrator_is_lead and len(cast) == 2 and sorted(pairing) == cast


def cell_is_available(repo: SeriesRepo, cell: LedgerCell) -> tuple[bool, str]:
    ledger = repo.ledger

    for entry in ledger.entries:
        if entry.cell.key() == cell.key():
            return False, f"cell key {cell.key()!r} already used in {entry.episode_id}"

    previous = _preceding_entry(repo)
    if previous is not None:
        for axis in ("story_engine", *_ENUM_AXES):
            value, prior_value = getattr(cell, axis), getattr(previous.cell, axis)
            if value == prior_value:
                label = value.value if hasattr(value, "value") else value
                return False, (
                    f"{axis} {label!r} repeats the immediately preceding episode "
                    f"{previous.episode_id}"
                )

    cooldown = repo.series.dedupe.pairing_cooldown
    recent = ledger.entries[-cooldown:] if cooldown > 0 else []
    for entry in recent:
        if entry.cell.pairing == cell.pairing and not is_core_duo(repo, cell.pairing):
            return False, (
                f"pairing {cell.pairing} was used within the last {cooldown} episode(s), "
                f"in {entry.episode_id}"
            )

    if cell.cold_open_shape is not None:
        for entry in ledger.entries[-2:]:
            if entry.cell.cold_open_shape == cell.cold_open_shape:
                return False, (
                    f"cold_open_shape {cell.cold_open_shape!r} repeats one of the previous "
                    f"two episodes' openings, in {entry.episode_id}"
                )

    return True, ""


def _cell_score(usage: dict[str, dict[str, int]], cell: LedgerCell) -> int:
    total = sum(usage[axis].get(getattr(cell, axis), 0) for axis in _SCALAR_AXES)
    total += sum(usage[axis].get(getattr(cell, axis).value, 0) for axis in _ENUM_AXES)
    total += sum(usage["pairing"].get(member, 0) for member in cell.pairing)
    # Blocking consecutive repeats stops adjacent sameness; balancing usage is what stops the run
    # leaning on two of seven shapes for a decade.
    for axis in _NULLABLE_AXES:
        value = getattr(cell, axis)
        if value is not None:
            total += usage[axis].get(value, 0)
    return total


def rank_cells(repo: SeriesRepo, candidates: Iterable[LedgerCell]) -> list[tuple[LedgerCell, float]]:
    usage = axis_usage(repo)
    available = [c for c in candidates if cell_is_available(repo, c)[0]]
    scored = [(cell, float(_cell_score(usage, cell))) for cell in available]
    return sorted(scored, key=lambda pair: pair[1])


def _pairings(cast_ids: list[str]) -> list[tuple[str, ...]]:
    duos = list(itertools.combinations(cast_ids, 2))
    trios = list(itertools.combinations(cast_ids, 3))
    return duos + trios


def next_cell_suggestions(repo: SeriesRepo, n: int = 5) -> list[LedgerCell]:
    engines = load_story_engines(repo.root)
    rng = random.Random(_SHUFFLE_SEED)

    # A first-person lead remains a participant; main_cast already excludes narrator-only roles.
    cast_ids = sorted(c.character_id for c in repo.main_cast())
    pairings = _pairings(cast_ids)

    story_engines = list(engines.story_engines)
    shapes = list(engines.escalation_shapes)
    endings = list(engines.ending_types)
    facets = list(repo.series.theme_facets)
    locations = sorted(repo.locations)
    cold_opens = list(engines.axis_values("cold_open_shape"))

    axes = (story_engines, shapes, endings, facets, locations, pairings, cold_opens)
    if any(not axis for axis in axes):
        return []

    for pool in axes:
        rng.shuffle(pool)

    candidates: list[LedgerCell] = []
    # Sample across the product rather than taking its prefix, which freezes the early axes.
    size = math.prod(len(pool) for pool in axes)
    for index in rng.sample(range(size), min(size, _CANDIDATE_CAP)):
        values = []
        for pool in reversed(axes):
            index, offset = divmod(index, len(pool))
            values.append(pool[offset])
        engine, shape, ending, facet, location, pairing, cold_open = reversed(values)
        candidates.append(
            LedgerCell(
                story_engine=engine,
                escalation_shape=EscalationShape(shape),
                ending_type=EndingType(ending),
                theme_facet=facet,
                primary_location=location,
                pairing=list(pairing),
                cold_open_shape=cold_open,
            )
        )

    ranked = rank_cells(repo, candidates)
    return _diversify([cell for cell, _ in ranked], n)


def _axis_values(cell: LedgerCell) -> tuple[str, ...]:
    return (
        cell.story_engine,
        cell.escalation_shape.value,
        cell.ending_type.value,
        cell.theme_facet,
        cell.primary_location,
        ",".join(cell.pairing),
        cell.cold_open_shape or "",
    )


def _diversify(ranked: list[LedgerCell], n: int) -> list[LedgerCell]:
    """Pick `n` cells that differ from each other as widely as possible.

    Ranking alone is not enough early on: with an empty ledger every cell scores zero, so the
    top of the list is an arbitrary run of near-identical cells varying on one axis. A writer
    choosing between five suggestions needs five genuinely different options.
    """
    chosen: list[LedgerCell] = []
    axis_count = len(_axis_values(ranked[0])) if ranked else 0
    # Start strict and relax one axis at a time. A series with a small main cast has only one
    # or two viable pairings, so demanding wide separation on every axis would return nothing.
    for allowed_overlap in range(1, axis_count + 1):
        for candidate in ranked:
            if len(chosen) >= n:
                return chosen
            if candidate in chosen:
                continue
            values = _axis_values(candidate)
            overlap = max(
                (sum(a == b for a, b in zip(values, _axis_values(picked))) for picked in chosen),
                default=0,
            )
            if overlap <= allowed_overlap:
                chosen.append(candidate)
    return chosen[:n]


def append_to_ledger(repo: SeriesRepo, episode_id: str) -> UsageLedger:
    episode = repo.episode(episode_id)
    if episode.cell is None:
        raise ValueError(f"{episode_id} has no cell; nothing to record in the ledger")

    delta = repo.delta(episode_id)
    entry = LedgerEntry(
        episode_id=episode.episode_id,
        title=episode.title,
        logline=episode.logline,
        cell=episode.cell,
        motifs=delta.motifs_used if delta else [],
        gags=delta.gags_used if delta else [],
    )

    ledger = repo.ledger
    entries = [e for e in ledger.entries if e.episode_id != episode_id]
    entries.append(entry)
    new_ledger = UsageLedger(schema_version=ledger.schema_version, entries=entries)
    repo.save_ledger(new_ledger)
    return new_ledger
