"""Tests for `dramakit.validate.rules_canon`."""

from __future__ import annotations

from dramakit.framework import load_episode_beats, load_season_beats
from dramakit.io import write_yaml
from dramakit.loader import DELTA_FILE, EPISODE_META_FILE
from dramakit.schemas import (
    ContinuityDelta,
    EndingType,
    EscalationShape,
    Episode,
    Fact,
    Invariant,
    InvariantFile,
    InvariantKind,
    LedgerCell,
    LedgerEntry,
    Severity,
    Stage,
    Thread,
    ThreadFile,
    ThreadScope,
    ThreadStatus,
    UsageLedger,
)
from dramakit.validate import RuleContext
from dramakit.validate.rules_canon import (
    delta_present_when_logged,
    episode_in_ledger,
    invariants_respected,
    ledger_cell_unique,
    ledger_cooldowns,
    standalone_uses_stable_canon,
    thread_close_targets,
    threads_resolve,
)

# ------------------------------------------------------------------------- helpers


def make_episode(**overrides) -> Episode:
    defaults = dict(episode_id="S01E01", season=1, episode=1, stage=Stage.SLOTTED)
    defaults.update(overrides)
    return Episode(**defaults)


def make_ctx(repo, episode) -> RuleContext:
    return RuleContext(
        repo=repo,
        episode=episode,
        script=None,
        episode_beats=load_episode_beats(repo.root),
        season_beats=load_season_beats(repo.root),
        season_arc=None,
    )


def make_series_ctx(repo) -> RuleContext:
    return RuleContext(
        repo=repo,
        episode=None,
        script=None,
        episode_beats=load_episode_beats(repo.root),
        season_beats=load_season_beats(repo.root),
        season_arc=None,
    )


def write_episode(repo, episode: Episode) -> None:
    write_yaml(repo.episode_file(episode.episode_id, EPISODE_META_FILE), episode)


def write_delta(repo, delta: ContinuityDelta) -> None:
    write_yaml(repo.episode_file(delta.episode_id, DELTA_FILE), delta)


def write_threads(repo, threads: list[Thread]) -> None:
    write_yaml(repo.canon_dir / "threads.yaml", ThreadFile(threads=threads))


def write_invariants(repo, invariants: list[Invariant]) -> None:
    write_yaml(repo.canon_dir / "invariants.yaml", InvariantFile(invariants=invariants))


def write_ledger(repo, entries: list[LedgerEntry]) -> None:
    write_yaml(repo.canon_dir / "ledger.usage.yaml", UsageLedger(entries=entries))


def make_cell(**overrides) -> LedgerCell:
    defaults = dict(
        story_engine="blank_of_the_week",
        pairing=["char-mara", "char-nora"],
        primary_location="loc-office",
        escalation_shape=EscalationShape.SNOWBALL,
        theme_facet="trust",
        ending_type=EndingType.WIN,
    )
    defaults.update(overrides)
    return LedgerCell(**defaults)


# ------------------------------------------------------------------ standalone_uses_stable_canon


def test_standalone_uses_stable_canon_pass(repo):
    episode = make_episode(standalone=True)
    write_delta(repo, ContinuityDelta(episode_id=episode.episode_id, reset_restored=True))
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert findings == []


def test_standalone_uses_stable_canon_fail_supersedes_fact(repo):
    episode = make_episode(standalone=True)
    write_delta(
        repo,
        ContinuityDelta(
            episode_id=episode.episode_id,
            facts_superseded=["fact-old-alliance"],
        ),
    )
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert any(f.rule == "standalone_uses_stable_canon" and f.severity is Severity.ERROR for f in findings)


def test_standalone_may_plant_an_arc_crumb(repo):
    """Seeding series material from a self-contained episode is the crumb, and it is allowed."""
    write_threads(repo, [Thread(thread_id="thread-mythos", title="The mythos", scope=ThreadScope.SERIES)])
    episode = make_episode(standalone=True, threads=["thread-mythos"])
    write_delta(
        repo,
        ContinuityDelta(
            episode_id=episode.episode_id,
            threads_opened=["thread-mythos"],
            reset_restored=True,
        ),
    )
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert findings == []


