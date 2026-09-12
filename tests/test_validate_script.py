"""Tests for `dramakit.validate.rules_script`."""

from __future__ import annotations

from dramakit.framework import load_episode_beats, load_season_beats
from dramakit.io import write_yaml
from dramakit.schemas import (
    CastEntry,
    Episode,
    Line,
    LineKind,
    Performer,
    Pronunciation,
    Scene,
    Script,
    Severity,
    Stage,
    TimeOfDay,
)
from dramakit.validate import RuleContext
from dramakit.validate.rules_script import (
    banned_phrases,
    climax_not_narrated,
    interior_block_length,
    interior_share,
    interruption_budget,
    lead_present_or_reported,
    narration_block_length,
    narration_distribution,
    narration_share,
    narrator_only_narrates,
    pronunciation_coverage,
    register_discipline,
    scene_establishes_place,
    speaker_in_scene_cast,
)

# ------------------------------------------------------------------------- helpers


def make_episode(**overrides) -> Episode:
    defaults = dict(
        episode_id="S01E01",
        season=1,
        episode=1,
        stage=Stage.SLOTTED,
        cast=[CastEntry(character_id="char-mara"), CastEntry(character_id="char-nora")],
        locations=["loc-office"],
    )
    defaults.update(overrides)
    return Episode(**defaults)


def make_scene(number, location="loc-office", cast=None, act="act_one", beats=None, reported=False, lines=None) -> Scene:
    return Scene(
        scene_number=number,
        location=location,
        cast=cast if cast is not None else ["char-mara"],
        time=TimeOfDay.DAY,
        act=act,
        beats=beats or [],
        reported=reported,
        lines=lines or [],
    )


def make_line(scene_number, index, kind, speaker=None, text="a b c", performer=None, interrupted=False) -> Line:
    return Line(
        line_id=f"S{scene_number}L{index}",
        scene_number=scene_number,
        index=index,
        kind=kind,
        speaker=speaker,
        text=text,
        performer=performer,
        interrupted=interrupted,
    )


def make_ctx(repo, episode, script) -> RuleContext:
    return RuleContext(
        repo=repo,
        episode=episode,
        script=script,
        episode_beats=load_episode_beats(repo.root),
        season_beats=load_season_beats(repo.root),
        season_arc=None,
    )


def words(n: int) -> str:
    return " ".join(f"w{i}" for i in range(n))


# ----------------------------------------------------------------------- narration_share


