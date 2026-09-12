"""Tests for `dramakit.scaffold`."""

from __future__ import annotations

from pathlib import Path

import pytest

from dramakit.errors import RepoError
from dramakit.framework import load_season_beats
from dramakit.io import load_model
from dramakit.loader import (
    BEATS_FILE,
    EPISODE_META_FILE,
    PREMISE_FILE,
    SCENES_FILE,
    SCRIPT_FILE,
    SUMMARY_FILE,
    SeriesRepo,
)
from dramakit.scaffold import episode_stub_files, new_episode, new_season, new_series
from dramakit.schemas import Episode, Series, Stage


# ------------------------------------------------------------------------------- series


def test_new_series_produces_a_tree_seriesrepo_accepts(repo: SeriesRepo) -> None:
    series_dir = new_series(repo.root, "second-series", title="The Second Show")

    loaded = SeriesRepo.load(series_dir, root=repo.root)
    assert loaded.series.series_id == "second-series"
    assert loaded.series.title == "The Second Show"

    narrator_id = loaded.series.narration.narrator_character_id
    lead_id = loaded.series.human.character_id
    assert narrator_id == "char-narrator"
    assert lead_id == "char-lead"

    narrator = loaded.characters[narrator_id]
    lead = loaded.characters[lead_id]
    assert narrator.performer.value == "ai"
    assert narrator.voice is not None
    assert lead.performer.value == "human"
    assert lead.voice is None

    assert (series_dir / "bible" / "premise.md").exists()
    assert (series_dir / "bible" / "tone.md").exists()
    assert (series_dir / "bible" / "world.md").exists()
    assert (series_dir / "bible" / "style.md").exists()
    assert (series_dir / "bible" / "pronunciation.yaml").exists()
    assert (series_dir / "canon" / "invariants.yaml").exists()
    assert (series_dir / "canon" / "threads.yaml").exists()
    assert (series_dir / "canon" / "ledger.usage.yaml").exists()
    assert (series_dir / "arcs" / "series-arc.yaml").exists()
    assert (series_dir / "arcs" / "endgame.yaml").exists()

    # every one of these round-trips through the loader's lazy properties without error
    assert loaded.invariants.invariants == []
    assert loaded.threads.threads == []
    assert loaded.ledger.entries == []
    assert loaded.series_arc is not None
    assert loaded.endgame is not None


def test_new_series_refuses_existing_directory(repo: SeriesRepo) -> None:
    with pytest.raises(RepoError):
        new_series(repo.root, "test-series")


def test_new_series_custom_lead_and_narrator_ids(repo: SeriesRepo) -> None:
    series_dir = new_series(
        repo.root, "third-series", lead_id="char-hero", narrator_id="char-teller"
    )
    loaded = SeriesRepo.load(series_dir, root=repo.root)
    assert set(loaded.characters) == {"char-hero", "char-teller"}
    assert loaded.characters["char-hero"].name == "Hero"
    assert loaded.characters["char-teller"].name == "Teller"


# ------------------------------------------------------------------------------- season


def test_new_season_writes_all_fifteen_beats_with_resolved_targets(repo: SeriesRepo) -> None:
    path = new_season(repo, 1, episode_count=6)
    assert path.exists()

    arc = repo.season_arc(1)
    assert arc is not None
    assert len(arc.beats) == 15

    sheet = load_season_beats(repo.root)
    expected = sheet.resolve_to_episodes(6)
    for beat in arc.beats:
        assert beat.target_episode == expected[beat.beat_id]
        assert 1 <= beat.target_episode <= 6
        assert beat.description  # framework purpose, non-empty

    # test-series fixture is franchise_type person_with_a_plan -> recommended 0.70
    assert arc.arc_density == pytest.approx(0.70)


def test_new_season_creates_every_episode_directory(repo: SeriesRepo) -> None:
    new_season(repo, 2, episode_count=4)
    repo.invalidate()
    ids = repo.episode_ids()
    assert ids == ["S02E01", "S02E02", "S02E03", "S02E04"]
    for episode_id in ids:
        assert (repo.episode_dir(episode_id) / EPISODE_META_FILE).exists()


def test_new_season_defaults_episode_count_from_series_format(repo: SeriesRepo) -> None:
    new_season(repo, 3)
    arc = repo.season_arc(3)
    assert arc.episode_count == repo.series.format.episodes_per_season


def test_new_season_refuses_existing_arc(repo: SeriesRepo) -> None:
    new_season(repo, 4, episode_count=2)
    with pytest.raises(RepoError):
        new_season(repo, 4, episode_count=2)


def test_new_season_unknown_franchise_falls_back_to_default_density(repo: SeriesRepo) -> None:
    sheet = load_season_beats(repo.root)
    recommended = sheet.raw["arc_density"]["recommended"]
    assert "im_no_fool" not in recommended  # confirms the fallback path is actually exercised

    series_dir = new_series(repo.root, "fallback-series")
    from dramakit.io import write_yaml
    from dramakit.schemas import FranchiseType

    series = load_model(series_dir / "series.yaml", Series)
    series.franchise_type = FranchiseType.IM_NO_FOOL
    write_yaml(series_dir / "series.yaml", series)

    fallback_repo = SeriesRepo.load(series_dir, root=repo.root)
    new_season(fallback_repo, 1, episode_count=4)
    arc = fallback_repo.season_arc(1)
    assert arc.arc_density == pytest.approx(0.25)


