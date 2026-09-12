"""Tests for `dramakit.validate.rules_structure`."""

from __future__ import annotations

from dramakit.framework import load_episode_beats, load_season_beats
from dramakit.io import write_yaml
from dramakit.loader import DELTA_FILE, EPISODE_META_FILE
from dramakit.schemas import (
    CastEntry,
    ChangeBudget,
    ChangeCategory,
    CharacterChange,
    ContinuityDelta,
    Episode,
    Line,
    LineKind,
    Performer,
    Scene,
    Script,
    SeasonArc,
    Severity,
    Stage,
    StoryDNA,
    Storyline,
    TimeOfDay,
)
from dramakit.validate import RuleContext
from dramakit.validate.rules_structure import (
    act_ids_valid,
    arc_density,
    beat_ids_valid,
    beats_complete,
    cast_resolves,
    change_budget,
    pillar_beats_scened,
    runtime_in_band,
    scene_count_in_band,
    stage_gate_approved,
    storyline_dna_complete,
    voice_budget,
)

# ------------------------------------------------------------------------- helpers


def make_storyline(letter="A", beats=None, cast=None, dna_overrides=None) -> Storyline:
    dna_fields = {"hero": "Mara", "goal": "close the case", "obstacle": "Vidal", "stakes": "the office"}
    dna_fields.update(dna_overrides or {})
    return Storyline(letter=letter, dna=StoryDNA(**dna_fields), cast=cast or ["char-mara"], beats=beats or {})


def make_episode(**overrides) -> Episode:
    defaults = dict(
        episode_id="S01E01",
        season=1,
        episode=1,
        stage=Stage.SLOTTED,
        cast=[CastEntry(character_id="char-mara"), CastEntry(character_id="char-nora")],
        locations=["loc-office"],
        storylines=[make_storyline()],
    )
    defaults.update(overrides)
    return Episode(**defaults)


def make_scene(number, location="loc-office", cast=None, act="act_one", beats=None, storyline="A", lines=None) -> Scene:
    return Scene(
        scene_number=number,
        location=location,
        cast=cast if cast is not None else ["char-mara"],
        time=TimeOfDay.DAY,
        act=act,
        beats=beats or [],
        storyline=storyline,
        lines=lines or [],
    )


def make_line(scene_number, index, kind, speaker=None, text="a b c", performer=None) -> Line:
    return Line(
        line_id=f"S{scene_number}L{index}",
        scene_number=scene_number,
        index=index,
        kind=kind,
        speaker=speaker,
        text=text,
        performer=performer,
    )


