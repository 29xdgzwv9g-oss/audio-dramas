"""Controlled vocabularies shared across the data model."""

from __future__ import annotations

from enum import Enum


class Stage(str, Enum):
    """Where an episode sits in the production pipeline.

    Order is meaningful: `Stage.order()` is used to decide whether a transition is
    forward, backward, or a no-op.
    """

    SLOTTED = "slotted"
    PREMISED = "premised"
    BEATED = "beated"
    OUTLINED = "outlined"
    DRAFTED = "drafted"
    VOICED = "voiced"
    LOGGED = "logged"
    LOCKED = "locked"
    RECORDED = "recorded"
    MIXED = "mixed"

    @classmethod
    def sequence(cls) -> list["Stage"]:
        return [
            cls.SLOTTED,
            cls.PREMISED,
            cls.BEATED,
            cls.OUTLINED,
            cls.DRAFTED,
            cls.VOICED,
            cls.LOGGED,
            cls.LOCKED,
            cls.RECORDED,
            cls.MIXED,
        ]

    def order(self) -> int:
        return self.sequence().index(self)

    def next(self) -> "Stage | None":
        seq = self.sequence()
        i = seq.index(self)
        return seq[i + 1] if i + 1 < len(seq) else None


#: Stages that may not be entered without a matching entry in ``Episode.approvals``.
GATED_STAGES: frozenset[Stage] = frozenset({Stage.PREMISED, Stage.LOCKED})


class FranchiseType(str, Enum):
    """The eight story engines from *Save the Cat! Writes for TV*."""

    TRAPPED_TOGETHER = "trapped_together"
    BLANK_OF_THE_WEEK = "blank_of_the_week"
    PERSON_WITH_A_PLAN = "person_with_a_plan"
    SEASON_LONG_PROBLEM = "season_long_problem"
    WHYDUNIT = "whydunit"
    IM_NO_FOOL = "im_no_fool"
    BUDDY_LOVE = "buddy_love"
    MAD_MAD_WORLD = "mad_mad_world"


class LineKind(str, Enum):
    NARRATION = "narration"
    INTERIOR = "interior"
    DIALOGUE = "dialogue"
    SFX = "sfx"
    MUSIC = "music"
    AMBIENCE = "ambience"
    SILENCE = "silence"

    def is_spoken(self) -> bool:
        return self in {LineKind.NARRATION, LineKind.INTERIOR, LineKind.DIALOGUE}


class Performer(str, Enum):
    HUMAN = "human"
    AI = "ai"


class CharacterRole(str, Enum):
    LEAD = "lead"
    NARRATOR = "narrator"
    MAIN = "main"
    RECURRING = "recurring"
    GUEST = "guest"


class EntityStatus(str, Enum):
    ACTIVE = "active"
    DORMANT = "dormant"
    RETIRED = "retired"


class EndingType(str, Enum):
    WIN = "win"
    LOSE = "lose"
    WASH = "wash"
    IRONIC_WIN = "ironic_win"
    PYRRHIC = "pyrrhic"
    DEFERRED = "deferred"


class EscalationShape(str, Enum):
    SNOWBALL = "snowball"
    BOOMERANG = "boomerang"
    SPIRAL = "spiral"
    DOMINOES = "dominoes"
    PRESSURE_COOKER = "pressure_cooker"
    UNRAVELLING = "unravelling"


class ThreadScope(str, Enum):
    EPISODE = "episode"
    SEASON = "season"
    SERIES = "series"


class ThreadStatus(str, Enum):
    OPEN = "open"
    ADVANCING = "advancing"
    DORMANT = "dormant"
    CLOSED = "closed"
    ABANDONED = "abandoned"


class InvariantKind(str, Enum):
    #: Must hold for the entire run.
    ALWAYS = "always"
    #: Must never happen.
    NEVER = "never"
    #: Must not happen before ``until_season``.
    NOT_BEFORE = "not_before"


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"


class ChangeCategory(str, Enum):
    """What kind of permanent change a continuity delta recorded.

    The change budget caps each category separately. Without the category the budgets can
    only be checked as a lump sum, which lets an overspend in one kind be absorbed by an
    unspent allowance in another — and `character_deaths: 0` stops meaning anything.
    """

    RELATIONSHIP = "relationship"
    #: A character's job, standing or circumstances.
    STATUS = "status"
    WORLD = "world"
    DEATH = "death"


class TimeOfDay(str, Enum):
    DAWN = "dawn"
    MORNING = "morning"
    DAY = "day"
    DUSK = "dusk"
    NIGHT = "night"
    LATE = "late"


class CueKind(str, Enum):
    SFX = "sfx"
    MUSIC = "music"
    AMBIENCE = "ambience"
