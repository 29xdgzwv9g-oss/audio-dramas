"""Tests for dramakit.export."""

from __future__ import annotations

import csv
import json
import sys
import types
from pathlib import Path

import pytest

from dramakit.export import export_episode, normalize_for_tts
from dramakit.schemas import CastEntry, Episode, Line, LineKind, Performer, Scene, Script, TimeOfDay


def _make_episode(repo, episode_id: str = "S01E01") -> Episode:
    from dramakit.schemas import parse_episode_id

    season, number = parse_episode_id(episode_id)
    episode = Episode(
        episode_id=episode_id,
        season=season,
        episode=number,
        title="The Weight of a Favour",
        cast=[
            CastEntry(character_id="char-mara", performer=Performer.HUMAN),
            CastEntry(character_id="char-nora", performer=Performer.AI),
            CastEntry(character_id="char-vidal", performer=Performer.AI),
        ],
        locations=["loc-office", "loc-tenements"],
    )
    repo.save_episode(episode)
    return episode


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


def _build_script(*, mara_line_text: str = "Mister Vidal owes 15 dollars by 9:30.") -> Script:
    scene1 = Scene(
        scene_number=1,
        slug="the-office",
        location="loc-office",
        cast=["char-mara", "char-nora"],
        time=TimeOfDay.NIGHT,
        act="act_one",
        lines=[
            _line(1, 1, LineKind.AMBIENCE, text="radiator hum"),
            _line(
                1,
                2,
                LineKind.NARRATION,
                speaker="char-archivist",
                performer=Performer.AI,
                text="Mara had been waiting an hour.",
            ),
            _line(
                1,
                3,
                LineKind.INTERIOR,
                speaker="char-mara",
                performer=Performer.HUMAN,
                text="I should not have come.",
                parenthetical="quietly",
            ),
            _line(
                1,
                4,
                LineKind.DIALOGUE,
                speaker="char-nora",
                performer=Performer.AI,
                text="You came anyway.",
            ),
            _line(
                1,
                5,
                LineKind.DIALOGUE,
                speaker="char-mara",
                performer=Performer.HUMAN,
                text=mara_line_text,
                direction="clipped",
            ),
            _line(1, 6, LineKind.SFX, text="door slam"),
            _line(1, 7, LineKind.SILENCE, duration_ms=800),
        ],
    )
    scene2 = Scene(
        scene_number=2,
        slug="the-tenements",
        location="loc-tenements",
        cast=["char-mara", "char-vidal"],
        time=TimeOfDay.LATE,
        act="act_two",
        lines=[
            _line(
                2,
                1,
                LineKind.DIALOGUE,
                speaker="char-vidal",
                performer=Performer.AI,
                text="You should not be here, Mara.",
            ),
            _line(2, 2, LineKind.MUSIC, text="sting, two bars"),
        ],
    )
    return Script(episode_id="S01E01", title="The Weight of a Favour", scenes=[scene1, scene2])


def _install_fake_script(monkeypatch, script: Script) -> None:
    fake = types.ModuleType("dramakit.script")
    fake.load_script = lambda repo, episode_id: script
    monkeypatch.setitem(sys.modules, "dramakit.script", fake)


# --------------------------------------------------------------------- normalize_for_tts

_NORMALIZE_CASES = [
    ("Mr. Vidal", "Mister Vidal"),
    ("Mrs. Vidal", "Missus Vidal"),
    ("Ms. Vidal", "Miz Vidal"),
    ("Dr. Vale", "Doctor Vale"),
    ("St. Agnes", "Saint Agnes"),
    ("Bread & butter", "Bread and butter"),
    ("50% off", "fifty percent off"),
    ("No. 5", "Number five"),
    ("cats vs. dogs", "cats versus dogs"),
    ("apples, etc.", "apples, et cetera"),
    ("I have 7 dogs", "I have seven dogs"),
    ("I have 47 dogs", "I have forty seven dogs"),
    ("exactly 100 people", "exactly one hundred people"),
    ("about 200 years", "about two hundred years"),
    ("nearly 1000 miles", "nearly one thousand miles"),
    ("It is 9:30 now", "It is nine thirty now"),
    ("meet at 9:00", "meet at nine o'clock"),
    ("*emphasis* here", "emphasis here"),
    ("too   many    spaces", "too many spaces"),
]


@pytest.mark.parametrize("raw,expected", _NORMALIZE_CASES)
def test_normalize_for_tts_cases(raw, expected):
    assert normalize_for_tts(raw) == expected


def test_normalize_for_tts_leaves_non_round_numbers_alone():
    assert normalize_for_tts("flight 1234") == "flight 1234"


def test_normalize_for_tts_is_idempotent_on_plain_text():
    text = "Nothing here needs normalising."
    assert normalize_for_tts(text) == text


# -------------------------------------------------------------------------- export_episode


