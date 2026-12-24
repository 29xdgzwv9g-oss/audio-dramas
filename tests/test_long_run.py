"""The rules added for a run of many seasons. See framework/long-run.md."""

from pathlib import Path

import pytest

from dramakit.context import build_pack
from dramakit.loader import SeriesRepo
from dramakit.validate import validate_series

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def repo() -> SeriesRepo:
    return SeriesRepo.load(ROOT / "series" / "emerald-harbor", ROOT)


def test_no_unmeant_echoes_between_scripts(repo):
    echoes = [f for f in validate_series(repo).findings if f.rule == "echoed_phrases"]
    assert echoes == []


def test_every_drafted_episode_has_its_truth(repo):
    missing = [f for f in validate_series(repo).findings if f.rule == "truth_page_present"]
    assert missing == []


@pytest.mark.parametrize("episode_id", ["S01E01", "S01E04"])
def test_writer_is_told_the_truth_and_the_rung(repo, episode_id):
    names = [s.name for s in build_pack(repo, episode_id, "scenes").sections]
    assert any(n.startswith("The Truth") for n in names)
    assert any(n.startswith("Slow Stories") for n in names)


@pytest.mark.parametrize("stage", ["premise", "beats", "scenes", "voice"])
def test_packs_stay_inside_the_budget(repo, stage):
    pack = build_pack(repo, "S01E04", stage)
    assert not pack.over_budget(), pack.report()