def test_standalone_may_not_advance_a_series_thread(repo):
    """Picking a thread up requires the listener to have heard an earlier episode."""
    write_threads(repo, [Thread(thread_id="thread-mythos", title="The mythos", scope=ThreadScope.SERIES)])
    episode = make_episode(standalone=True, threads=["thread-mythos"])
    write_delta(
        repo,
        ContinuityDelta(
            episode_id=episode.episode_id,
            threads_advanced=["thread-mythos"],
            reset_restored=True,
        ),
    )
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert any(f.severity is Severity.ERROR and "advances" in f.message for f in findings)


def test_standalone_may_not_close_a_series_thread(repo):
    write_threads(repo, [Thread(thread_id="thread-mythos", title="The mythos", scope=ThreadScope.SERIES)])
    episode = make_episode(standalone=True, threads=["thread-mythos"])
    write_delta(
        repo,
        ContinuityDelta(
            episode_id=episode.episode_id,
            threads_closed=["thread-mythos"],
            reset_restored=True,
        ),
    )
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert any(f.severity is Severity.ERROR and "closes" in f.message for f in findings)


def test_crumb_budget_is_capped(repo):
    write_threads(
        repo,
        [
            Thread(thread_id=f"thread-{i}", title=f"Thread {i}", scope=ThreadScope.SERIES)
            for i in range(4)
        ],
    )
    episode = make_episode(standalone=True)
    write_delta(
        repo,
        ContinuityDelta(
            episode_id=episode.episode_id,
            threads_opened=[f"thread-{i}" for i in range(4)],
            reset_restored=True,
        ),
    )
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert any(f.severity is Severity.ERROR and "crumbs" in f.message for f in findings)


def test_standalone_uses_stable_canon_fail_reset_not_restored(repo):
    episode = make_episode(standalone=True)
    write_delta(repo, ContinuityDelta(episode_id=episode.episode_id, reset_restored=False))
    findings = list(standalone_uses_stable_canon(make_ctx(repo, episode)))
    assert any(f.rule == "standalone_uses_stable_canon" and f.severity is Severity.ERROR for f in findings)


def test_standalone_uses_stable_canon_not_applicable_when_arc_episode(repo):
    episode = make_episode(standalone=False, arc_beats=["catalyst"])
    write_delta(repo, ContinuityDelta(episode_id=episode.episode_id, reset_restored=False))
    assert list(standalone_uses_stable_canon(make_ctx(repo, episode))) == []


# ------------------------------------------------------------------- delta_present_when_logged


def test_delta_present_when_logged_pass(repo):
    episode = make_episode(stage=Stage.LOGGED)
    write_delta(repo, ContinuityDelta(episode_id=episode.episode_id))
    assert list(delta_present_when_logged(make_ctx(repo, episode))) == []


def test_delta_present_when_logged_fail_missing_delta(repo):
    episode = make_episode(stage=Stage.LOGGED)
    findings = list(delta_present_when_logged(make_ctx(repo, episode)))
    assert len(findings) == 1
    assert findings[0].rule == "delta_present_when_logged"
    assert findings[0].severity is Severity.ERROR


def test_delta_present_when_logged_not_applicable_before_logged(repo):
    episode = make_episode(stage=Stage.DRAFTED)
    assert list(delta_present_when_logged(make_ctx(repo, episode))) == []


# ----------------------------------------------------------------------- invariants_respected


def test_invariants_respected_pass_no_tripwire_hit(repo):
    write_invariants(
        repo,
        [Invariant(invariant_id="inv-1", rule="Never travel in time", kind=InvariantKind.NEVER, tripwires=["time travel"])],
    )
    episode = make_episode()
    write_delta(
        repo,
        ContinuityDelta(episode_id=episode.episode_id, facts_added=[Fact(fact_id="f1", statement="Mara closes the office early.", established_in="S01E01")]),
    )
    assert list(invariants_respected(make_ctx(repo, episode))) == []


