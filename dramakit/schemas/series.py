"""Series-level configuration: `series/<id>/series.yaml`."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import ChangeCategory, FranchiseType, LineKind


class Band(BaseModel):
    """An inclusive floating-point range, used for word-share targets."""

    model_config = ConfigDict(extra="forbid")

    min: float
    max: float

    @model_validator(mode="after")
    def _ordered(self) -> "Band":
        if self.min > self.max:
            raise ValueError(f"band min ({self.min}) exceeds max ({self.max})")
        return self

    def contains(self, value: float) -> bool:
        return self.min <= value <= self.max


class IntBand(BaseModel):
    model_config = ConfigDict(extra="forbid")

    min: int
    max: int

    @model_validator(mode="after")
    def _ordered(self) -> "IntBand":
        if self.min > self.max:
            raise ValueError(f"band min ({self.min}) exceeds max ({self.max})")
        return self

    def contains(self, value: int) -> bool:
        return self.min <= value <= self.max


class FormatConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    runtime_target_minutes: int = 25
    runtime_tolerance_pct: float = 15.0
    cold_open: bool = True
    tag: bool = True
    scene_count: IntBand = Field(default_factory=lambda: IntBand(min=12, max=17))
    episodes_per_season: int = 12


class NarrationConfig(BaseModel):
    """How narration works for this series.

    See ``framework/narration-doctrine.md``. The defaults encode the recommended
    configuration: a synthesised narrator carrying exposition in third-person past
    tense, plus a rationed first-person interior channel performed by the human.
    """

    model_config = ConfigDict(extra="forbid")

    narrator_character_id: str
    narrator_person: str = "third"
    narrator_tense: str = "past"
    narrator_knows_outcome: bool = True
    #: Who the narrator is speaking to, and why they are recounting this.
    narrator_stance: str = ""

    narration_word_share: Band = Field(default_factory=lambda: Band(min=0.25, max=0.40))
    interior_word_share: Band = Field(default_factory=lambda: Band(min=0.0, max=0.15))
    max_narration_block_words: int = 120
    max_interior_block_words: int = 25
    #: Beats during which an over-long narration block is tolerated.
    long_block_exempt_beats: list[str] = Field(
        default_factory=lambda: ["dark_night_of_the_soul"]
    )
    #: Ceiling on narration as a fraction of any single act's words. Catches front-loading,
    #: which the whole-episode share cannot see.
    max_act_narration_share: float = 0.55

    @model_validator(mode="after")
    def _person_and_tense(self) -> "NarrationConfig":
        if self.narrator_person not in {"first", "second", "third"}:
            raise ValueError("narrator_person must be first, second or third")
        if self.narrator_tense not in {"past", "present"}:
            raise ValueError("narrator_tense must be past or present")
        return self


class HumanPerformer(BaseModel):
    """A human in the cast. Optional: a series may be performed entirely by synthesis."""

    model_config = ConfigDict(extra="forbid")

    performer_id: str = "human"
    #: The character this person plays.
    character_id: str
    #: Which line kinds they record.
    records: list[LineKind] = Field(
        default_factory=lambda: [LineKind.DIALOGUE, LineKind.INTERIOR]
    )


class VoiceBudget(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_ai_voices_per_episode: int = 5
    max_speaking_roles_per_episode: int = 7
    max_speakers_per_scene: int = 4
    max_cross_performer_interruptions: int = 4


class ResetContract(BaseModel):
    """What carries between episodes and what does not.

    This is the transformation machine written down. ``persists`` is the accumulating
    state a standalone episode may still reference; ``resets`` must be restored by each
    standalone episode's Final Image.
    """

    model_config = ConfigDict(extra="forbid")

    persists: list[str] = Field(default_factory=list)
    resets: list[str] = Field(default_factory=list)


class ChangeBudget(BaseModel):
    """Per-season cap on permanent change.

    Exists because an unconstrained generative writer escalates: without a budget the
    premise is spent by the second season and there is nothing left to reset to.
    """

    model_config = ConfigDict(extra="forbid")

    relationship_changes: int = 2
    #: Changes to a character's job, standing or circumstances.
    status_changes: int = 2
    new_recurring_characters: int = 1
    permanent_world_changes: int = 1
    character_deaths: int = 0

    def cap_for(self, category: ChangeCategory) -> int:
        return {
            ChangeCategory.RELATIONSHIP: self.relationship_changes,
            ChangeCategory.STATUS: self.status_changes,
            ChangeCategory.WORLD: self.permanent_world_changes,
            ChangeCategory.DEATH: self.character_deaths,
        }[category]


class WordsPerMinute(BaseModel):
    """Speech-rate constants used to estimate runtime. Tuned by `drama calibrate`."""

    model_config = ConfigDict(extra="forbid")

    narration: float = 150.0
    dialogue: float = 135.0
    interior: float = 140.0
    #: Seconds added per sound or music cue, for pacing headroom.
    seconds_per_cue: float = 2.0


class DedupeConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    #: Trigram Jaccard similarity above which a new logline is rejected.
    logline_similarity_threshold: float = 0.42
    #: How many prior episodes' pairings are excluded from reuse.
    pairing_cooldown: int = 2


class Series(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    series_id: str
    title: str
    status: str = "planning"
    logline: str = ""
    theme: str = ""
    #: Faces of the theme, rotated across episodes. See framework/story-engines.yaml.
    theme_facets: list[str] = Field(default_factory=list)

    franchise_type: FranchiseType
    secondary_franchise_type: FranchiseType | None = None
    stc_genre: str | None = None

    influences: list[str] = Field(default_factory=list)

    #: The protagonist. Who *performs* them is a separate question: see `human`.
    lead_character_id: str
    format: FormatConfig = Field(default_factory=FormatConfig)
    narration: NarrationConfig
    #: The human performer, when there is one. None means an entirely synthesised cast.
    human: HumanPerformer | None = None
    voice_budget: VoiceBudget = Field(default_factory=VoiceBudget)
    reset_contract: ResetContract = Field(default_factory=ResetContract)
    default_change_budget: ChangeBudget = Field(default_factory=ChangeBudget)
    wpm: WordsPerMinute = Field(default_factory=WordsPerMinute)
    dedupe: DedupeConfig = Field(default_factory=DedupeConfig)

    #: Phrases the linter rejects anywhere in a script. Seeded with common generated-prose tells.
    banned_phrases: list[str] = Field(default_factory=list)
    #: Modern idiom and therapy/corporate register that breaks a period-flavoured house voice.
    banned_register: list[str] = Field(default_factory=list)

    #: Token budget for an assembled context pack.
    context_token_budget: int = 25_000

    @property
    def narrator_is_lead(self) -> bool:
        """True when the protagonist narrates, in first person.

        This is a writing decision — whose head the show lives in — and is independent of who
        performs the narration. See ``framework/narration-doctrine.md``.
        """
        return self.narration.narrator_character_id == self.lead_character_id

    @property
    def has_human_performer(self) -> bool:
        return self.human is not None

    def records_for(self, character_id: str) -> list[LineKind] | None:
        """Line kinds a human records for this character, or None if nobody does."""
        if self.human is not None and self.human.character_id == character_id:
            return self.human.records
        return None
