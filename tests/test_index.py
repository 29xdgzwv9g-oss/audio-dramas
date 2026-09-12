"""Tests for `dramakit.index`."""

from __future__ import annotations

from pathlib import Path

from dramakit.index import (
    GENERATED_HEADER,
    render_all,
    render_bible_index,
    render_board,
    render_episodes_index,
    render_season_index,
    render_series_readme,
    write_indexes,
)
from dramakit.loader import SeriesRepo
from dramakit.scaffold import new_episode, new_season


def _all_generated(mapping: dict[Path, str]) -> bool:
    return all(content.startswith(GENERATED_HEADER) for content in mapping.values())


# ------------------------------------------------------------------------- empty series


def test_renderers_do_not_crash_on_zero_episodes_and_zero_seasons(repo: SeriesRepo) -> None:
    assert repo.episodes() == []
    assert repo.seasons() == []

    readme = render_series_readme(repo)
    episodes_index = render_episodes_index(repo)
    bible_index = render_bible_index(repo)
    board = render_board(repo)

    for text in (readme, episodes_index, bible_index, board):
        assert text.strip()
        assert text.startswith(GENERATED_HEADER)

    assert "no episodes" in episodes_index.lower()
    assert "no episodes" in board.lower()


def test_render_season_index_on_missing_season_is_valid(repo: SeriesRepo) -> None:
    text = render_season_index(repo, 99)
    assert text.strip()
    assert "no episodes scaffolded" in text.lower()
    assert "no season arc file" in text.lower()


# --------------------------------------------------------------------------- populated


def test_render_episodes_index_contains_episode_rows(repo: SeriesRepo) -> None:
    new_season(repo, 1, episode_count=3)
    repo.invalidate()

    text = render_episodes_index(repo)
    assert "S01E01" in text
    assert "S01E02" in text
    assert "S01E03" in text
    assert "slotted" in text
    # stage summary
    assert "| slotted | 3 |" in text
    assert "## Season memory" in text
    assert "season-01.arc.yaml" in text
    assert "do not hand-edit" in text


def test_render_season_index_shows_beats_and_density(repo: SeriesRepo) -> None:
    new_season(repo, 2, episode_count=5)
    repo.invalidate()

    text = render_season_index(repo, 2)
    assert "opening_image" in text
    assert "final_image" in text
    assert "arc episodes / budget" in text.lower()


def test_render_bible_index_lists_characters_by_role(repo: SeriesRepo) -> None:
    text = render_bible_index(repo)
    assert "char-archivist" in text
    assert "char-mara" in text
    assert "char-nora" in text
    assert "char-vidal" in text
    assert "voice-archivist" in text
    assert "loc-office" in text
    assert "loc-tenements" in text
    assert "Narrator" in text
    assert "Lead" in text


def test_render_series_readme_has_identity_and_links(repo: SeriesRepo) -> None:
    text = render_series_readme(repo)
    assert repo.series.title in text
    assert repo.series.franchise_type.value in text
    assert "char-archivist" in text
    assert "[Episodes](episodes/README.md)" in text
    assert "[Bible](bible/README.md)" in text
    assert "[Board](BOARD.md)" in text


def test_render_board_orders_by_stage_and_names_next_action(repo: SeriesRepo) -> None:
    new_episode(repo, 1, 1)
    new_episode(repo, 1, 2)
    repo.invalidate()

    text = render_board(repo)
    assert "write the premise" in text
    assert "drama brief S01E01 --stage premise" in text


# ------------------------------------------------------------------------------ render_all


def test_render_all_includes_every_season_index(repo: SeriesRepo) -> None:
    new_season(repo, 1, episode_count=2)
    new_season(repo, 2, episode_count=2)
    repo.invalidate()

    mapping = render_all(repo)
    assert repo.series_dir / "README.md" in mapping
    assert repo.episodes_dir / "README.md" in mapping
    assert repo.bible_dir / "README.md" in mapping
    assert repo.series_dir / "BOARD.md" in mapping
    assert repo.episodes_dir / "season-01.md" in mapping
    assert repo.episodes_dir / "season-02.md" in mapping
    assert _all_generated(mapping)


def test_render_all_on_empty_series_still_returns_core_indexes(repo: SeriesRepo) -> None:
    mapping = render_all(repo)
    assert repo.series_dir / "README.md" in mapping
    assert repo.episodes_dir / "README.md" in mapping
    assert repo.bible_dir / "README.md" in mapping
    assert repo.series_dir / "BOARD.md" in mapping
    assert not any(str(p).endswith("season-01.md") for p in mapping)


# --------------------------------------------------------------------------- write_indexes


def test_write_indexes_writes_every_path_it_returns(repo: SeriesRepo) -> None:
    new_season(repo, 1, episode_count=2)
    repo.invalidate()

    paths = write_indexes(repo)
    assert paths == sorted(paths)
    assert len(paths) >= 5

    for path in paths:
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert content.startswith(GENERATED_HEADER)


def test_write_indexes_matches_render_all(repo: SeriesRepo) -> None:
    new_season(repo, 3, episode_count=2)
    repo.invalidate()

    mapping = render_all(repo)
    paths = write_indexes(repo)
    assert set(paths) == set(mapping.keys())
    for path in paths:
        assert path.read_text(encoding="utf-8") == mapping[path]