def make_ctx(repo, episode, script=None, season_arc=None) -> RuleContext:
    return RuleContext(
        repo=repo,
        episode=episode,
        script=script,
        episode_beats=load_episode_beats(repo.root),
        season_beats=load_season_beats(repo.root),
        season_arc=season_arc,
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


# --------------------------------------------------------------------- stage_gate_approved


def test_stage_gate_approved_pass_with_approval(repo):
    episode = make_episode(stage=Stage.BEATED, approvals=[{"stage": "premised", "by": "ed", "at": "2024-01-01"}])
    findings = list(stage_gate_approved(make_ctx(repo, episode)))
    assert findings == []


def test_stage_gate_approved_fail_missing_approval(repo):
    episode = make_episode(stage=Stage.BEATED)
    findings = list(stage_gate_approved(make_ctx(repo, episode)))
    assert len(findings) == 1
    assert findings[0].rule == "stage_gate_approved"
    assert findings[0].severity is Severity.ERROR


def test_stage_gate_approved_not_yet_gated(repo):
    # LOCKED is a later gate; not reaching it yet means it is not required.
    episode = make_episode(stage=Stage.SLOTTED)
    findings = list(stage_gate_approved(make_ctx(repo, episode)))
    assert findings == []


# ------------------------------------------------------------------------ beats_complete


def test_beats_complete_pass(repo):
    required = load_episode_beats(repo.root).required_ids()
    beats = {b: f"description of {b}" for b in required}
    episode = make_episode(stage=Stage.BEATED, storylines=[make_storyline(beats=beats)])
    findings = list(beats_complete(make_ctx(repo, episode)))
    assert findings == []


def test_beats_complete_fail_missing_required_beat(repo):
    required = load_episode_beats(repo.root).required_ids()
    beats = {b: f"description of {b}" for b in required[1:]}
    episode = make_episode(stage=Stage.BEATED, storylines=[make_storyline(beats=beats)])
    findings = list(beats_complete(make_ctx(repo, episode)))
    assert any(f.rule == "beats_complete" and f.severity is Severity.ERROR for f in findings)


def test_beats_complete_b_storyline_missing_pillar_is_warning(repo):
    required = load_episode_beats(repo.root).required_ids()
    pillar = load_episode_beats(repo.root).pillar_ids()
    a_beats = {b: "x" for b in required}
    b_beats = {b: "x" for b in pillar[1:]}
    episode = make_episode(
        stage=Stage.BEATED,
        storylines=[make_storyline(beats=a_beats), make_storyline(letter="B", beats=b_beats)],
    )
    findings = list(beats_complete(make_ctx(repo, episode)))
    assert any(f.rule == "beats_complete" and f.severity is Severity.WARNING for f in findings)
    assert all(f.severity is Severity.WARNING for f in findings)


def test_beats_complete_not_applicable_before_beated(repo):
    episode = make_episode(stage=Stage.PREMISED, storylines=[make_storyline(beats={})])
    assert list(beats_complete(make_ctx(repo, episode))) == []


# -------------------------------------------------------------------- pillar_beats_scened


def test_pillar_beats_scened_pass(repo):
    pillar = load_episode_beats(repo.root).pillar_ids()
    scenes = [make_scene(i + 1, beats=[beat_id]) for i, beat_id in enumerate(pillar)]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode(stage=Stage.OUTLINED)
    findings = list(pillar_beats_scened(make_ctx(repo, episode, script=script)))
    assert findings == []


def test_pillar_beats_scened_fail_missing_beat(repo):
    pillar = load_episode_beats(repo.root).pillar_ids()
    scenes = [make_scene(i + 1, beats=[beat_id]) for i, beat_id in enumerate(pillar[:-1])]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode(stage=Stage.OUTLINED)
    findings = list(pillar_beats_scened(make_ctx(repo, episode, script=script)))
    assert len(findings) == 1
    assert findings[0].rule == "pillar_beats_scened"
    assert findings[0].severity is Severity.ERROR
    assert pillar[-1] in findings[0].message


def test_pillar_beats_scened_not_applicable_without_script(repo):
    episode = make_episode(stage=Stage.OUTLINED)
    assert list(pillar_beats_scened(make_ctx(repo, episode, script=None))) == []


# ------------------------------------------------------------------------- act_ids_valid


def test_act_ids_valid_pass(repo):
    script = Script(episode_id="S01E01", scenes=[make_scene(1, act="cold_open"), make_scene(2, act="act_one")])
    episode = make_episode()
    findings = list(act_ids_valid(make_ctx(repo, episode, script=script)))
    assert findings == []


def test_act_ids_valid_fail_unknown_act(repo):
    script = Script(episode_id="S01E01", scenes=[make_scene(1, act="act_zero")])
    episode = make_episode()
    findings = list(act_ids_valid(make_ctx(repo, episode, script=script)))
    assert len(findings) == 1
    assert findings[0].rule == "act_ids_valid"
    assert findings[0].severity is Severity.ERROR
    assert findings[0].location == "scene 1"


# ------------------------------------------------------------------------ beat_ids_valid


def test_beat_ids_valid_pass(repo):
    valid = load_episode_beats(repo.root).beat_ids()
    script = Script(episode_id="S01E01", scenes=[make_scene(1, beats=[valid[0]])])
    episode = make_episode(storylines=[make_storyline(beats={valid[1]: "x"})])
    findings = list(beat_ids_valid(make_ctx(repo, episode, script=script)))
    assert findings == []


def test_beat_ids_valid_fail_unknown_scene_beat(repo):
    script = Script(episode_id="S01E01", scenes=[make_scene(1, beats=["not_a_real_beat"])])
    episode = make_episode()
    findings = list(beat_ids_valid(make_ctx(repo, episode, script=script)))
    assert any(f.rule == "beat_ids_valid" and "not_a_real_beat" in f.message for f in findings)


def test_beat_ids_valid_fail_unknown_storyline_beat(repo):
    episode = make_episode(storylines=[make_storyline(beats={"nonsense_beat": "x"})])
    findings = list(beat_ids_valid(make_ctx(repo, episode)))
    assert any(f.rule == "beat_ids_valid" and "nonsense_beat" in f.message for f in findings)


# -------------------------------------------------------------------- scene_count_in_band


def test_scene_count_in_band_pass(repo):
    scenes = [make_scene(i) for i in range(1, 13)]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode()
    findings = list(scene_count_in_band(make_ctx(repo, episode, script=script)))
    assert findings == []


def test_scene_count_in_band_fail_too_few(repo):
    scenes = [make_scene(i) for i in range(1, 4)]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode()
    findings = list(scene_count_in_band(make_ctx(repo, episode, script=script)))
    assert len(findings) == 1
    assert findings[0].rule == "scene_count_in_band"
    assert findings[0].severity is Severity.ERROR


# ------------------------------------------------------------------------ runtime_in_band


def test_runtime_in_band_yields_nothing_when_module_missing(repo, monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "dramakit.estimate":
            raise ImportError("simulated: dramakit.estimate not available yet")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    script = Script(episode_id="S01E01", scenes=[make_scene(1)])
    episode = make_episode()
    assert list(runtime_in_band(make_ctx(repo, episode, script=script))) == []


def test_runtime_in_band_fail_when_estimate_out_of_target(repo):
    # NARRATION-only lines at the default 150 wpm rate run far longer than the 25 min
    # target with a wall of thousands of words.
    lines = [make_line(1, 0, LineKind.NARRATION, text=" ".join(["word"] * 8000))]
    script = Script(episode_id="S01E01", scenes=[make_scene(1, lines=lines)])
    episode = make_episode()
    findings = list(runtime_in_band(make_ctx(repo, episode, script=script)))
    assert len(findings) == 1
    assert findings[0].rule == "runtime_in_band"
    assert findings[0].severity is Severity.ERROR


def test_runtime_in_band_pass_when_estimate_within_target(repo):
    # ~25 minutes of narration-only speech at 150 wpm is about 3750 words.
    lines = [make_line(1, 0, LineKind.NARRATION, text=" ".join(["word"] * 3750))]
    script = Script(episode_id="S01E01", scenes=[make_scene(1, lines=lines)])
    episode = make_episode()
    assert list(runtime_in_band(make_ctx(repo, episode, script=script))) == []


# ------------------------------------------------------------------ storyline_dna_complete


def test_storyline_dna_complete_pass(repo):
    episode = make_episode(storylines=[make_storyline()])
    assert list(storyline_dna_complete(make_ctx(repo, episode))) == []


def test_storyline_dna_complete_fail_blank_field(repo):
    episode = make_episode(storylines=[make_storyline(dna_overrides={"stakes": "  "})])
    findings = list(storyline_dna_complete(make_ctx(repo, episode)))
    assert len(findings) == 1
    assert findings[0].rule == "storyline_dna_complete"
    assert findings[0].severity is Severity.ERROR
    assert "stakes" in findings[0].message


# ------------------------------------------------------------------------- cast_resolves


def test_cast_resolves_pass(repo):
    episode = make_episode(
        cast=[CastEntry(character_id="char-mara"), CastEntry(character_id="char-nora")],
        locations=["loc-office"],
    )
    script = Script(
        episode_id="S01E01",
        scenes=[make_scene(1, location="loc-office", cast=["char-mara", "char-nora"])],
    )
    findings = list(cast_resolves(make_ctx(repo, episode, script=script)))
    assert findings == []


def test_cast_resolves_fail_unknown_character_and_location(repo):
    episode = make_episode(
        cast=[CastEntry(character_id="char-ghost")],
        locations=["loc-nowhere"],
    )
    script = Script(
        episode_id="S01E01",
        scenes=[make_scene(1, location="loc-nowhere", cast=["char-ghost"])],
    )
    findings = list(cast_resolves(make_ctx(repo, episode, script=script)))
    assert len(findings) >= 4
    assert all(f.rule == "cast_resolves" and f.severity is Severity.ERROR for f in findings)


# -------------------------------------------------------------------------- voice_budget


def test_voice_budget_pass(repo):
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", performer=Performer.HUMAN),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-nora", performer=Performer.AI),
    ]
    scenes = [make_scene(1, cast=["char-mara", "char-nora"], lines=lines)]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode()
    assert list(voice_budget(make_ctx(repo, episode, script=script))) == []


