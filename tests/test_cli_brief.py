"""Tests for the `drama brief` command."""

from __future__ import annotations

import re
import sys
import types
from pathlib import Path

import pytest
from typer.testing import CliRunner

from dramakit.cli import app
from dramakit.schemas import CastEntry, Episode, Performer, parse_episode_id

runner = CliRunner()

_DRAFT_PROMPT_TEXT = "# Stage: Scene Draft\n\nWrite one scene, this call only.\n"
_VOICE_PROMPT_TEXT = "# Stage: Voice Pass\n\nMatch the speech blocks.\n"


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


def _write_prompt(repo, filename: str, text: str) -> Path:
    path = repo.root / "prompts" / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _install_fake_script(monkeypatch) -> None:
    from dramakit.schemas import Line, LineKind, Scene, Script, TimeOfDay

    scene = Scene(
        scene_number=1,
        slug="scene-1",
        location="loc-office",
        cast=["char-mara", "char-nora"],
        time=TimeOfDay.NIGHT,
        act="act_one",
        beats=[],
        lines=[
            Line(
                line_id="S01E01_01_001",
                scene_number=1,
                index=1,
                kind=LineKind.DIALOGUE,
                speaker="char-mara",
                performer=Performer.HUMAN,
                text="Say the number again.",
            ),
        ],
    )
    script = Script(episode_id="S01E01", title="The Weight of a Favour", scenes=[scene])
    fake = types.ModuleType("dramakit.script")
    fake.load_script = lambda repo, episode_id: script
    monkeypatch.setitem(sys.modules, "dramakit.script", fake)


def test_brief_contains_both_prompt_and_pack(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _write_prompt(repo, "60-voice-pass.md", _VOICE_PROMPT_TEXT)
    _install_fake_script(monkeypatch)
    monkeypatch.chdir(repo.root)

    result = runner.invoke(app, ["brief", "S01E01", "--stage", "voice"])

    assert result.exit_code == 0, result.output
    assert "Match the speech blocks." in result.output
    assert "## Series" in result.output
    assert "60-voice-pass.md" in result.output


def test_brief_out_writes_file_and_prints_confirmation(repo, monkeypatch, tmp_path):
    _make_episode(repo, "S01E01")
    _write_prompt(repo, "30-episode-beats.md", "# Stage: Episode Beats\n\nBreak the episode.\n")
    monkeypatch.chdir(repo.root)
    out_path = tmp_path / "brief.txt"

    result = runner.invoke(app, ["brief", "S01E01", "--stage", "beats", "--out", str(out_path)])

    assert result.exit_code == 0, result.output
    assert out_path.exists()
    written = out_path.read_text(encoding="utf-8")
    assert "Break the episode." in written
    assert "## Series" in written
    assert str(out_path) in result.output
    assert "estimated token" in result.output
    assert re.search(r"\d+ estimated token", result.output)


def test_brief_missing_prompt_warns_but_still_emits_pack(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    monkeypatch.chdir(repo.root)

    result = runner.invoke(app, ["brief", "S01E01", "--stage", "beats"])

    assert result.exit_code == 0, result.output
    assert "## Series" in result.output
    combined = result.output + (result.stderr if result.stderr_bytes is not None else "")
    assert "no prompt file found" in combined.lower()


def test_brief_unknown_stage_exits_non_zero(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    monkeypatch.chdir(repo.root)

    result = runner.invoke(app, ["brief", "S01E01", "--stage", "nonsense-stage"])

    assert result.exit_code != 0


def test_brief_draft_requires_scene(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _write_prompt(repo, "50-scene-draft.md", _DRAFT_PROMPT_TEXT)
    monkeypatch.chdir(repo.root)

    result = runner.invoke(app, ["brief", "S01E01", "--stage", "draft"])

    assert result.exit_code != 0


def test_brief_draft_with_scene_succeeds(repo, monkeypatch):
    _make_episode(repo, "S01E01")
    _write_prompt(repo, "50-scene-draft.md", _DRAFT_PROMPT_TEXT)
    _install_fake_script(monkeypatch)
    monkeypatch.chdir(repo.root)

    result = runner.invoke(app, ["brief", "S01E01", "--stage", "draft", "--scene", "1"])

    assert result.exit_code == 0, result.output
    assert "Write one scene, this call only." in result.output


def test_brief_list_stages(monkeypatch):
    result = runner.invoke(app, ["brief", "--list-stages"])

    assert result.exit_code == 0, result.output
    for stage in ("premise", "beats", "scenes", "draft", "voice", "continuity"):
        assert stage in result.output.splitlines()