def test_narration_share_pass(repo):
    # ~30% NARRATION share, inside the default 25-40% band.
    lines = [
        make_line(1, 0, LineKind.NARRATION, text=words(30)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(70)),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(narration_share(make_ctx(repo, episode, script))) == []


def test_narration_share_fail_too_low(repo):
    lines = [
        make_line(1, 0, LineKind.NARRATION, text=words(2)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(98)),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(narration_share(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "narration_share"
    assert findings[0].severity is Severity.ERROR


# ----------------------------------------------------------------------- interior_share


def test_interior_share_pass(repo):
    lines = [
        make_line(1, 0, LineKind.INTERIOR, speaker="char-mara", text=words(5)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(95)),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(interior_share(make_ctx(repo, episode, script))) == []


def test_interior_share_fail_too_high(repo):
    lines = [
        make_line(1, 0, LineKind.INTERIOR, speaker="char-mara", text=words(50)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(50)),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(interior_share(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "interior_share"
    assert findings[0].severity is Severity.ERROR


# ----------------------------------------------------------------- narration_block_length


def test_narration_block_length_pass(repo):
    lines = [make_line(1, 0, LineKind.NARRATION, text=words(120))]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(narration_block_length(make_ctx(repo, episode, script))) == []


def test_narration_block_length_fail(repo):
    lines = [make_line(1, 0, LineKind.NARRATION, text=words(121))]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(narration_block_length(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "narration_block_length"
    assert findings[0].severity is Severity.ERROR
    assert findings[0].location == "scene 1, line 0"


def test_narration_block_length_exempt_beat(repo):
    lines = [make_line(1, 0, LineKind.NARRATION, text=words(200))]
    scene = make_scene(1, lines=lines, beats=["dark_night_of_the_soul"])
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(narration_block_length(make_ctx(repo, episode, script))) == []


# ------------------------------------------------------------------ interior_block_length


def test_interior_block_length_pass(repo):
    lines = [make_line(1, 0, LineKind.INTERIOR, speaker="char-mara", text=words(25))]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(interior_block_length(make_ctx(repo, episode, script))) == []


def test_interior_block_length_fail(repo):
    lines = [make_line(1, 0, LineKind.INTERIOR, speaker="char-mara", text=words(26))]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(interior_block_length(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "interior_block_length"
    assert findings[0].severity is Severity.ERROR


# -------------------------------------------------------------------- scene_establishes_place


def test_scene_establishes_place_pass(repo):
    lines = [
        make_line(1, 0, LineKind.AMBIENCE, text=""),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara"),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(scene_establishes_place(make_ctx(repo, episode, script))) == []


def test_scene_establishes_place_fail(repo):
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara"),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara"),
        make_line(1, 2, LineKind.DIALOGUE, speaker="char-mara"),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(scene_establishes_place(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "scene_establishes_place"
    assert findings[0].severity is Severity.WARNING


# ---------------------------------------------------------------- lead_present_or_reported


def test_lead_present_or_reported_pass_lead_in_cast(repo):
    scene = make_scene(1, cast=["char-mara", "char-nora"])
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(lead_present_or_reported(make_ctx(repo, episode, script))) == []


def test_lead_present_or_reported_pass_reported(repo):
    scene = make_scene(1, cast=["char-nora"], reported=True)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(lead_present_or_reported(make_ctx(repo, episode, script))) == []


def test_lead_present_or_reported_fail(repo):
    scene = make_scene(1, cast=["char-nora"], reported=False)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(lead_present_or_reported(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "lead_present_or_reported"
    assert findings[0].severity is Severity.ERROR


# -------------------------------------------------------------------- climax_not_narrated


def test_climax_not_narrated_pass(repo):
    lines = [
        make_line(1, 0, LineKind.NARRATION, text=words(5)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(30)),
    ]
    scene = make_scene(1, lines=lines, beats=["finale"], cast=["char-mara"])
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(climax_not_narrated(make_ctx(repo, episode, script))) == []


def test_climax_not_narrated_fail_ends_on_narration(repo):
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text=words(30)),
        make_line(1, 1, LineKind.NARRATION, text=words(5)),
    ]
    scene = make_scene(1, lines=lines, beats=["finale"], cast=["char-mara"])
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(climax_not_narrated(make_ctx(repo, episode, script)))
    assert any(f.rule == "climax_not_narrated" and f.severity is Severity.ERROR for f in findings)


def test_climax_not_narrated_fail_narration_over_half(repo):
    lines = [
        make_line(1, 0, LineKind.NARRATION, text=words(60)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(40)),
    ]
    scene = make_scene(1, lines=lines, beats=["finale"], cast=["char-mara"])
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(climax_not_narrated(make_ctx(repo, episode, script)))
    assert any(f.rule == "climax_not_narrated" and f.severity is Severity.ERROR for f in findings)


# --------------------------------------------------------------------- interruption_budget


def test_interruption_budget_pass(repo):
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", performer=Performer.HUMAN, interrupted=True),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-nora", performer=Performer.AI),
    ]
    scene = make_scene(1, cast=["char-mara", "char-nora"], lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(interruption_budget(make_ctx(repo, episode, script))) == []


def test_interruption_budget_fail(repo):
    lines = []
    for i in range(10):
        performer = Performer.HUMAN if i % 2 == 0 else Performer.AI
        speaker = "char-mara" if i % 2 == 0 else "char-nora"
        lines.append(
            make_line(1, i, LineKind.DIALOGUE, speaker=speaker, performer=performer, interrupted=True)
        )
    scene = make_scene(1, cast=["char-mara", "char-nora"], lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(interruption_budget(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "interruption_budget"
    assert findings[0].severity is Severity.ERROR


# ------------------------------------------------------------------ pronunciation_coverage


def test_pronunciation_coverage_pass_known_pronunciation(repo):
    write_yaml(
        repo.bible_dir / "pronunciation.yaml",
        Pronunciation(entries={"Vaskarel": "vas-KAR-el"}),
    )
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="I have never heard of Vaskarel before."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(pronunciation_coverage(make_ctx(repo, episode, script))) == []


def test_pronunciation_coverage_pass_known_character_name(repo):
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="Ask Nora about the ledger."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(pronunciation_coverage(make_ctx(repo, episode, script))) == []


def test_pronunciation_coverage_fail_unknown_proper_noun(repo):
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="I have never heard of Vaskarel before."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(pronunciation_coverage(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "pronunciation_coverage"
    assert findings[0].severity is Severity.WARNING
    assert "Vaskarel" in findings[0].message


# ------------------------------------------------------------------------- banned_phrases


def test_banned_phrases_pass(repo):
    lines = [make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="a clean sentence")]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    repo.series.banned_phrases.append("at the end of the day")
    assert list(banned_phrases(make_ctx(repo, episode, script))) == []


def test_banned_phrases_fail(repo):
    repo.series.banned_phrases.append("at the end of the day")
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="At the end of the day, it's simple."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(banned_phrases(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "banned_phrases"
    assert findings[0].severity is Severity.ERROR


# --------------------------------------------------------------------- speaker_in_scene_cast


def test_speaker_in_scene_cast_pass(repo):
    lines = [make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara")]
    scene = make_scene(1, cast=["char-mara"], lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(speaker_in_scene_cast(make_ctx(repo, episode, script))) == []


def test_speaker_in_scene_cast_fail(repo):
    lines = [make_line(1, 0, LineKind.DIALOGUE, speaker="char-nora")]
    scene = make_scene(1, cast=["char-mara"], lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(speaker_in_scene_cast(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "speaker_in_scene_cast"
    assert findings[0].severity is Severity.ERROR


# -------------------------------------------------------------------- narrator_only_narrates


def test_narrator_only_narrates_pass(repo):
    lines = [
        make_line(1, 0, LineKind.NARRATION, speaker="char-archivist"),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara"),
    ]
    scene = make_scene(1, cast=["char-mara"], lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(narrator_only_narrates(make_ctx(repo, episode, script))) == []


def test_narrator_only_narrates_fail_narrator_speaks_dialogue(repo):
    lines = [make_line(1, 0, LineKind.DIALOGUE, speaker="char-archivist")]
    scene = make_scene(1, cast=["char-archivist"], lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(narrator_only_narrates(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "narrator_only_narrates"
    assert findings[0].severity is Severity.ERROR


def test_narrator_only_narrates_fail_lead_narrates(repo):
    lines = [make_line(1, 0, LineKind.NARRATION, speaker="char-mara")]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(narrator_only_narrates(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "narrator_only_narrates"
    assert findings[0].severity is Severity.ERROR


# ---------------------------------------------------------------- register_discipline


def test_register_discipline_pass(repo):
    repo.series.banned_register.append("okay")
    lines = [make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="a clean sentence")]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(register_discipline(make_ctx(repo, episode, script))) == []


def test_register_discipline_fail(repo):
    repo.series.banned_register.append("triggered")
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="That remark triggered him."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(register_discipline(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "register_discipline"
    assert findings[0].severity is Severity.WARNING
    assert "triggered" in findings[0].message


def test_register_discipline_word_boundary_does_not_fire_inside_longer_word(repo):
    # "okay" must not fire against "okayest" or similar substrings of another word.
    repo.series.banned_register.append("okay")
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="Nothing here is okayest by half."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(register_discipline(make_ctx(repo, episode, script))) == []


def test_register_discipline_case_insensitive(repo):
    repo.series.banned_register.append("triggered")
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="That remark TRIGGERED him."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(register_discipline(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "register_discipline"


def test_register_discipline_deduplicates_same_term_same_line(repo):
    repo.series.banned_register.append("okay")
    lines = [
        make_line(1, 0, LineKind.DIALOGUE, speaker="char-mara", text="Okay, okay, it's okay."),
    ]
    scene = make_scene(1, lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(register_discipline(make_ctx(repo, episode, script)))
    assert len(findings) == 1


# -------------------------------------------------------------- narration_distribution


def test_narration_distribution_pass_within_ceiling(repo):
    lines = [
        make_line(1, 0, LineKind.NARRATION, text=words(100)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(100)),
    ]
    scene = make_scene(1, act="act_one", lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(narration_distribution(make_ctx(repo, episode, script))) == []


def test_narration_distribution_ignores_short_cold_open(repo):
    # 100% NARRATION, but under the 150-word floor: a cold open is legitimately
    # narration-heavy and must not be flagged.
    lines = [make_line(1, 0, LineKind.NARRATION, text=words(100))]
    scene = make_scene(1, act="cold_open", lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    assert list(narration_distribution(make_ctx(repo, episode, script))) == []


def test_narration_distribution_fail_front_loaded_act(repo):
    lines = [
        make_line(1, 0, LineKind.NARRATION, text=words(130)),
        make_line(1, 1, LineKind.DIALOGUE, speaker="char-mara", text=words(70)),
    ]
    scene = make_scene(1, act="act_one", lines=lines)
    script = Script(episode_id="S01E01", scenes=[scene])
    episode = make_episode()
    findings = list(narration_distribution(make_ctx(repo, episode, script)))
    assert len(findings) == 1
    assert findings[0].rule == "narration_distribution"
    assert findings[0].severity is Severity.WARNING
    assert "act_one" in findings[0].message