def test_invariants_respected_fail_never(repo):
    write_invariants(
        repo,
        [Invariant(invariant_id="inv-1", rule="Never travel in time", kind=InvariantKind.NEVER, severity=Severity.ERROR, tripwires=["time travel"])],
    )
    episode = make_episode()
    write_delta(
        repo,
        ContinuityDelta(episode_id=episode.episode_id, facts_added=[Fact(fact_id="f1", statement="The case involved TIME TRAVEL.", established_in="S01E01")]),
    )
    findings = list(invariants_respected(make_ctx(repo, episode)))
    assert len(findings) == 1
    assert findings[0].rule == "invariants_respected"
    assert findings[0].severity is Severity.ERROR
    assert "inv-1" in findings[0].message


def test_invariants_respected_not_before_triggers_early(repo):
    write_invariants(
        repo,
        [
            Invariant(
                invariant_id="inv-2",
                rule="No character deaths before season 3",
                kind=InvariantKind.NOT_BEFORE,
                until_season=3,
                severity=Severity.WARNING,
                tripwires=["character death"],
            )
        ],
    )
    episode = make_episode(season=1)
    write_delta(
        repo,
        ContinuityDelta(episode_id=episode.episode_id, facts_added=[Fact(fact_id="f1", statement="A character death shakes the office.", established_in="S01E01")]),
    )
    findings = list(invariants_respected(make_ctx(repo, episode)))
    assert len(findings) == 1
    assert findings[0].severity is Severity.WARNING


def test_invariants_respected_not_before_allowed_after_season(repo):
    write_invariants(
        repo,
        [
            Invariant(
                invariant_id="inv-2",
                rule="No character deaths before season 3",
                kind=InvariantKind.NOT_BEFORE,
                until_season=3,
                tripwires=["character death"],
            )
        ],
    )
    episode = make_episode(episode_id="S05E01", season=5, episode=1)
    write_delta(
        repo,
        ContinuityDelta(episode_id=episode.episode_id, facts_added=[Fact(fact_id="f1", statement="A character death shakes the office.", established_in="S05E01")]),
    )
    assert list(invariants_respected(make_ctx(repo, episode))) == []


# --------------------------------------------------------------------------- threads_resolve


def test_threads_resolve_pass(repo):
    write_threads(repo, [Thread(thread_id="thread-x", title="X", scope=ThreadScope.EPISODE)])
    episode = make_episode(threads=["thread-x"])
    write_delta(repo, ContinuityDelta(episode_id=episode.episode_id, threads_opened=["thread-x"]))
    assert list(threads_resolve(make_ctx(repo, episode))) == []


def test_threads_resolve_fail_unknown_episode_thread(repo):
    episode = make_episode(threads=["thread-ghost"])
    findings = list(threads_resolve(make_ctx(repo, episode)))
    assert any(f.rule == "threads_resolve" and "thread-ghost" in f.message for f in findings)


def test_threads_resolve_fail_unknown_delta_thread(repo):
    episode = make_episode()
    write_delta(repo, ContinuityDelta(episode_id=episode.episode_id, threads_advanced=["thread-ghost"]))
    findings = list(threads_resolve(make_ctx(repo, episode)))
    assert any(f.rule == "threads_resolve" and "thread-ghost" in f.message for f in findings)


# ----------------------------------------------------------------------- thread_close_targets


def test_thread_close_targets_pass_target_in_future(repo):
    write_episode(repo, make_episode(episode_id="S01E01", season=1, episode=1))
    write_threads(
        repo,
        [Thread(thread_id="thread-x", title="X", scope=ThreadScope.SEASON, target_close="S01E09")],
    )
    findings = list(thread_close_targets(make_series_ctx(repo)))
    assert findings == []


def test_thread_close_targets_fail_target_passed(repo):
    write_episode(repo, make_episode(episode_id="S01E01", season=1, episode=1))
    write_episode(repo, make_episode(episode_id="S01E02", season=1, episode=2))
    write_threads(
        repo,
        [Thread(thread_id="thread-x", title="X", scope=ThreadScope.SEASON, target_close="S01E01")],
    )
    findings = list(thread_close_targets(make_series_ctx(repo)))
    assert len(findings) == 1
    assert findings[0].rule == "thread_close_targets"
    assert findings[0].severity is Severity.WARNING


