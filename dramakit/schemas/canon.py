"""Canon files under `series/<id>/canon/`.

Canon is data, not prose. Two hundred episodes of markdown cannot be read by a model or
checked by a program; a fact table can be both.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import ChangeCategory, InvariantKind, Severity
from .episode import LedgerCell


class Invariant(BaseModel):
    """A rule no episode may break.

    The brake on the two failure modes of unattended generation: escalation, and quietly
    contradicting earlier episodes.
    """

    model_config = ConfigDict(extra="forbid")

    invariant_id: str
    rule: str
    kind: InvariantKind = InvariantKind.NEVER
    #: Required when kind is not_before.
    until_season: int | None = None
    severity: Severity = Severity.ERROR
    #: Substrings that, appearing in a continuity delta, suggest this rule was broken.
    tripwires: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _until_season_present(self) -> "Invariant":
        if self.kind is InvariantKind.NOT_BEFORE and self.until_season is None:
            raise ValueError(
                f"invariant {self.invariant_id!r} is not_before and needs until_season"
            )
        return self


class InvariantFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    invariants: list[Invariant] = Field(default_factory=list)


class Fact(BaseModel):
    """One canonical statement about the world.

    ``stable`` marks a fact as established before the current season and therefore safe
    for a standalone episode to rely on. Facts established this season are not stable,
    which is what makes order-independence checkable rather than aspirational.
    """

    model_config = ConfigDict(extra="forbid")

    fact_id: str
    statement: str
    entities: list[str] = Field(default_factory=list)
    established_in: str
    stable: bool = False
    supersedes: str | None = None


class CharacterChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: str
    change: str
    permanent: bool = False
    category: ChangeCategory = ChangeCategory.STATUS


class ContinuityDelta(BaseModel):
    """`<episode>/60-continuity.delta.yaml` — what an episode added to canon.

    Extracted from the finished script rather than written alongside it, so it records what
    the episode actually did.
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    episode_id: str
    facts_added: list[Fact] = Field(default_factory=list)
    facts_superseded: list[str] = Field(default_factory=list)
    threads_opened: list[str] = Field(default_factory=list)
    threads_advanced: list[str] = Field(default_factory=list)
    threads_closed: list[str] = Field(default_factory=list)
    character_changes: list[CharacterChange] = Field(default_factory=list)
    motifs_used: list[str] = Field(default_factory=list)
    gags_used: list[str] = Field(default_factory=list)
    new_recurring_characters: list[str] = Field(default_factory=list)
    #: Whether the reset contract was restored by the Final Image.
    reset_restored: bool = True

    def permanent_change_count(self) -> int:
        return sum(1 for c in self.character_changes if c.permanent)

    def permanent_changes_by_category(self) -> dict[ChangeCategory, int]:
        counts: dict[ChangeCategory, int] = {}
        for change in self.character_changes:
            if change.permanent:
                counts[change.category] = counts.get(change.category, 0) + 1
        return counts


class LedgerEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_id: str
    title: str = ""
    logline: str = ""
    cell: LedgerCell
    motifs: list[str] = Field(default_factory=list)
    gags: list[str] = Field(default_factory=list)


class UsageLedger(BaseModel):
    """`canon/ledger.usage.yaml` — what has already been used.

    The anti-repetition store. Without it the effective premise space of a fixed-cast show
    collapses to about a dozen episodes, endlessly re-skinned.
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    entries: list[LedgerEntry] = Field(default_factory=list)

    def used_cell_keys(self) -> set[str]:
        return {e.cell.key() for e in self.entries}

    def axis_counts(self, axis: str) -> dict[str, int]:
        """Usage counts for one axis of the premise space."""
        counts: dict[str, int] = {}
        for entry in self.entries:
            value = getattr(entry.cell, axis)
            if value is None:
                continue
            keys = value if isinstance(value, list) else [value]
            for key in keys:
                name = key.value if hasattr(key, "value") else str(key)
                counts[name] = counts.get(name, 0) + 1
        return counts

    def loglines(self) -> list[str]:
        return [e.logline for e in self.entries if e.logline]

    def recent(self, n: int) -> list[LedgerEntry]:
        return sorted(self.entries, key=lambda e: e.episode_id)[-n:] if n > 0 else []
