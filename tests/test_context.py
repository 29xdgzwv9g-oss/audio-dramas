"""Tests for dramakit.context."""

from __future__ import annotations

import sys
import types

import pytest

from dramakit.context import STAGES, Section, build_pack
from dramakit.io import write_yaml
from dramakit.loader import DELTA_FILE
from dramakit.schemas import (
    CastEntry,
    CharacterRole,
    ContinuityDelta,
    Episode,
    Fact,
    Line,
    LineKind,
    Performer,
    Scene,
    Script,
    Stage,
    Approval,
    TimeOfDay,
    parse_episode_id,
)


def _make_episode(repo, episode_id: str, **overrides) -> Episode:
    season, number = parse_episode_id(episode_id)
    defaults = dict(
        episode_id=episode_id,
        season=season,
        episode=number,
        title="The Weight of a Favour",
        logline="Mara collects on a favour she should never have granted.",
        cast=[
            CastEntry(character_id="char-mara", performer=Performer.HUMAN),
            CastEntry(character_id="char-nora", performer=Performer.AI),
        ],
        locations=["loc-office"],
    )
    defaults.update(overrides)
    episode = Episode(**defaults)
    repo.save_episode(episode)
    return episode


def _add_delta(repo, episode_id: str, facts: list[Fact]) -> None:
    write_yaml(repo.episode_file(episode_id, DELTA_FILE), ContinuityDelta(episode_id=episode_id, facts_added=facts))


def _accept(repo, episode_id: str) -> None:
    episode = repo.episode(episode_id)
    episode.stage = Stage.LOCKED
    episode.approvals.append(Approval(stage=Stage.LOCKED, by="test", at="2026-09-12"))
    repo.save_episode(episode)


def _line(scene_number, index, kind, *, speaker=None, text="", performer=None, **kw) -> Line:
    return Line(
        line_id=f"S01E01_{scene_number:02d}_{index:03d}",
        scene_number=scene_number,
        index=index,
        kind=kind,
        speaker=speaker,
        text=text,
        performer=performer,
        **kw,
    )


def _scene(number, location, cast, lines, *, beats=None, act="act_one") -> Scene:
    return Scene(
        scene_number=number,
        slug=f"scene-{number}",
        location=location,
        cast=cast,
        time=TimeOfDay.NIGHT,
        act=act,
        beats=beats or [],
        lines=lines,
    )


def _install_fake_script(monkeypatch, script: Script) -> None:
    fake = types.ModuleType("dramakit.script")
    fake.load_script = lambda repo, episode_id: script
    monkeypatch.setitem(sys.modules, "dramakit.script", fake)


def _two_scene_script() -> Script:
    scene1 = _scene(
        1,
        "loc-office",
        ["char-mara", "char-nora"],
        [
            _line(1, 1, LineKind.NARRATION, speaker="char-archivist", performer=Performer.AI, text="The office was cold."),
            _line(
                1,
                2,
                LineKind.DIALOGUE,
                speaker="char-nora",
                performer=Performer.AI,
                text="The ledger never lies, Mara.",
            ),
            _line(1, 3, LineKind.DIALOGUE, speaker="char-mara", performer=Performer.HUMAN, text="It lies plenty."),
        ],
        beats=["catalyst"],
    )
    scene2 = _scene(
        2,
        "loc-tenements",
        ["char-mara", "char-vidal"],
        [
            _line(
                2,
                1,
                LineKind.DIALOGUE,
                speaker="char-vidal",
                performer=Performer.AI,
                text="You should not have come here.",
            ),
        ],
        beats=["midpoint"],
    )
    return Script(episode_id="S01E01", title="The Weight of a Favour", scenes=[scene1, scene2])


# --------------------------------------------------------------------------- Section / pack


def test_section_est_tokens_is_len_over_four():
    section = Section("X", "abcdefgh")
    assert section.est_tokens == 2


def test_build_pack_rejects_unknown_stage(repo):
    _make_episode(repo, "S01E01")
    with pytest.raises(ValueError):
        build_pack(repo, "S01E01", "nonsense-stage")


def test_build_pack_draft_requires_scene(repo):
    _make_episode(repo, "S01E01")
    with pytest.raises(ValueError):
        build_pack(repo, "S01E01", "draft")