def test_thread_close_targets_not_applicable_when_closed(repo):
    write_episode(repo, make_episode(episode_id="S01E01", season=1, episode=1))
    write_threads(
        repo,
        [
            Thread(
                thread_id="thread-x",
                title="X",
                scope=ThreadScope.SEASON,
                target_close="S01E01",
                status=ThreadStatus.CLOSED,
            )
        ],
    )
    assert list(thread_close_targets(make_series_ctx(repo))) == []


# ------------------------------------------------------------------------- ledger_cell_unique


def test_ledger_cell_unique_pass(repo):
    write_episode(repo, make_episode(episode_id="S01E01", season=1, episode=1, cell=make_cell(ending_type=EndingType.WIN)))
    write_episode(repo, make_episode(episode_id="S01E02", season=1, episode=2, cell=make_cell(ending_type=EndingType.LOSE)))
    assert list(ledger_cell_unique(make_series_ctx(repo))) == []


def test_ledger_cell_unique_fail_duplicate(repo):
    write_episode(repo, make_episode(episode_id="S01E01", season=1, episode=1, cell=make_cell()))
    write_episode(repo, make_episode(episode_id="S01E02", season=1, episode=2, cell=make_cell()))
    findings = list(ledger_cell_unique(make_series_ctx(repo)))
    assert len(findings) == 1
    assert findings[0].rule == "ledger_cell_unique"
    assert findings[0].severity is Severity.ERROR
    assert "S01E01" in findings[0].message and "S01E02" in findings[0].message


# --------------------------------------------------------------------------- ledger_cooldowns


def test_ledger_cooldowns_pass_varied(repo):
    write_episode(
        repo,
        make_episode(
            episode_id="S01E01", season=1, episode=1,
            cell=make_cell(story_engine="blank_of_the_week", pairing=["char-mara", "char-nora"], ending_type=EndingType.WIN),
        ),
    )
    write_episode(
        repo,
        make_episode(
            episode_id="S01E02", season=1, episode=2,
            cell=make_cell(
                story_engine="person_with_a_plan",
                pairing=["char-mara", "char-vidal"],
                escalation_shape=EscalationShape.SPIRAL,
                ending_type=EndingType.LOSE,
            ),
        ),
    )
    assert list(ledger_cooldowns(make_series_ctx(repo))) == []


def test_ledger_cooldowns_fail_repeats_and_pairing(repo):
    write_episode(
        repo,
        make_episode(
            episode_id="S01E01", season=1, episode=1,
            cell=make_cell(story_engine="blank_of_the_week", pairing=["char-mara", "char-nora"], ending_type=EndingType.WIN),
        ),
    )
    write_episode(
        repo,
        make_episode(
            episode_id="S01E02", season=1, episode=2,
            cell=make_cell(story_engine="blank_of_the_week", pairing=["char-mara", "char-nora"], ending_type=EndingType.WIN),
        ),
    )
    findings = list(ledger_cooldowns(make_series_ctx(repo)))
    assert findings
    assert all(f.rule == "ledger_cooldowns" and f.severity is Severity.WARNING for f in findings)
    # story_engine repeat, ending_type repeat, and pairing reuse.
    assert len(findings) >= 2


# --------------------------------------------------------------------------- episode_in_ledger


def test_episode_in_ledger_pass(repo):
    episode = make_episode(stage=Stage.LOGGED)
    write_ledger(repo, [LedgerEntry(episode_id=episode.episode_id, cell=make_cell())])
    assert list(episode_in_ledger(make_ctx(repo, episode))) == []


def test_episode_in_ledger_fail(repo):
    episode = make_episode(stage=Stage.LOGGED)
    findings = list(episode_in_ledger(make_ctx(repo, episode)))
    assert len(findings) == 1
    assert findings[0].rule == "episode_in_ledger"
    assert findings[0].severity is Severity.ERROR


def test_episode_in_ledger_not_applicable_before_logged(repo):
    episode = make_episode(stage=Stage.DRAFTED)
    assert list(episode_in_ledger(make_ctx(repo, episode))) == []