# ------------------------------------------------------------------------------ episode


def test_new_episode_writes_valid_episode_yaml(repo: SeriesRepo) -> None:
    episode_dir = new_episode(repo, 1, 1, title="Pilot")
    assert episode_dir == repo.episode_dir("S01E01")

    loaded = load_model(episode_dir / EPISODE_META_FILE, Episode)
    assert loaded.episode_id == "S01E01"
    assert loaded.season == 1
    assert loaded.episode == 1
    assert loaded.title == "Pilot"
    assert loaded.stage is Stage.SLOTTED
    assert loaded.runtime_target_minutes == repo.series.format.runtime_target_minutes


def test_new_episode_writes_stub_files_at_expected_paths(repo: SeriesRepo) -> None:
    episode_dir = new_episode(repo, 1, 2)
    for filename in (PREMISE_FILE, BEATS_FILE, SCENES_FILE, SCRIPT_FILE, SUMMARY_FILE):
        path = episode_dir / filename
        assert path.exists(), filename
        assert path.read_text(encoding="utf-8").strip()


def test_new_episode_refuses_existing_directory(repo: SeriesRepo) -> None:
    new_episode(repo, 1, 3)
    with pytest.raises(RepoError):
        new_episode(repo, 1, 3)


def test_episode_stub_files_returns_expected_mapping(repo: SeriesRepo) -> None:
    new_episode(repo, 5, 1)
    repo.invalidate()
    files = episode_stub_files(repo, "S05E01")
    names = {p.name for p in files}
    assert names == {PREMISE_FILE, BEATS_FILE, SCENES_FILE, SCRIPT_FILE, SUMMARY_FILE}
    for path, content in files.items():
        assert path.parent == repo.episode_dir("S05E01")
        assert content.strip()


def test_beats_stub_mentions_all_fifteen_beats_per_storyline(repo: SeriesRepo) -> None:
    new_episode(repo, 6, 1)
    repo.invalidate()
    content = repo.episode_file("S06E01", BEATS_FILE).read_text(encoding="utf-8")
    assert "Storyline A" in content
    assert "Storyline B" in content
    assert content.count("### Opening Image") == 2  # once per storyline
    assert "\u2605 pillar" in content


def test_scenes_stub_has_heading_cards_for_the_low_end_of_the_band(repo: SeriesRepo) -> None:
    new_episode(repo, 7, 1)
    repo.invalidate()
    content = repo.episode_file("S07E01", SCENES_FILE).read_text(encoding="utf-8")
    n = repo.series.format.scene_count.min
    headings = [line for line in content.splitlines() if line.startswith("## SCENE ")]
    assert len(headings) == n
    assert "## SCENE 1 —" in content
    assert "@cast:" in content
    assert "**Turn:**" in content


def test_premise_stub_lists_season_arc_beats_targeting_this_episode(repo: SeriesRepo) -> None:
    new_season(repo, 8, episode_count=4)
    repo.invalidate()
    arc = repo.season_arc(8)
    premiere_beats = [b for b in arc.beats if b.target_episode == 1]
    content = repo.episode_file("S08E01", PREMISE_FILE).read_text(encoding="utf-8")
    for beat in premiere_beats:
        assert beat.beat_id in content


def test_premise_stub_notes_standalone_when_no_arc(repo: SeriesRepo) -> None:
    new_episode(repo, 9, 1)
    repo.invalidate()
    content = repo.episode_file("S09E01", PREMISE_FILE).read_text(encoding="utf-8")
    assert "standalone" in content.lower()


# --------------------------------------------------------------------------- the script


def test_scaffolded_script_stub_parses(repo: SeriesRepo) -> None:
    script_module = pytest.importorskip("dramakit.script")
    if not hasattr(script_module, "parse_script_file"):
        pytest.skip("dramakit.script.parse_script_file not implemented yet")

    new_episode(repo, 10, 1, title="A Real Title")
    repo.invalidate()

    script_path = repo.script_path("S10E01")
    script = script_module.parse_script_file(script_path, repo)

    assert script.episode_id == "S10E01"
    assert len(script.scenes) == 1
    scene = script.scenes[0]
    assert scene.act == "cold_open"
    assert repo.series.human.character_id in scene.cast

    kinds = {ln.kind.value for ln in scene.lines}
    assert "ambience" in kinds
    assert "narration" in kinds
    assert "dialogue" in kinds


def test_scaffold_reads_editable_template(repo: SeriesRepo) -> None:
    template = repo.root / 'templates/scaffold/summary.md.j2'
    template.write_text('# {{ episode_id }} — custom summary\n')
    new_episode(repo, 1, 1)
    assert repo.episode_file('S01E01', SUMMARY_FILE).read_text().strip() == '# S01E01 — custom summary'


def test_missing_scaffold_template_names_missing_file(repo: SeriesRepo) -> None:
    (repo.root / 'templates/scaffold/summary.md.j2').unlink()
    with pytest.raises(RepoError, match='templates/scaffold/summary.md.j2'):
        new_episode(repo, 1, 1)
