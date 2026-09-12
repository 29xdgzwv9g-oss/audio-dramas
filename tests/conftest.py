"""Shared fixtures for the dramakit test suite."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from dramakit.loader import SeriesRepo

_FRAMEWORK_SRC = Path(__file__).resolve().parent.parent / "framework"


def _write_yaml(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> SeriesRepo:
    shutil.copytree(_FRAMEWORK_SRC, tmp_path / "framework")
    shutil.copytree(_FRAMEWORK_SRC.parent / "templates", tmp_path / "templates")

    series_dir = tmp_path / "series" / "test-series"

    _write_yaml(
        series_dir / "series.yaml",
        {
            "series_id": "test-series",
            "title": "The Weight of Small Favours",
            "franchise_type": "person_with_a_plan",
            "lead_character_id": "char-mara",
            "narration": {"narrator_character_id": "char-archivist"},
            "human": {"character_id": "char-mara"},
        },
    )

    _write_yaml(
        series_dir / "bible" / "characters" / "char-archivist.yaml",
        {
            "character_id": "char-archivist",
            "name": "The Archivist",
            "role": "narrator",
            "performer": "ai",
            "voice": {"provider": "elevenlabs", "voice_id": "voice-archivist"},
        },
    )
    _write_yaml(
        series_dir / "bible" / "characters" / "char-mara.yaml",
        {
            "character_id": "char-mara",
            "name": "Mara",
            "role": "lead",
            "performer": "human",
        },
    )
    _write_yaml(
        series_dir / "bible" / "characters" / "char-nora.yaml",
        {
            "character_id": "char-nora",
            "name": "Nora",
            "aliases": ["The Broker"],
            "role": "main",
            "performer": "ai",
            "voice": {"provider": "elevenlabs", "voice_id": "voice-nora"},
        },
    )
    _write_yaml(
        series_dir / "bible" / "characters" / "char-vidal.yaml",
        {
            "character_id": "char-vidal",
            "name": "Vidal",
            "role": "recurring",
            "performer": "ai",
            "voice": {"provider": "elevenlabs", "voice_id": "voice-vidal"},
        },
    )

    _write_yaml(
        series_dir / "bible" / "locations" / "loc-office.yaml",
        {
            "location_id": "loc-office",
            "name": "Mara's Office",
        },
    )
    _write_yaml(
        series_dir / "bible" / "locations" / "loc-tenements.yaml",
        {
            "location_id": "loc-tenements",
            "name": "The Eastside Tenements",
        },
    )

    return SeriesRepo.load(series_dir)


@pytest.fixture
def sample_script_text() -> str:
    return """---
episode_id: S01E04
title: The Weight of Small Favours
---

## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-office
@cast: char-mara, char-nora, char-vidal
@time: late
@act: cold_open
@beats: opening_image, catalyst
@storyline: B

AMBIENCE: radiator knock, traffic four floors down.

NARRATION: The case that cost her the most began the way the cheap ones
always did, with somebody asking for a favour and calling it a job.

SFX: a knock, three times, unhurried.

INTERIOR: Nobody good knocks at this hour.

MARA: We're closed--

NORA (wary): --Or we were, until you knocked like that.
^direction: clipped, half a laugh underneath
^pause: 400

THE BROKER: You always say that.

VIDAL: *Nobody* asked you.

MUSIC: sting, two bars, out.

SILENCE: 1200

## SCENE 2 — THE ARCHIVIST REMEMBERS
@location: loc-tenements
@cast: char-nora
@time: night
@act: act_two
@reported: true

NARRATION: She had been on that fire escape twice before, and both times
    she had come down poorer   than she went up.
"""