@pytest.mark.parametrize("stage", STAGES)
def test_build_pack_assembles_for_every_stage(repo, monkeypatch, stage):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    kwargs = {"scene": 2} if stage == "draft" else {}
    pack = build_pack(repo, "S01E01", stage, **kwargs)

    assert pack.stage == stage
    assert pack.episode_id == "S01E01"
    assert pack.budget == repo.series.context_token_budget
    section_names = [s.name for s in pack.sections]
    assert "Series" in section_names
    assert "Narration Doctrine" in section_names
    assert "Episode" in section_names
    if stage != "premise":
        # Not asserted present (may be empty for a fresh fixture), but must not error.
        assert pack.est_tokens() >= 0
    assert pack.render().startswith("## Series")


def test_narration_doctrine_appends_synthesis_notes_for_draft_and_voice_only(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())

    beats_pack = build_pack(repo, "S01E01", "beats")
    draft_pack = build_pack(repo, "S01E01", "draft", scene=1)

    beats_doctrine = next(s for s in beats_pack.sections if s.name == "Narration Doctrine")
    draft_doctrine = next(s for s in draft_pack.sections if s.name == "Narration Doctrine")
    marker = "Every proper noun in the script must appear in"
    assert marker not in beats_doctrine.body
    assert marker in draft_doctrine.body


def test_over_budget_and_report(repo):
    episode = _make_episode(repo, "S01E01", logline="x" * 5000)
    repo.series.context_token_budget = 10
    pack = build_pack(repo, "S01E01", "beats")
    assert pack.over_budget() is True
    report = pack.report()
    assert "OVER BUDGET" in report
    assert str(pack.budget) in report
    assert episode.episode_id  # sanity: episode was actually persisted


def test_report_within_budget(repo):
    _make_episode(repo, "S01E01")
    pack = build_pack(repo, "S01E01", "beats")
    assert pack.over_budget() is False
    assert "within budget" in pack.report()


# ---------------------------------------------------------------------------- draft stage


def test_draft_pack_contains_previous_scene_text_and_never_says(repo, monkeypatch):
    repo.characters["char-mara"].speech.never_says = ["whom"]
    _make_episode(
        repo,
        "S01E01",
        cast=[
            CastEntry(character_id="char-mara", performer=Performer.HUMAN),
            CastEntry(character_id="char-nora", performer=Performer.AI),
            CastEntry(character_id="char-vidal", performer=Performer.AI),
        ],
        locations=["loc-office", "loc-tenements"],
    )
    _install_fake_script(monkeypatch, _two_scene_script())

    pack = build_pack(repo, "S01E01", "draft", scene=2)
    rendered = pack.render()

    assert "The ledger never lies, Mara." in rendered
    assert "whom" in rendered


def test_draft_pack_without_script_degrades_gracefully(repo):
    _make_episode(repo, "S01E01")
    pack = build_pack(repo, "S01E01", "draft", scene=1)
    assert pack.stage == "draft"
    # No script on disk yet: still produces a pack, just without scene-specific sections.
    names = [s.name for s in pack.sections]
    assert "Previous Scene" not in names


def test_draft_pack_extracts_only_the_requested_heading_card(repo):
    _make_episode(repo, "S01E01")
    repo.episode_file("S01E01", "30-scenes.md").write_text(
        "# S01E01 — Scene Cards\n\n"
        "## SCENE 1 — THE OFFICE\n"
        "@location: loc-office\n"
        "@cast: char-mara\n\n"
        "- **Conflict:** A knock.\n"
        "- **Turn:** -/+\n\n"
        "## SCENE 2 — ELSEWHERE\n"
        "@location: loc-tenements\n"
        "@cast: char-mara\n\n"
        "- **Conflict:** Rain.\n"
        "- **Turn:** +/-\n",
        encoding="utf-8",
    )
    pack = build_pack(repo, "S01E01", "draft", scene=1)
    card = next(s for s in pack.sections if s.name == "Scene Card")
    assert "THE OFFICE" in card.body
    assert "ELSEWHERE" not in card.body


def test_scenes_pack_includes_outline_format(repo):
    _make_episode(repo, "S01E01")
    pack = build_pack(repo, "S01E01", "scenes")
    assert "Scene Outline Format" in [s.name for s in pack.sections]


def test_draft_pack_includes_voice_excerpts_when_present(repo):
    _make_episode(repo, "S01E01")
    repo.episode_file("S01E01", "15-voice-excerpts.md").write_text(
        "# Voice excerpts\n\nMara is dry.\n", encoding="utf-8"
    )
    pack = build_pack(repo, "S01E01", "draft", scene=1)
    excerpts = next(s for s in pack.sections if s.name == "Voice Excerpts")
    assert "Mara is dry." in excerpts.body


