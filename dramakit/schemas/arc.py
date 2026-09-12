"""Arc files under `series/<id>/arcs/`."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import ThreadScope, ThreadStatus
from .series import ChangeBudget


class ArcBeat(BaseModel):
    model_config = ConfigDict(extra="forbid")

    beat_id: str
    description: str
    #: Episode number within the season this beat is planned to land in. Resolved from the
    #: framework sheet's ``at_pct`` when a season is scaffolded, then editable.
    target_episode: int | None = None
    #: Season number, for series-scale beats.
    target_season: int | None = None
    status: str = "planned"
    #: Episodes that actually delivered it.
    delivered_in: list[str] = Field(default_factory=list)


class SeasonArc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    season: int
    title: str = ""
    premise: str = ""
    theme: str = ""
    episode_count: int = 12

    #: Fraction of episodes that advance the arc. Low density keeps episodes
    #: order-independent and keeps the ending compressible. See beats.season.yaml.
    arc_density: float = 0.25
    #: Arc crumbs a single episode may plant. A standalone episode can seed the season this way
    #: without incurring ordering debt; more than a couple and the crumbs outweigh the A-plot.
    crumbs_per_episode_max: int = 2
    change_budget: ChangeBudget = Field(default_factory=ChangeBudget)

    beats: list[ArcBeat] = Field(default_factory=list)
    threads_opened: list[str] = Field(default_factory=list)
    threads_closed: list[str] = Field(default_factory=list)

    approved_by: str | None = None
    approved_at: str | None = None

    @model_validator(mode="after")
    def _density_range(self) -> "SeasonArc":
        if not 0.0 <= self.arc_density <= 1.0:
            raise ValueError("arc_density must be between 0 and 1")
        return self

    def arc_episode_budget(self) -> int:
        """How many episodes may advance the arc, premiere and finale always included."""
        return max(2, round(self.episode_count * self.arc_density))


class SeriesArc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    title: str = ""
    premise: str = ""
    theme: str = ""
    planned_seasons: int = 10
    beats: list[ArcBeat] = Field(default_factory=list)
    #: Which facet of the lead's flaw each season erodes. Keyed by season number as a
    #: string. Without this a generative writer resolves the character early and then has
    #: nothing left to write.
    flaw_erosion_plan: dict[str, str] = Field(default_factory=dict)


class Thread(BaseModel):
    model_config = ConfigDict(extra="forbid")

    thread_id: str
    title: str
    scope: ThreadScope
    status: ThreadStatus = ThreadStatus.OPEN
    summary: str = ""
    opened_in: str | None = None
    #: Episode id or season number by which this should close.
    target_close: str | None = None
    advanced_in: list[str] = Field(default_factory=list)
    closed_in: str | None = None


class ThreadFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    threads: list[Thread] = Field(default_factory=list)

    def open_threads(self) -> list[Thread]:
        return [
            t
            for t in self.threads
            if t.status in {ThreadStatus.OPEN, ThreadStatus.ADVANCING, ThreadStatus.DORMANT}
        ]

    def by_id(self, thread_id: str) -> Thread | None:
        for t in self.threads:
            if t.thread_id == thread_id:
                return t
        return None


class EndgameStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order: int
    description: str
    #: Which season this step would occupy if the show landed now.
    season_offset: int = 0


class Endgame(BaseModel):
    """`arcs/endgame.yaml` — the always-current path to an ending.

    Maintained from the first season, not from the season you intend to end. A show that
    seeds mythology lightly can compress it into a conclusion on short notice, but only if
    the compression path is written down. Revise at every season boundary.
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    revised_at: str = ""
    revised_after_season: int = 0
    #: Seasons needed to land from the current position. Two or fewer, ideally one.
    seasons_to_land: int = 1
    steps: list[EndgameStep] = Field(default_factory=list)
    #: Thread ids that must be resolved to end.
    required_threads: list[str] = Field(default_factory=list)
    #: Thread ids that may be dropped without an audience noticing.
    abandonable_threads: list[str] = Field(default_factory=list)
    final_image: str = ""

    @model_validator(mode="after")
    def _landable(self) -> "Endgame":
        if self.seasons_to_land > 2:
            raise ValueError(
                "endgame must be landable within two seasons; a longer path is a plan to "
                "be cancelled mid-story"
            )
        return self