def test_voice_budget_fail_too_many_ai_voices(repo):
    lines = [
        make_line(1, i, LineKind.DIALOGUE, speaker=f"char-ai-{i}", performer=Performer.AI)
        for i in range(6)
    ]
    scenes = [make_scene(1, cast=[f"char-ai-{i}" for i in range(6)], lines=lines)]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode()
    findings = list(voice_budget(make_ctx(repo, episode, script=script)))
    assert any("synthesised voices" in f.message for f in findings)
    assert all(f.rule == "voice_budget" and f.severity is Severity.ERROR for f in findings)


def test_voice_budget_fail_too_many_speakers_in_scene(repo):
    lines = [
        make_line(1, i, LineKind.DIALOGUE, speaker=f"char-{i}", performer=Performer.AI)
        for i in range(5)
    ]
    scenes = [make_scene(1, cast=[f"char-{i}" for i in range(5)], lines=lines)]
    script = Script(episode_id="S01E01", scenes=scenes)
    episode = make_episode()
    findings = list(voice_budget(make_ctx(repo, episode, script=script)))
    assert any("distinct speakers" in f.message and f.location == "scene 1" for f in findings)


# ---------------------------------------------------------------------------- arc_density


def test_arc_density_pass_within_budget(repo):
    arc = SeasonArc(season=1, episode_count=4, arc_density=0.25)
    write_yaml(repo.season_arc_path(1), arc)
    for i in range(1, 5):
        arc_beats = ["catalyst"] if i <= 2 else []
        write_episode(
            repo,
            Episode(
                episode_id=f"S01E{i:02d}",
                season=1,
                episode=i,
                standalone=not bool(arc_beats),
                arc_beats=arc_beats,
            ),
        )
    findings = list(arc_density(make_series_ctx(repo)))
    assert findings == []