def test_character_yaml_under_guests_subdirectory_resolves(repo):
    path = repo.bible_dir / "characters" / "guests" / "char-courier.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "schema_version: 1\n"
        "character_id: char-courier\n"
        "name: Courier\n"
        "aliases: [THE COURIER]\n"
        "role: guest\n"
        "performer: ai\n"
        "voice:\n"
        "  provider: elevenlabs\n"
        "  voice_id: voice-courier\n",
        encoding="utf-8",
    )
    repo.invalidate()
    assert repo.resolve_speaker("COURIER") == "char-courier"
    assert repo.resolve_speaker("THE COURIER") == "char-courier"
    assert repo.characters["char-courier"].role.value == "guest"


# ------------------------------------------------------------------------ relevant canon


def test_relevant_canon_filters_by_entity_not_everything(repo):
    _make_episode(repo, "S01E01", cast=[CastEntry(character_id="char-mara", performer=Performer.HUMAN)], locations=["loc-office"])
    _add_delta(
        repo,
        "S01E01",
        [
            Fact(
                fact_id="f-office-lease",
                statement="Mara's office lease is three months behind.",
                entities=["char-mara", "loc-office"],
                established_in="S01E01",
            )
        ],
    )
    _make_episode(
        repo,
        "S01E02",
        cast=[CastEntry(character_id="char-vidal", performer=Performer.AI)],
        locations=["loc-tenements"],
    )
    _add_delta(
        repo,
        "S01E02",
        [
            Fact(
                fact_id="f-tenement-fire",
                statement="Vidal burned down half the tenements.",
                entities=["char-vidal", "loc-tenements"],
                established_in="S01E02",
            )
        ],
    )
    _make_episode(
        repo,
        "S01E03",
        cast=[CastEntry(character_id="char-mara", performer=Performer.HUMAN)],
        locations=["loc-office"],
    )

    _accept(repo, "S01E01")
    _accept(repo, "S01E02")
    pack = build_pack(repo, "S01E03", "beats")
    canon = next((s for s in pack.sections if s.name == "Relevant Canon"), None)
    assert canon is not None
    assert "office lease" in canon.body
    assert "burned down" not in canon.body


def test_relevant_canon_does_not_silently_drop_older_facts(repo):
    _make_episode(repo, "S01E01", cast=[CastEntry(character_id="char-mara", performer=Performer.HUMAN)], locations=["loc-office"])
    facts = [
        Fact(
            fact_id=f"f-{i:02d}",
            statement=f"Fact number {i} about the office.",
            entities=["char-mara", "loc-office"],
            established_in="S01E01",
        )
        for i in range(50)
    ]
    _add_delta(repo, "S01E01", facts)
    _accept(repo, "S01E01")
    _make_episode(repo, "S01E02")
    pack = build_pack(repo, "S01E02", "beats")
    canon = next(s for s in pack.sections if s.name == "Relevant Canon")
    assert canon.body.count("Fact number") == 50


# ------------------------------------------------------------------------------ premise


def test_premise_stage_includes_suggestions_when_axes_available(repo):
    repo.series.theme_facets = ["trust", "debt", "control"]
    repo.characters["char-vidal"].role = CharacterRole.MAIN
    _make_episode(repo, "S01E01")
    pack = build_pack(repo, "S01E01", "premise")
    names = [s.name for s in pack.sections]
    assert "Suggested Premise Cells" in names
    assert "Premise Selection Rules" in names


def test_premise_stage_has_no_recent_episodes_section(repo):
    _make_episode(repo, "S01E01")
    pack = build_pack(repo, "S01E01", "premise")
    assert "Recent Episodes" not in [s.name for s in pack.sections]


# --------------------------------------------------------------- authorial-intent documents

_AUTHORIAL_INTENT_TEXT = """# Authorial Intent

Line one of the taste lock.
Line two, with a specific instruction the model must not paraphrase away.

- bullet one
- bullet two, the last line of the file.
"""

_ANTI_SLOP_TEXT = """# Anti-Slop Checklist

- no throat-clearing openers
- no unearned em-dashes
- the final rule, verbatim.
"""