def test_export_episode_writes_four_files(repo, tmp_path, monkeypatch):
    _make_episode(repo)
    _install_fake_script(monkeypatch, _build_script())
    out_dir = tmp_path / "build"

    result = export_episode(repo, "S01E01", out_dir=out_dir)

    assert result.lines_path == out_dir / "lines.json"
    assert result.human_record_path == out_dir / "human-record.md"
    assert result.cue_sheet_path == out_dir / "cue-sheet.csv"
    assert result.manifest_path == out_dir / "manifest.json"
    for path in (result.lines_path, result.human_record_path, result.cue_sheet_path, result.manifest_path):
        assert path.exists()

    assert result.line_count == 9
    assert result.human_line_count == 2
    assert result.ai_line_count == 3


def test_lines_json_shape_and_asset_naming(repo, tmp_path, monkeypatch):
    _make_episode(repo)
    _install_fake_script(monkeypatch, _build_script())
    result = export_episode(repo, "S01E01", out_dir=tmp_path / "build")

    lines = json.loads(result.lines_path.read_text(encoding="utf-8"))
    assert len(lines) == 9

    dialogue = next(ln for ln in lines if ln["line_id"] == "S01E01_01_005")
    assert dialogue["speaker"] == "char-mara"
    assert dialogue["speaker_name"] == "Mara"
    assert dialogue["performer"] == "human"
    assert dialogue["provider"] is None  # human performer, no voice block
    assert dialogue["direction"] == "clipped"
    assert dialogue["text"] == "Mister Vidal owes fifteen dollars by nine thirty."
    assert dialogue["text_raw"] == "Mister Vidal owes 15 dollars by 9:30."
    assert dialogue["asset"] == "S01E01_01005_char-mara.wav"

    ai_dialogue = next(ln for ln in lines if ln["line_id"] == "S01E01_01_004")
    assert ai_dialogue["provider"] == "elevenlabs"
    assert ai_dialogue["voice_id"] == "voice-nora"

    sfx = next(ln for ln in lines if ln["kind"] == "sfx")
    assert sfx["speaker"] is None
    assert sfx["provider"] is None
    assert sfx["asset"] == "S01E01_01006_sfx.wav"

    interior = next(ln for ln in lines if ln["line_id"] == "S01E01_01_003")
    assert interior["direction"] == "quietly"


def test_human_record_contains_only_human_lines_with_slates_and_cue_context(repo, tmp_path, monkeypatch):
    _make_episode(repo)
    _install_fake_script(monkeypatch, _build_script())
    result = export_episode(repo, "S01E01", out_dir=tmp_path / "build")

    text = result.human_record_path.read_text(encoding="utf-8")

    assert "S01E01 — The Weight of a Favour" in text
    assert "Human lines: 2" in text

    # Slates for both human lines are present.
    assert "S01E01_01_003" in text
    assert "S01E01_01_005" in text

    # Cue context for each human line quotes the nearest preceding synthesised line.
    assert "> cue: Mara had been waiting an hour." in text
    assert "> cue: You came anyway." in text

    # AI-only lines are not rendered as their own record entries.
    assert "You should not be here, Mara." not in text.split("> cue:")[0]

    # Direction is shown.
    assert "quietly" in text
    assert "clipped" in text


def test_cue_sheet_has_one_row_per_cue_line(repo, tmp_path, monkeypatch):
    _make_episode(repo)
    _install_fake_script(monkeypatch, _build_script())
    result = export_episode(repo, "S01E01", out_dir=tmp_path / "build")

    with result.cue_sheet_path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    assert [r["kind"] for r in rows] == ["ambience", "sfx", "silence", "music"]
    assert rows[0]["line_id"] == "S01E01_01_001"
    assert rows[0]["location"] == "loc-office"
    assert rows[2]["duration_ms"] == "800"
    assert rows[3]["act"] == "act_two"


def test_manifest_shape(repo, tmp_path, monkeypatch):
    _make_episode(repo)
    _install_fake_script(monkeypatch, _build_script())
    result = export_episode(repo, "S01E01", out_dir=tmp_path / "build")

    manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
    assert manifest["episode_id"] == "S01E01"
    assert manifest["title"] == "The Weight of a Favour"
    assert manifest["line_count"] == 9
    assert manifest["human_line_count"] == 2
    assert manifest["ai_line_count"] == 3
    assert len(manifest["hashes"]) == 9
    assert "exported_at" in manifest


def test_second_export_only_reports_the_changed_line(repo, tmp_path, monkeypatch):
    _make_episode(repo)
    out_dir = tmp_path / "build"

    _install_fake_script(monkeypatch, _build_script())
    first = export_episode(repo, "S01E01", out_dir=out_dir)
    assert first.unchanged_line_ids == []
    assert len(first.changed_line_ids) == 9

    _install_fake_script(monkeypatch, _build_script(mara_line_text="Mister Vidal owes 20 dollars by 9:30."))
    second = export_episode(repo, "S01E01", out_dir=out_dir)

    assert second.changed_line_ids == ["S01E01_01_005"]
    assert len(second.unchanged_line_ids) == 8
    assert "S01E01_01_005" not in second.unchanged_line_ids


def test_export_defaults_out_dir_to_repo_build_dir(repo, monkeypatch):
    _make_episode(repo)
    _install_fake_script(monkeypatch, _build_script())
    result = export_episode(repo, "S01E01")
    assert result.lines_path.parent == repo.build_dir("S01E01")
