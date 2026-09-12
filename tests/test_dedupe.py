"""Tests for dramakit.dedupe."""

from __future__ import annotations

from dramakit.dedupe import (
    _cell_score,
    append_to_ledger,
    axis_usage,
    cell_is_available,
    logline_conflicts,
    next_cell_suggestions,
    rank_cells,
    trigram_similarity,
    trigrams,
)
from dramakit.io import write_yaml
from dramakit.loader import DELTA_FILE
from dramakit.schemas import (
    CastEntry,
    Character,
    ContinuityDelta,
    EndingType,
    EscalationShape,
    Episode,
    LedgerCell,
    LedgerEntry,
    Performer,
    Speech,
    UsageLedger,
)


def _cell(
    engine: str = "the_scheme",
    pairing: list[str] | None = None,
    location: str = "loc-office",
    shape: EscalationShape = EscalationShape.SNOWBALL,
    facet: str = "trust",
    ending: EndingType = EndingType.WASH,
    cold_open_shape: str | None = None,
) -> LedgerCell:
    return LedgerCell(
        story_engine=engine,
        pairing=pairing if pairing is not None else ["char-mara", "char-nora"],
        primary_location=location,
        escalation_shape=shape,
        theme_facet=facet,
        ending_type=ending,
        cold_open_shape=cold_open_shape,
    )


def _make_episode(repo, episode_id: str, **overrides) -> Episode:
    from dramakit.schemas import parse_episode_id

    season, number = parse_episode_id(episode_id)
    defaults = dict(
        episode_id=episode_id,
        season=season,
        episode=number,
        title=f"Episode {episode_id}",
        logline="A logline.",
        cast=[CastEntry(character_id="char-mara", performer=Performer.HUMAN)],
        locations=["loc-office"],
    )
    defaults.update(overrides)
    episode = Episode(**defaults)
    repo.save_episode(episode)
    return episode


# --------------------------------------------------------------------------- trigrams


def test_trigrams_of_short_and_empty_strings():
    assert trigrams("") == set()
    assert trigrams("ab") == {"ab"}
    assert trigrams("cat") == {"cat"}


def test_trigrams_are_case_and_punctuation_insensitive():
    assert trigrams("Cat!") == trigrams("cat")


def test_trigram_similarity_symmetry():
    a = "The archivist recounts a debt that came due at the worst hour."
    b = "A debt comes due at the worst hour, and the archivist recounts it."
    assert trigram_similarity(a, b) == trigram_similarity(b, a)


def test_trigram_similarity_known_values():
    assert trigram_similarity("hello world", "hello world") == 1.0
    assert trigram_similarity("aaa", "zzz") == 0.0
    assert trigram_similarity("", "") == 1.0
    assert trigram_similarity("something", "") == 0.0


# --------------------------------------------------------------------- logline_conflicts


def test_logline_conflicts_finds_similar_and_ignores_dissimilar(repo):
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(
                episode_id="S01E01",
                logline="Mara owes Nora a favour and it comes due at midnight.",
                cell=_cell(),
            ),
            LedgerEntry(
                episode_id="S01E02",
                logline="Vidal opens a bakery on the wrong side of town.",
                cell=_cell(engine="the_wager"),
            ),
        ]
    )
    conflicts = logline_conflicts(
        repo, "Mara owes Nora a favour, and it comes due at midnight.", threshold=0.5
    )
    assert [eid for eid, _ in conflicts] == ["S01E01"]
    assert conflicts[0][1] >= 0.5


def test_logline_conflicts_sorted_descending_and_uses_series_default(repo):
    repo.series.dedupe.logline_similarity_threshold = 0.1
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(episode_id="S01E01", logline="Mara loses her keys in the rain.", cell=_cell()),
            LedgerEntry(episode_id="S01E02", logline="Mara loses her keys during a storm.", cell=_cell()),
        ]
    )
    conflicts = logline_conflicts(repo, "Mara loses her keys in a storm.")
    assert len(conflicts) == 2
    assert conflicts[0][1] >= conflicts[1][1]


# -------------------------------------------------------------------------- axis_usage


