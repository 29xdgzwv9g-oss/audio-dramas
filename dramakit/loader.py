"""Loading and locating everything in a series directory.

`SeriesRepo` is the access layer every other module builds on: the parser, validator,
context-pack builder, exporter and CLI all take one. Nothing else walks the tree.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from .errors import RepoError
from .io import load_model, write_yaml
from .schemas import (
    Character,
    CharacterRole,
    ContinuityDelta,
    Endgame,
    Episode,
    Fact,
    Faction,
    InvariantFile,
    Location,
    Performer,
    Pronunciation,
    SeasonArc,
    Series,
    SeriesArc,
    Stage,
    ThreadFile,
    UsageLedger,
    parse_episode_id,
)

EPISODE_DIR_RE = re.compile(r"^S\d{2,}E\d{2,}$")
SEASON_ARC_RE = re.compile(r"^season-(\d{2,})\.arc\.yaml$")

#: Episode file names, by pipeline stage.
TRUTH_FILE = "05-truth.md"
PREMISE_FILE = "10-premise.md"
BEATS_FILE = "20-beats.md"
#: Thin voice packet for the episode's speakers. Optional; included in writing packs when present.
VOICE_EXCERPTS_FILE = "15-voice-excerpts.md"
SCENES_FILE = "30-scenes.md"
SCRIPT_FILE = "40-script.audio.md"
SUMMARY_FILE = "50-summary.md"
DELTA_FILE = "60-continuity.delta.yaml"
EPISODE_META_FILE = "episode.yaml"
BUILD_DIR = "build"


def find_repo_root(start: Path | None = None) -> Path:
    """Walk upward for the directory holding `framework/` and `series/`."""
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "framework").is_dir() and (candidate / "series").is_dir():
            return candidate
    raise RepoError(
        f"no drama repository found at or above {current}: expected framework/ and series/"
    )


def list_series_ids(root: Path) -> list[str]:
    series_root = root / "series"
    if not series_root.is_dir():
        return []
    return sorted(
        p.name
        for p in series_root.iterdir()
        if p.is_dir() and (p / "series.yaml").exists()
    )


def resolve_series_dir(root: Path, series_id: str | None = None) -> Path:
    """Locate a series directory, defaulting to the only one if there is exactly one."""
    ids = list_series_ids(root)
    if not ids:
        raise RepoError(f"no series found under {root / 'series'}")
    if series_id is None:
        if len(ids) > 1:
            raise RepoError(
                f"repository holds several series ({', '.join(ids)}); name one explicitly"
            )
        series_id = ids[0]
    path = root / "series" / series_id
    if not (path / "series.yaml").exists():
        raise RepoError(f"no series.yaml in {path}")
    return path


@dataclass
class SeriesRepo:
    root: Path
    series_dir: Path
    series: Series
    _episode_cache: dict[str, Episode] = field(default_factory=dict, repr=False)

    # ---------------------------------------------------------------- construction

    @classmethod
    def load(cls, series_dir: Path, root: Path | None = None) -> "SeriesRepo":
        series_dir = series_dir.resolve()
        root = (root or find_repo_root(series_dir)).resolve()
        series = load_model(series_dir / "series.yaml", Series)
        return cls(root=root, series_dir=series_dir, series=series)

    @classmethod
    def discover(cls, series_id: str | None = None, start: Path | None = None) -> "SeriesRepo":
        root = find_repo_root(start)
        return cls.load(resolve_series_dir(root, series_id), root=root)

    # ---------------------------------------------------------------------- paths

    @property
    def bible_dir(self) -> Path:
        return self.series_dir / "bible"

    @property
    def canon_dir(self) -> Path:
        return self.series_dir / "canon"

    @property
    def arcs_dir(self) -> Path:
        return self.series_dir / "arcs"

    @property
    def episodes_dir(self) -> Path:
        return self.series_dir / "episodes"

    def episode_dir(self, episode_id: str) -> Path:
        return self.episodes_dir / episode_id

    def episode_file(self, episode_id: str, name: str) -> Path:
        return self.episode_dir(episode_id) / name

    def script_path(self, episode_id: str) -> Path:
        return self.episode_file(episode_id, SCRIPT_FILE)

    def build_dir(self, episode_id: str) -> Path:
        return self.episode_dir(episode_id) / BUILD_DIR

    def season_arc_path(self, season: int) -> Path:
        return self.arcs_dir / f"season-{season:02d}.arc.yaml"

    # ------------------------------------------------------------------- entities

    @cached_property
    def characters(self) -> dict[str, Character]:
        out: dict[str, Character] = {}
        directory = self.bible_dir / "characters"
        if directory.is_dir():
            # Recurse so one-episode guests can live under characters/guests/ without
            # a second loader path. A guest the parser cannot resolve will not parse.
            for path in sorted(directory.rglob("*.yaml")):
                character = load_model(path, Character)
                out[character.character_id] = character
        return out

    @cached_property
    def locations(self) -> dict[str, Location]:
        out: dict[str, Location] = {}
        directory = self.bible_dir / "locations"
        if directory.is_dir():
            for path in sorted(directory.glob("*.yaml")):
                location = load_model(path, Location)
                out[location.location_id] = location
        return out

    @cached_property
    def factions(self) -> dict[str, Faction]:
        out: dict[str, Faction] = {}
        directory = self.bible_dir / "factions"
        if directory.is_dir():
            for path in sorted(directory.glob("*.yaml")):
                faction = load_model(path, Faction)
                out[faction.faction_id] = faction
        return out

    @cached_property
    def pronunciation(self) -> Pronunciation:
        path = self.bible_dir / "pronunciation.yaml"
        return load_model(path, Pronunciation) if path.exists() else Pronunciation()

    def lead(self) -> Character:
        cid = self.series.lead_character_id
        try:
            return self.characters[cid]
        except KeyError as exc:
            raise RepoError(
                f"series.lead_character_id {cid!r} has no file in bible/characters/"
            ) from exc

    def human_performed(self) -> list[Character]:
        """Characters a human performs. Empty for an entirely synthesised cast."""
        return [c for c in self.characters.values() if c.performer is Performer.HUMAN]

    def narrator(self) -> Character:
        cid = self.series.narration.narrator_character_id
        try:
            return self.characters[cid]
        except KeyError as exc:
            raise RepoError(
                f"series.narration.narrator_character_id {cid!r} has no file in "
                "bible/characters/"
            ) from exc

    def main_cast(self) -> list[Character]:
        return [
            c
            for c in self.characters.values()
            if c.role in {CharacterRole.LEAD, CharacterRole.MAIN}
        ]

    @cached_property
    def _speaker_index(self) -> dict[str, str]:
        """Upper-cased display names and aliases to character ids.

        Two characters sharing a display name makes every script tag using it
        unresolvable, so this is a hard failure rather than a validator finding.
        """
        index: dict[str, str] = {}
        collisions: dict[str, list[str]] = {}
        for character in sorted(self.characters.values(), key=lambda c: c.character_id):
            for name in character.display_names():
                if name in index:
                    collisions.setdefault(name, [index[name]]).append(character.character_id)
                    continue
                index[name] = character.character_id
        if collisions:
            detail = "; ".join(
                f"{name!r} used by {', '.join(ids)}" for name, ids in sorted(collisions.items())
            )
            raise RepoError(
                f"characters in {self.bible_dir / 'characters'} share display names, which makes "
                f"script speaker tags unresolvable: {detail}"
            )
        return index

    def resolve_speaker(self, tag: str) -> str | None:
        return self._speaker_index.get(tag.strip().upper())

    # ---------------------------------------------------------------------- canon

    @cached_property
    def invariants(self) -> InvariantFile:
        path = self.canon_dir / "invariants.yaml"
        return load_model(path, InvariantFile) if path.exists() else InvariantFile()

    @cached_property
    def threads(self) -> ThreadFile:
        path = self.canon_dir / "threads.yaml"
        return load_model(path, ThreadFile) if path.exists() else ThreadFile()

    @cached_property
    def ledger(self) -> UsageLedger:
        path = self.canon_dir / "ledger.usage.yaml"
        return load_model(path, UsageLedger) if path.exists() else UsageLedger()

    @cached_property
    def endgame(self) -> Endgame | None:
        path = self.arcs_dir / "endgame.yaml"
        return load_model(path, Endgame) if path.exists() else None

    @cached_property
    def series_arc(self) -> SeriesArc | None:
        path = self.arcs_dir / "series-arc.yaml"
        return load_model(path, SeriesArc) if path.exists() else None

    def season_arc(self, season: int) -> SeasonArc | None:
        path = self.season_arc_path(season)
        return load_model(path, SeasonArc) if path.exists() else None

    def season_arcs(self) -> list[SeasonArc]:
        if not self.arcs_dir.is_dir():
            return []
        arcs = []
        for path in sorted(self.arcs_dir.iterdir()):
            if SEASON_ARC_RE.match(path.name):
                arcs.append(load_model(path, SeasonArc))
        return sorted(arcs, key=lambda a: a.season)

    def delta(self, episode_id: str) -> ContinuityDelta | None:
        path = self.episode_file(episode_id, DELTA_FILE)
        return load_model(path, ContinuityDelta) if path.exists() else None

    def deltas(self, *, before_episode: str | None = None, accepted_only: bool = False) -> list[ContinuityDelta]:
        out = []
        for episode in self.episodes():
            if before_episode is not None and parse_episode_id(episode.episode_id) >= parse_episode_id(before_episode):
                continue
            if accepted_only and (
                episode.stage.order() < Stage.LOCKED.order()
                or episode.approval_for(Stage.LOCKED) is None
            ):
                continue
            delta = self.delta(episode.episode_id)
            if delta is not None:
                out.append(delta)
        return out

    def facts(self, *, before_episode: str | None = None, accepted_only: bool = False) -> list[Fact]:
        """Every canonical fact, with superseded ones removed."""
        facts: list[Fact] = []
        superseded: set[str] = set()
        for delta in self.deltas(before_episode=before_episode, accepted_only=accepted_only):
            facts.extend(delta.facts_added)
            superseded.update(delta.facts_superseded)
            superseded.update(f.supersedes for f in delta.facts_added if f.supersedes)
        return [f for f in facts if f.fact_id not in superseded]

    def facts_for_entities(self, entities: set[str], *, before_episode: str | None = None, accepted_only: bool = False) -> list[Fact]:
        """Facts touching any of `entities`. Context packs filter, never dump."""
        return [f for f in self.facts(before_episode=before_episode, accepted_only=accepted_only) if entities.intersection(f.entities)]

    def stable_facts(self, before_season: int) -> list[Fact]:
        """Facts a standalone episode may rely on: established in an earlier season."""
        out = []
        for fact in self.facts():
            try:
                season, _ = parse_episode_id(fact.established_in)
            except ValueError:
                continue
            if season < before_season:
                out.append(fact)
        return out

    # -------------------------------------------------------------------- episodes

    def episode_ids(self) -> list[str]:
        if not self.episodes_dir.is_dir():
            return []
        return sorted(
            p.name
            for p in self.episodes_dir.iterdir()
            if p.is_dir() and EPISODE_DIR_RE.match(p.name)
        )

    def episode(self, episode_id: str) -> Episode:
        if episode_id not in self._episode_cache:
            path = self.episode_file(episode_id, EPISODE_META_FILE)
            if not path.exists():
                raise RepoError(f"no episode {episode_id} in {self.episodes_dir}")
            self._episode_cache[episode_id] = load_model(path, Episode)
        return self._episode_cache[episode_id]

    def episodes(self, season: int | None = None) -> list[Episode]:
        out = [self.episode(eid) for eid in self.episode_ids()]
        if season is not None:
            out = [e for e in out if e.season == season]
        return out

    def seasons(self) -> list[int]:
        return sorted({e.season for e in self.episodes()})

    def previous_episodes(self, episode_id: str, count: int) -> list[Episode]:
        """The `count` episodes immediately before this one, in broadcast order."""
        ids = self.episode_ids()
        if episode_id not in ids:
            return []
        index = ids.index(episode_id)
        window = ids[max(0, index - count) : index]
        return [self.episode(eid) for eid in window]

    def episodes_at_stage(self, stage: Stage) -> list[Episode]:
        return [e for e in self.episodes() if e.stage is stage]

    def summary(self, episode_id: str) -> str | None:
        path = self.episode_file(episode_id, SUMMARY_FILE)
        return path.read_text(encoding="utf-8") if path.exists() else None

    # ----------------------------------------------------------------- persistence

    def save_episode(self, episode: Episode) -> Path:
        path = self.episode_file(episode.episode_id, EPISODE_META_FILE)
        write_yaml(path, episode)
        self._episode_cache[episode.episode_id] = episode
        return path

    def save_ledger(self, ledger: UsageLedger) -> Path:
        path = self.canon_dir / "ledger.usage.yaml"
        write_yaml(path, ledger)
        self.__dict__.pop("ledger", None)
        return path

    def save_threads(self, threads: ThreadFile) -> Path:
        path = self.canon_dir / "threads.yaml"
        write_yaml(path, threads)
        self.__dict__.pop("threads", None)
        return path

    def save_season_arc(self, arc: SeasonArc) -> Path:
        path = self.season_arc_path(arc.season)
        write_yaml(path, arc)
        return path

    def invalidate(self) -> None:
        """Drop cached reads. Call after writing files through anything but this class."""
        self._episode_cache.clear()
        for name in (
            "characters",
            "locations",
            "factions",
            "pronunciation",
            "invariants",
            "threads",
            "ledger",
            "endgame",
            "series_arc",
            "_speaker_index",
        ):
            self.__dict__.pop(name, None)