def _write_engine_docs(repo, *, intent: bool = True, anti_slop: bool = True) -> None:
    if intent:
        path = repo.bible_dir / "authorial-intent.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_AUTHORIAL_INTENT_TEXT, encoding="utf-8")
    if anti_slop:
        path = repo.root / "framework" / "workflow" / "draft-checklist.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_ANTI_SLOP_TEXT, encoding="utf-8")


@pytest.mark.parametrize("stage", ["premise", "beats", "scenes", "draft", "voice"])
def test_authorial_intent_present_for_writing_stages(repo, monkeypatch, stage):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    _write_engine_docs(repo, anti_slop=False)

    kwargs = {"scene": 1} if stage == "draft" else {}
    pack = build_pack(repo, "S01E01", stage, **kwargs)

    names = [s.name for s in pack.sections]
    assert "Authorial Intent" in names


def test_authorial_intent_absent_for_continuity(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    _write_engine_docs(repo, anti_slop=False)

    pack = build_pack(repo, "S01E01", "continuity")
    assert "Authorial Intent" not in [s.name for s in pack.sections]


def test_authorial_intent_immediately_follows_series(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    _write_engine_docs(repo, anti_slop=False)

    pack = build_pack(repo, "S01E01", "beats")
    names = [s.name for s in pack.sections]
    series_index = names.index("Series")
    assert names[series_index + 1] == "Authorial Intent"


def test_authorial_intent_contains_full_text_not_a_truncation(repo):
    _make_episode(repo, "S01E01")
    _write_engine_docs(repo, anti_slop=False)

    pack = build_pack(repo, "S01E01", "beats")
    section = next(s for s in pack.sections if s.name == "Authorial Intent")
    assert _AUTHORIAL_INTENT_TEXT in section.body
    assert "the last line of the file." in section.body


def test_authorial_intent_has_a_lead_in_that_does_not_paraphrase_the_doc(repo):
    _make_episode(repo, "S01E01")
    _write_engine_docs(repo, anti_slop=False)

    pack = build_pack(repo, "S01E01", "beats")
    section = next(s for s in pack.sections if s.name == "Authorial Intent")
    lead_in, _, doc = section.body.partition(_AUTHORIAL_INTENT_TEXT)
    assert "outranks" in lead_in.lower()
    assert doc == ""


@pytest.mark.parametrize("stage", ["premise", "beats", "scenes", "draft", "continuity"])
def test_anti_slop_checklist_absent_outside_voice(repo, monkeypatch, stage):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    _write_engine_docs(repo, intent=False)

    kwargs = {"scene": 1} if stage == "draft" else {}
    pack = build_pack(repo, "S01E01", stage, **kwargs)
    assert "Anti-Slop Checklist" not in [s.name for s in pack.sections]


def test_anti_slop_checklist_present_for_voice_with_full_text(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    _write_engine_docs(repo, intent=False)

    pack = build_pack(repo, "S01E01", "voice")
    section = next(s for s in pack.sections if s.name == "Anti-Slop Checklist")
    assert _ANTI_SLOP_TEXT in section.body
    assert "the final rule, verbatim." in section.body


@pytest.mark.parametrize("stage", STAGES)
def test_optional_documents_absent_when_files_missing(repo, monkeypatch, stage):
    _make_episode(repo, "S01E01")
    _install_fake_script(monkeypatch, _two_scene_script())
    (repo.root / "framework" / "workflow" / "draft-checklist.md").unlink()
    assert not (repo.bible_dir / "authorial-intent.md").exists()

    kwargs = {"scene": 1} if stage == "draft" else {}
    pack = build_pack(repo, "S01E01", stage, **kwargs)

    names = [s.name for s in pack.sections]
    assert "Authorial Intent" not in names
    assert "Anti-Slop Checklist" not in names


def test_series_foundation_reaches_writing_pack(repo):
    _make_episode(repo, 'S01E01')
    text = '# Foundation\nMurder and intrigue; the secondary viewpoint is deferred.\n'
    (repo.bible_dir / 'series-foundation.md').write_text(text)
    pack = build_pack(repo, 'S01E01', 'premise')
    assert next(s.body for s in pack.sections if s.name == 'Series Foundation') == text


def test_bearer_rules_reach_writing_pack(repo):
    _make_episode(repo, 'S01E01')
    text = '# Bearer rules\nOwnership privacy does not prevent physical tracking.\n'
    (repo.bible_dir / 'bearer-certificates.md').write_text(text)
    pack = build_pack(repo, 'S01E01', 'premise')
    assert next(s.body for s in pack.sections if s.name == 'Bearer Certificates') == text