def test_axis_usage_counts_per_axis(repo):
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(episode_id="S01E01", cell=_cell(engine="the_scheme", pairing=["char-mara", "char-nora"])),
            LedgerEntry(episode_id="S01E02", cell=_cell(engine="the_scheme", pairing=["char-mara", "char-vidal"])),
        ]
    )
    usage = axis_usage(repo)
    assert usage["story_engine"]["the_scheme"] == 2
    assert usage["pairing"]["char-mara"] == 2
    assert usage["pairing"]["char-nora"] == 1
    assert usage["pairing"]["char-vidal"] == 1


# -------------------------------------------------------------------- cell_is_available


def test_cell_is_available_rejects_repeated_key(repo):
    used = _cell()
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=used)])
    ok, reason = cell_is_available(repo, _cell())
    assert ok is False
    assert "S01E01" in reason
    assert "cell key" in reason


def test_cell_is_available_rejects_repeated_engine_of_preceding_episode(repo):
    previous = _cell(engine="the_scheme", pairing=["char-mara", "char-vidal"], ending=EndingType.WIN)
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=previous)])
    candidate = _cell(engine="the_scheme", pairing=["char-mara", "char-nora"], ending=EndingType.LOSE)
    ok, reason = cell_is_available(repo, candidate)
    assert ok is False
    assert "story_engine" in reason
    assert "S01E01" in reason


def test_cell_is_available_rejects_repeated_escalation_shape(repo):
    previous = _cell(engine="rivalry", shape=EscalationShape.BOOMERANG, pairing=["char-mara", "char-vidal"])
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=previous)])
    candidate = _cell(
        engine="the_wager", shape=EscalationShape.BOOMERANG, pairing=["char-mara", "char-nora"], ending=EndingType.LOSE
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is False
    assert "escalation_shape" in reason


def test_cell_is_available_rejects_repeated_ending_type(repo):
    previous = _cell(engine="rivalry", ending=EndingType.PYRRHIC, pairing=["char-mara", "char-vidal"])
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=previous)])
    candidate = _cell(
        engine="the_wager",
        shape=EscalationShape.DOMINOES,
        pairing=["char-mara", "char-nora"],
        ending=EndingType.PYRRHIC,
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is False
    assert "ending_type" in reason


def test_cell_is_available_rejects_pairing_within_cooldown(repo):
    repo.series.dedupe.pairing_cooldown = 2
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(
                episode_id="S01E01",
                cell=_cell(engine="rivalry", pairing=["char-mara", "char-nora"], ending=EndingType.WIN),
            ),
            LedgerEntry(
                episode_id="S01E02",
                cell=_cell(engine="the_wager", pairing=["char-mara", "char-vidal"], ending=EndingType.LOSE),
            ),
        ]
    )
    candidate = _cell(
        engine="the_hunt", pairing=["char-mara", "char-nora"], ending=EndingType.WASH, shape=EscalationShape.SPIRAL
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is False
    assert "pairing" in reason
    assert "S01E01" in reason


def test_cell_is_available_accepts_a_clean_cell(repo):
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(
                episode_id="S01E01",
                cell=_cell(engine="rivalry", pairing=["char-mara", "char-vidal"], ending=EndingType.WIN),
            )
        ]
    )
    candidate = _cell(
        engine="the_hunt", pairing=["char-mara", "char-nora"], ending=EndingType.WASH, shape=EscalationShape.SPIRAL
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is True
    assert reason == ""


def test_cell_is_available_rejects_cold_open_shape_repeating_previous_episode(repo):
    previous = _cell(
        engine="rivalry",
        pairing=["char-mara", "char-vidal"],
        ending=EndingType.WIN,
        cold_open_shape="client_arrives",
    )
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=previous)])
    candidate = _cell(
        engine="the_hunt",
        pairing=["char-mara", "char-nora"],
        ending=EndingType.WASH,
        shape=EscalationShape.SPIRAL,
        cold_open_shape="client_arrives",
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is False
    assert "cold_open_shape" in reason
    assert "S01E01" in reason


def test_cell_is_available_rejects_cold_open_shape_repeating_two_episodes_back(repo):
    older = _cell(
        engine="rivalry",
        pairing=["char-mara", "char-vidal"],
        ending=EndingType.WIN,
        cold_open_shape="sound_only",
    )
    previous = _cell(
        engine="the_wager",
        pairing=["char-nora", "char-vidal"],
        ending=EndingType.LOSE,
        shape=EscalationShape.BOOMERANG,
        cold_open_shape="aftermath",
    )
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(episode_id="S01E01", cell=older),
            LedgerEntry(episode_id="S01E02", cell=previous),
        ]
    )
    candidate = _cell(
        engine="the_hunt",
        pairing=["char-mara", "char-nora"],
        ending=EndingType.WASH,
        shape=EscalationShape.SPIRAL,
        cold_open_shape="sound_only",
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is False
    assert "cold_open_shape" in reason
    assert "S01E01" in reason


def test_cell_is_available_accepts_different_cold_open_shape(repo):
    previous = _cell(
        engine="rivalry",
        pairing=["char-mara", "char-vidal"],
        ending=EndingType.WIN,
        cold_open_shape="client_arrives",
    )
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=previous)])
    candidate = _cell(
        engine="the_hunt",
        pairing=["char-mara", "char-nora"],
        ending=EndingType.WASH,
        shape=EscalationShape.SPIRAL,
        cold_open_shape="wrong_detail",
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is True
    assert reason == ""


def test_cell_is_available_unaffected_by_none_cold_open_shape(repo):
    previous = _cell(
        engine="rivalry",
        pairing=["char-mara", "char-vidal"],
        ending=EndingType.WIN,
        cold_open_shape="client_arrives",
    )
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=previous)])
    candidate = _cell(
        engine="the_hunt",
        pairing=["char-mara", "char-nora"],
        ending=EndingType.WASH,
        shape=EscalationShape.SPIRAL,
        cold_open_shape=None,
    )
    ok, reason = cell_is_available(repo, candidate)
    assert ok is True
    assert reason == ""


