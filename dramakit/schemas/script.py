"""The parsed script model. Produced by `dramakit.script.parse`, never authored by hand.

The authored artifact is `40-script.audio.md`, whose grammar is documented in
`framework/script-format.md`. These classes are what the rest of the tooling consumes.
"""

from __future__ import annotations

import hashlib

from pydantic import BaseModel, ConfigDict, Field

from .enums import LineKind, Performer, TimeOfDay


class Line(BaseModel):
    model_config = ConfigDict(extra="forbid")

    line_id: str
    scene_number: int
    index: int
    kind: LineKind
    #: Character id for dialogue; None for cues. Narration resolves to the narrator.
    speaker: str | None = None
    #: The speaker tag exactly as written, kept for error messages.
    speaker_tag: str | None = None
    text: str = ""
    parenthetical: str | None = None
    direction: str | None = None
    pause_before_ms: int = 0
    performer: Performer | None = None
    #: Duration in ms, for SILENCE lines.
    duration_ms: int | None = None
    #: This line is cut off by the next one.
    interrupted: bool = False
    #: This line picks up mid-thought.
    picks_up: bool = False
    #: Source line number in the authored file, for diagnostics.
    source_line: int = 0

    @property
    def word_count(self) -> int:
        return len(self.text.split()) if self.kind.is_spoken() else 0

    @property
    def content_hash(self) -> str:
        """Hash over the fields that change the rendered audio.

        Export uses this to re-render only what changed. Over two hundred episodes it is
        the difference between a tolerable synthesis bill and an absurd one.
        """
        payload = "\x1f".join(
            [
                self.kind.value,
                self.speaker or "",
                self.text,
                self.parenthetical or "",
                self.direction or "",
                str(self.pause_before_ms),
                str(self.duration_ms or 0),
            ]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class Scene(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scene_number: int
    slug: str = ""
    location: str
    cast: list[str] = Field(default_factory=list)
    time: TimeOfDay
    act: str
    beats: list[str] = Field(default_factory=list)
    storyline: str = "A"
    #: True when the lead is absent and the narrator relays the scene.
    reported: bool = False
    lines: list[Line] = Field(default_factory=list)
    source_line: int = 0

    def spoken_lines(self) -> list[Line]:
        return [ln for ln in self.lines if ln.kind.is_spoken()]

    def speakers(self) -> list[str]:
        seen: list[str] = []
        for ln in self.lines:
            if ln.kind is LineKind.DIALOGUE and ln.speaker and ln.speaker not in seen:
                seen.append(ln.speaker)
        return seen

    def word_count(self) -> int:
        return sum(ln.word_count for ln in self.lines)


class Script(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_id: str
    title: str = ""
    scenes: list[Scene] = Field(default_factory=list)

    def lines(self) -> list[Line]:
        return [ln for scene in self.scenes for ln in scene.lines]

    def lines_of_kind(self, kind: LineKind) -> list[Line]:
        return [ln for ln in self.lines() if ln.kind is kind]

    def word_count(self) -> int:
        return sum(ln.word_count for ln in self.lines())

    def word_count_of_kind(self, kind: LineKind) -> int:
        return sum(ln.word_count for ln in self.lines_of_kind(kind))

    def word_share(self, kind: LineKind) -> float:
        total = self.word_count()
        return self.word_count_of_kind(kind) / total if total else 0.0

    def scene(self, number: int) -> Scene | None:
        for s in self.scenes:
            if s.scene_number == number:
                return s
        return None

    def ai_voices(self) -> set[str]:
        return {
            ln.speaker
            for ln in self.lines()
            if ln.speaker and ln.performer is Performer.AI
        }
