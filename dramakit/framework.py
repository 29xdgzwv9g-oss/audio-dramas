"""Access to the series-agnostic method files under `framework/`.

The beat sheets, franchise types and premise taxonomy are data, not code, so that the
method can be corrected or tuned without touching the tooling.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import RepoError
from .io import read_yaml


@dataclass(frozen=True)
class BeatDef:
    id: str
    order: int
    name: str
    pillar: bool
    purpose: str
    #: Episode scale only.
    single_scene: bool | None = None
    act: str | None = None
    target_pct: float | None = None
    required_for_a_story: bool = False
    audio_note: str = ""
    #: Season and series scales only.
    at_pct: float | None = None


@dataclass(frozen=True)
class ActDef:
    id: str
    name: str
    start_pct: float
    end_pct: float
    ends_on: str | None = None
    note: str = ""


@dataclass(frozen=True)
class BeatSheet:
    scale: str
    name: str
    beats: tuple[BeatDef, ...]
    acts: tuple[ActDef, ...]
    raw: dict[str, Any]

    def beat_ids(self) -> list[str]:
        return [b.id for b in self.beats]

    def pillar_ids(self) -> list[str]:
        return [b.id for b in self.beats if b.pillar]

    def single_scene_ids(self) -> list[str]:
        return [b.id for b in self.beats if b.single_scene]

    def required_ids(self) -> list[str]:
        return [b.id for b in self.beats if b.required_for_a_story]

    def act_ids(self) -> list[str]:
        return [a.id for a in self.acts]

    def by_id(self, beat_id: str) -> BeatDef | None:
        for b in self.beats:
            if b.id == beat_id:
                return b
        return None

    def act_of(self, beat_id: str) -> str | None:
        beat = self.by_id(beat_id)
        return beat.act if beat else None

    def resolve_to_episodes(self, episode_count: int) -> dict[str, int]:
        """Map season-scale beats onto concrete episode numbers.

        `at_pct` is a fraction of the season so a sheet works for any episode count.
        """
        resolved: dict[str, int] = {}
        for beat in self.beats:
            if beat.at_pct is None:
                continue
            number = round(beat.at_pct * (episode_count - 1)) + 1
            resolved[beat.id] = max(1, min(episode_count, number))
        return resolved


@dataclass(frozen=True)
class StoryEngines:
    """The premise-space axes from `framework/story-engines.yaml`."""

    raw: dict[str, Any]

    def axis_values(self, axis: str) -> list[str]:
        axes = self.raw.get("axes", {})
        node = axes.get(axis) or {}
        return [v["id"] for v in node.get("values", [])]

    @property
    def story_engines(self) -> list[str]:
        return self.axis_values("story_engine")

    @property
    def escalation_shapes(self) -> list[str]:
        return self.axis_values("escalation_shape")

    @property
    def ending_types(self) -> list[str]:
        return self.axis_values("ending_type")

    def selection_rules(self) -> list[str]:
        return list((self.raw.get("selection_rule") or {}).get("steps", []))


def framework_dir(root: Path) -> Path:
    path = root / "framework"
    if not path.is_dir():
        raise RepoError(f"no framework/ directory under {root}")
    return path


def _load_sheet(path: Path) -> BeatSheet:
    data = read_yaml(path)
    beats = tuple(
        BeatDef(
            id=b["id"],
            order=b["order"],
            name=b["name"],
            pillar=bool(b.get("pillar", False)),
            purpose=str(b.get("purpose", "")).strip(),
            single_scene=b.get("single_scene"),
            act=b.get("act"),
            target_pct=b.get("target_pct"),
            required_for_a_story=bool(b.get("required_for_a_story", False)),
            audio_note=str(b.get("audio_note", "")).strip(),
            at_pct=b.get("at_pct") if "at_pct" in b else b.get("at_season_pct"),
        )
        for b in data.get("beats", [])
    )
    acts = tuple(
        ActDef(
            id=a["id"],
            name=a["name"],
            start_pct=float(a["start_pct"]),
            end_pct=float(a["end_pct"]),
            ends_on=a.get("ends_on"),
            note=str(a.get("note", "")).strip(),
        )
        for a in data.get("acts", [])
    )
    return BeatSheet(
        scale=data.get("scale", ""),
        name=data.get("name", path.stem),
        beats=beats,
        acts=acts,
        raw=data,
    )


@functools.lru_cache(maxsize=None)
def load_episode_beats(root: Path) -> BeatSheet:
    return _load_sheet(framework_dir(root) / "stc-tv" / "beats.episode.yaml")


@functools.lru_cache(maxsize=None)
def load_season_beats(root: Path) -> BeatSheet:
    return _load_sheet(framework_dir(root) / "stc-tv" / "beats.season.yaml")


@functools.lru_cache(maxsize=None)
def load_series_beats(root: Path) -> BeatSheet:
    return _load_sheet(framework_dir(root) / "stc-tv" / "beats.series.yaml")


@functools.lru_cache(maxsize=None)
def load_franchise_types(root: Path) -> dict[str, Any]:
    data = read_yaml(framework_dir(root) / "stc-tv" / "franchise-types.yaml")
    return {t["id"]: t for t in data.get("types", [])}


@functools.lru_cache(maxsize=None)
def load_story_engines(root: Path) -> StoryEngines:
    return StoryEngines(read_yaml(framework_dir(root) / "story-engines.yaml"))


def read_doc(root: Path, relative: str) -> str:
    """Read a framework prose document, e.g. `narration-doctrine.md`."""
    path = framework_dir(root) / relative
    if not path.exists():
        raise RepoError(f"framework document not found: {path}")
    return path.read_text(encoding="utf-8")