def test_arc_density_fail_over_budget(repo):
    arc = SeasonArc(season=1, episode_count=4, arc_density=0.25)
    write_yaml(repo.season_arc_path(1), arc)
    for i in range(1, 5):
        arc_beats = ["catalyst"] if i <= 3 else []
        write_episode(
            repo,
            Episode(
                episode_id=f"S01E{i:02d}",
                season=1,
                episode=i,
                standalone=not bool(arc_beats),
                arc_beats=arc_beats,
            ),
        )
    findings = list(arc_density(make_series_ctx(repo)))
    assert len(findings) == 1
    assert findings[0].rule == "arc_density"
    assert findings[0].severity is Severity.WARNING


def test_arc_density_not_applicable_within_single_episode(repo):
    episode = make_episode()
    assert list(arc_density(make_ctx(repo, episode))) == []


# --------------------------------------------------------------------------- change_budget


def test_change_budget_pass_within_default_budget(repo):
    write_episode(repo, Episode(episode_id="S01E01", season=1, episode=1))
    write_delta(
        repo,
        ContinuityDelta(
            episode_id="S01E01",
            character_changes=[CharacterChange(character_id="char-mara", change="quit smoking", permanent=True)],
        ),
    )
    findings = list(change_budget(make_series_ctx(repo)))
    assert findings == []


def test_change_budget_fail_exceeds_permanent_changes_and_recurring_cast(repo):
    write_episode(repo, Episode(episode_id="S01E01", season=1, episode=1))
    write_episode(repo, Episode(episode_id="S01E02", season=1, episode=2))
    write_delta(
        repo,
        ContinuityDelta(
            episode_id="S01E01",
            character_changes=[
                CharacterChange(character_id="char-mara", change="quit smoking", permanent=True),
                CharacterChange(character_id="char-nora", change="moved city", permanent=True),
            ],
            new_recurring_characters=["char-new1"],
        ),
    )
    write_delta(
        repo,
        ContinuityDelta(
            episode_id="S01E02",
            character_changes=[
                CharacterChange(character_id="char-vidal", change="left the force", permanent=True),
                CharacterChange(character_id="char-mara", change="new office", permanent=True),
            ],
            new_recurring_characters=["char-new2"],
        ),
    )
    findings = list(change_budget(make_series_ctx(repo)))
    assert len(findings) == 2
    assert all(f.rule == "change_budget" and f.severity is Severity.ERROR for f in findings)


def test_change_budget_not_applicable_within_single_episode(repo):
    episode = make_episode()
    assert list(change_budget(make_ctx(repo, episode))) == []


def test_change_budget_uses_season_arc_budget_when_present(repo):
    arc = SeasonArc(
        season=1,
        episode_count=4,
        change_budget=ChangeBudget(
            relationship_changes=0,
            status_changes=0,
            permanent_world_changes=0,
            character_deaths=0,
            new_recurring_characters=0,
        ),
    )
    write_yaml(repo.season_arc_path(1), arc)
    write_episode(repo, Episode(episode_id="S01E01", season=1, episode=1))
    write_delta(
        repo,
        ContinuityDelta(
            episode_id="S01E01",
            character_changes=[CharacterChange(character_id="char-mara", change="quit smoking", permanent=True)],
        ),
    )
    findings = list(change_budget(make_series_ctx(repo)))
    assert any(f.rule == "change_budget" and f.severity is Severity.ERROR for f in findings)


def test_change_budget_does_not_let_one_category_pay_for_another(repo):
    """A death must not pass because the relationship allowance was unspent."""
    arc = SeasonArc(
        season=1,
        episode_count=4,
        change_budget=ChangeBudget(
            relationship_changes=3,
            status_changes=3,
            permanent_world_changes=3,
            character_deaths=0,
            new_recurring_characters=0,
        ),
    )
    write_yaml(repo.season_arc_path(1), arc)
    write_episode(repo, Episode(episode_id="S01E01", season=1, episode=1))
    write_delta(
        repo,
        ContinuityDelta(
            episode_id="S01E01",
            character_changes=[
                CharacterChange(
                    character_id="char-vidal",
                    change="killed offscreen",
                    permanent=True,
                    category=ChangeCategory.DEATH,
                )
            ],
        ),
    )

    findings = list(change_budget(make_series_ctx(repo)))
    assert [f.severity for f in findings] == [Severity.ERROR]
    assert "death" in findings[0].message
