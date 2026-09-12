"""Character, location and faction files under `series/<id>/bible/`."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import CharacterRole, EntityStatus, Performer


class VoiceSpec(BaseModel):
    """Synthesis settings for a character. Stable for the life of the series."""

    model_config = ConfigDict(extra="forbid")

    provider: str
    voice_id: str
    settings: dict[str, float | int | str] = Field(default_factory=dict)
    notes: str = ""


class Speech(BaseModel):
    """How a character sounds on the page.

    Distinctness in audio comes from diction, rhythm and sentence length, which survive
    synthesis, rather than from accent, which mostly does not. ``never_says`` is the most
    effective single field here: a short list of words and registers the character avoids
    keeps a voice recognisable across hundreds of episodes.
    """

    model_config = ConfigDict(extra="forbid")

    diction: str = ""
    rhythm: str = ""
    sentence_length: str = ""
    verbal_tics: list[str] = Field(default_factory=list)
    signature_phrases: list[str] = Field(default_factory=list)
    never_says: list[str] = Field(default_factory=list)


class Character(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    character_id: str
    name: str
    aliases: list[str] = Field(default_factory=list)
    role: CharacterRole
    status: EntityStatus = EntityStatus.ACTIVE
    performer: Performer = Performer.AI

    concept: str = ""
    flaw: str = ""
    want: str = ""
    need: str = ""
    #: The mistaken belief that keeps producing bad decisions. The engine of the character.
    broken_compass: str = ""

    #: Season number (as a string key) to the movement intended that season. The
    #: transformation machine: real change each season, flaw never resolved.
    transformation_map: dict[str, str] = Field(default_factory=dict)

    relationships: dict[str, str] = Field(default_factory=dict)
    speech: Speech = Field(default_factory=Speech)
    voice: VoiceSpec | None = None

    first_appearance: str | None = None
    last_appearance: str | None = None
    notes: str = ""

    @model_validator(mode="after")
    def _ai_needs_a_voice(self) -> "Character":
        if self.performer is Performer.AI and self.voice is None:
            raise ValueError(
                f"character {self.character_id!r} is synthesised and needs a voice block"
            )
        return self

    def display_names(self) -> set[str]:
        """Every spelling a script may use as this character's speaker tag."""
        return {self.name.upper(), *(a.upper() for a in self.aliases)}


class Location(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    location_id: str
    name: str
    type: str = ""
    status: EntityStatus = EntityStatus.ACTIVE
    description: str = ""
    story_use: str = ""
    #: The ambience bed for this location. Rotating locations rotates the sound of the show.
    sound_bed: str = ""
    sound_cues: list[str] = Field(default_factory=list)
    first_appearance: str | None = None


class Faction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    faction_id: str
    name: str
    type: str = ""
    status: EntityStatus = EntityStatus.ACTIVE
    public_face: str = ""
    true_agenda: str = ""
    assets: list[str] = Field(default_factory=list)
    key_members: list[str] = Field(default_factory=list)
    first_appearance: str | None = None


class Pronunciation(BaseModel):
    """`bible/pronunciation.yaml`.

    Every proper noun in a script must appear here. A name said two ways across a long
    run is a continuity error listeners notice faster than a plot hole.
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    entries: dict[str, str] = Field(default_factory=dict)

    def known(self) -> set[str]:
        return {k.upper() for k in self.entries}
