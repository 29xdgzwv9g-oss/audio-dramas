"""`series/<id>/episodes/<SxxEyy>/episode.yaml` — the authoritative episode record.

This file is the single source of truth for an episode's state. Indexes and boards are
generated from it, never maintained alongside it.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import EndingType, EscalationShape, Performer, Stage

EPISODE_ID_RE = re.compile(r"^S(\d{2,})E(\d{2,})$")


def parse_episode_id(episode_id: str) -> tuple[int, int]:
    m = EPISODE_ID_RE.match(episode_id)
    if not m:
        raise ValueError(f"malformed episode id {episode_id!r}; expected e.g. S01E04")
    return int(m.group(1)), int(m.group(2))


def format_episode_id(season: int, episode: int) -> str:
    return f"S{season:02d}E{episode:02d}"


class StoryDNA(BaseModel):
    """Hero, goal, obstacle, stakes. A storyline missing any of the four is not a story."""

    model_config = ConfigDict(extra="forbid")

    hero: str
    goal: str
    obstacle: str
    stakes: str


class Storyline(BaseModel):
    """One thread through the fifteen beats.

    Ensemble episodes break each storyline separately and weave them where they
    intersect, so beats are tracked per storyline rather than per episode.
    """

    model_config = ConfigDict(extra="forbid")

    letter: str
    dna: StoryDNA
    cast: list[str] = Field(default_factory=list)
    #: beat id -> one-sentence description.
    beats: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _letter_valid(self) -> "Storyline":
        if self.letter not in {"A", "B", "C", "D"}:
            raise ValueError(f"storyline letter must be A-D, got {self.letter!r}")
        return self


class CastEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: str
    speaking: bool = True
    performer: Performer = Performer.AI


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")

    stage: Stage
    by: str
    at: str
    note: str = ""


class LedgerCell(BaseModel):
    """The episode's coordinates in the premise space. See framework/story-engines.yaml."""

    model_config = ConfigDict(extra="forbid")

    story_engine: str
    pairing: list[str] = Field(default_factory=list)
    primary_location: str
    escalation_shape: EscalationShape
    theme_facet: str
    ending_type: EndingType
    #: Shape of the cold open. Rotated but not part of `key()`: uniqueness is about the story,
    #: while opening shape is about texture, and texture only needs to avoid consecutive repeats.
    cold_open_shape: str | None = None

    @model_validator(mode="after")
    def _sort_pairing(self) -> "LedgerCell":
        object.__setattr__(self, "pairing", sorted(self.pairing))
        return self

    def key(self) -> str:
        """The uniqueness key. Engine, pairing and ending together must never repeat."""
        return "|".join(
            [self.story_engine, ",".join(self.pairing), self.ending_type.value]
        )


class Episode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    episode_id: str
    season: int
    episode: int
    title: str = ""
    stage: Stage = Stage.SLOTTED
    logline: str = ""

    #: True when the episode can be heard in any order: it may only rely on canon
    #: established before this season, and must restore the reset contract by its end.
    standalone: bool = True
    #: Season-arc beat ids this episode advances. Non-empty implies not standalone.
    arc_beats: list[str] = Field(default_factory=list)
    #: Thread ids this episode touches.
    threads: list[str] = Field(default_factory=list)

    cell: LedgerCell | None = None

    cast: list[CastEntry] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    storylines: list[Storyline] = Field(default_factory=list)

    runtime_target_minutes: int | None = None
    approvals: list[Approval] = Field(default_factory=list)
    notes: str = ""

    @model_validator(mode="after")
    def _id_matches_numbers(self) -> "Episode":
        season, episode = parse_episode_id(self.episode_id)
        if (season, episode) != (self.season, self.episode):
            raise ValueError(
                f"episode_id {self.episode_id!r} disagrees with season={self.season} "
                f"episode={self.episode}"
            )
        return self

    @model_validator(mode="after")
    def _arc_episodes_are_not_standalone(self) -> "Episode":
        if self.arc_beats and self.standalone:
            raise ValueError(
                f"{self.episode_id} advances arc beats {self.arc_beats} but is marked "
                "standalone; an episode that moves the season arc creates ordering debt"
            )
        return self

    def approval_for(self, stage: Stage) -> Approval | None:
        for a in self.approvals:
            if a.stage is stage:
                return a
        return None

    def speaking_cast(self) -> list[str]:
        return [c.character_id for c in self.cast if c.speaking]

    def storyline(self, letter: str) -> Storyline | None:
        for s in self.storylines:
            if s.letter == letter:
                return s
        return None