def test_ledger_cell_key_unaffected_by_cold_open_shape():
    a = _cell(cold_open_shape="client_arrives")
    b = _cell(cold_open_shape="aftermath")
    assert a.key() == b.key()


# ------------------------------------------------------------------------- rank_cells


def test_rank_cells_prefers_least_used_axis_values(repo):
    # Two prior episodes make loc-office and the "trust" facet heavily used; the
    # preceding episode (S01E02) also fixes what a candidate must NOT repeat.
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(
                episode_id="S01E01",
                cell=_cell(
                    engine="rivalry",
                    pairing=["char-mara", "char-nora"],
                    location="loc-office",
                    shape=EscalationShape.SNOWBALL,
                    facet="trust",
                    ending=EndingType.WIN,
                ),
            ),
            LedgerEntry(
                episode_id="S01E02",
                cell=_cell(
                    engine="the_wager",
                    pairing=["char-mara", "char-vidal"],
                    location="loc-office",
                    shape=EscalationShape.BOOMERANG,
                    facet="trust",
                    ending=EndingType.LOSE,
                ),
            ),
        ]
    )
    heavily_used = _cell(
        engine="the_hunt",
        pairing=["char-nora", "char-vidal"],
        location="loc-office",
        shape=EscalationShape.SPIRAL,
        facet="trust",
        ending=EndingType.WASH,
    )
    unused = _cell(
        engine="mistaken_identity",
        pairing=["char-nora", "char-vidal"],
        location="loc-tenements",
        shape=EscalationShape.SPIRAL,
        facet="debt",
        ending=EndingType.WASH,
    )
    ranked = rank_cells(repo, [heavily_used, unused])
    assert [cell.story_engine for cell, _ in ranked] == ["mistaken_identity", "the_hunt"]


def test_rank_cells_filters_unavailable(repo):
    used = _cell()
    repo.ledger = UsageLedger(entries=[LedgerEntry(episode_id="S01E01", cell=used)])
    ranked = rank_cells(repo, [used])
    assert ranked == []


# ---------------------------------------------------------------- next_cell_suggestions


def _widen_cast_and_facets(repo) -> None:
    repo.series.theme_facets = ["trust", "debt", "control"]
    characters = repo.characters
    characters["char-priya"] = Character(
        character_id="char-priya",
        name="Priya",
        role="main",
        performer=Performer.AI,
        voice={"provider": "elevenlabs", "voice_id": "voice-priya"},
        speech=Speech(never_says=["sorry"]),
    )


def test_next_cell_suggestions_is_deterministic(repo):
    _widen_cast_and_facets(repo)
    first = next_cell_suggestions(repo, n=5)
    second = next_cell_suggestions(repo, n=5)
    assert [c.model_dump() for c in first] == [c.model_dump() for c in second]
    assert len(first) == 5


def test_next_cell_suggestions_empty_without_enough_axes(repo):
    # theme_facets defaults to empty on the shared fixture's series.
    assert next_cell_suggestions(repo) == []


def test_next_cell_suggestions_avoids_used_cells(repo):
    _widen_cast_and_facets(repo)
    suggestions = next_cell_suggestions(repo, n=5)
    used_keys = repo.ledger.used_cell_keys()
    assert all(cell.key() not in used_keys for cell in suggestions)


# ------------------------------------------------------------------------ append_to_ledger


def test_append_to_ledger_requires_a_cell(repo):
    _make_episode(repo, "S01E01", cell=None)
    try:
        append_to_ledger(repo, "S01E01")
    except ValueError as exc:
        assert "S01E01" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_append_to_ledger_appends_and_replaces(repo):
    episode = _make_episode(repo, "S01E01", cell=_cell().model_dump(), logline="First cut.")
    write_yaml(
        repo.episode_file("S01E01", DELTA_FILE),
        ContinuityDelta(episode_id="S01E01", motifs_used=["the ledger"], gags_used=["the radiator"]),
    )

    ledger = append_to_ledger(repo, "S01E01")
    assert len(ledger.entries) == 1
    assert ledger.entries[0].logline == "First cut."
    assert ledger.entries[0].motifs == ["the ledger"]

    updated = episode.model_copy(update={"logline": "Second cut."})
    repo.save_episode(updated)
    ledger_again = append_to_ledger(repo, "S01E01")
    assert len(ledger_again.entries) == 1
    assert ledger_again.entries[0].logline == "Second cut."

    # Persisted, not just cached in memory.
    from dramakit.io import load_model

    on_disk = load_model(repo.canon_dir / "ledger.usage.yaml", UsageLedger)
    assert len(on_disk.entries) == 1
    assert on_disk.entries[0].logline == "Second cut."


# ---------------------------------------------------------------- suggestion diversity


def test_suggestions_are_distinct_from_each_other(repo):
    """With an empty ledger every cell ties on usage, so ranking cannot order them.

    The suggestions still have to differ: a writer choosing between five options needs five
    real options, not one cell varied on a single axis.
    """
    repo.series.theme_facets = ["being owed", "being protected", "being useful"]
    suggestions = next_cell_suggestions(repo, 4)

    assert len(suggestions) == 4
    signatures = {
        (
            cell.story_engine,
            cell.escalation_shape,
            cell.ending_type,
            cell.theme_facet,
            cell.primary_location,
        )
        for cell in suggestions
    }
    assert len(signatures) == 4


def test_suggestions_are_deterministic(repo):
    repo.series.theme_facets = ["being owed", "being protected"]
    assert next_cell_suggestions(repo, 3) == next_cell_suggestions(repo, 3)


def test_cold_open_shape_usage_is_balanced_not_merely_deduplicated(repo):
    """Blocking consecutive repeats is not the same as balancing across a long run.

    With seven shapes and a two-episode cooldown, a generator can still lean on two of them
    for a decade. Ranking has to prefer the under-used ones.
    """
    skew = ["client_arrives"] * 8 + ["crime_in_progress"] * 7 + ["aftermath"]
    repo.ledger = UsageLedger(
        entries=[
            LedgerEntry(
                episode_id=f"S01E{i + 1:02d}",
                cell=_cell(cold_open_shape=shape),
            )
            for i, shape in enumerate(skew)
        ]
    )
    usage = axis_usage(repo)

    assert usage["cold_open_shape"] == {
        "client_arrives": 8,
        "crime_in_progress": 7,
        "aftermath": 1,
    }

    unused = _cell_score(usage, _cell(cold_open_shape="sound_only"))
    once = _cell_score(usage, _cell(cold_open_shape="aftermath"))
    heavy = _cell_score(usage, _cell(cold_open_shape="client_arrives"))
    assert unused < once < heavy


def test_unset_cold_open_shape_is_neutral_in_scoring(repo):
    """A cell with no shape must be neither penalised nor rewarded for the omission."""
    repo.ledger = UsageLedger(
        entries=[LedgerEntry(episode_id="S01E01", cell=_cell(cold_open_shape="client_arrives"))]
    )
    usage = axis_usage(repo)

    assert _cell_score(usage, _cell(cold_open_shape=None)) == _cell_score(
        usage, _cell(cold_open_shape="never_used_shape")
    )
