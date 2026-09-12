"""The script parser. Turns `40-script.audio.md` into a `Script`.

The grammar is documented in `framework/script-format.md`; this module is the authority the
document promises to agree with. Kept as a line-oriented state machine (front matter, then
scene headings, then attribute blocks, then line/continuation scanning) rather than one
monolithic regex, because every one of those transitions is a distinct place a script can be
malformed and needs its own error message.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .errors import ParseError
from .io import split_front_matter
from .loader import SeriesRepo
from .schemas import Line, LineKind, Performer, Scene, Script, TimeOfDay

_FRONT_MATTER_KEYS = {"episode_id", "title"}

_SCENE_ATTRS = {"location", "cast", "time", "act", "beats", "reported", "storyline"}
_SCENE_REQUIRED_ATTRS = ("location", "cast", "time", "act")
_STORYLINES = {"A", "B", "C", "D"}

_FIXED_TAGS: dict[str, LineKind] = {
    "NARRATION": LineKind.NARRATION,
    "INTERIOR": LineKind.INTERIOR,
    "SFX": LineKind.SFX,
    "MUSIC": LineKind.MUSIC,
    "AMBIENCE": LineKind.AMBIENCE,
    "SILENCE": LineKind.SILENCE,
}
_SCENE_HEADING_RE = re.compile(r"^##\s+SCENE\s+(\d+)\s*(?:[—–-]\s*(.*))?$")

#: A speaker tag or cue tag: upper case, optionally with a parenthetical. Requiring upper case is
#: what lets narration contain a colon — hardboiled prose is full of them — without the clause
#: before it being read as a speaker.
_TAG_RE = re.compile(r"^[A-Z0-9][A-Z0-9 '’\-.]*(\([^)]*\))?$")
_PAREN_RE = re.compile(r"^(?P<name>.+?)\s*\((?P<paren>[^()]*)\)$")
_WHITESPACE_RE = re.compile(r"\s+")


def _collapse_ws(text: str) -> str:
    return _WHITESPACE_RE.sub(" ", text).strip()


@dataclass
class _LineBuilder:
    kind: LineKind
    speaker: str | None
    speaker_tag: str | None
    parenthetical: str | None
    performer: Performer | None
    duration_ms: int | None
    source_line: int
    text_parts: list[str] = field(default_factory=list)
    direction: str | None = None
    pause_before_ms: int = 0

    def finalize(self, episode_id: str, scene_number: int, index: int) -> Line:
        text = _collapse_ws(" ".join(self.text_parts))
        interrupted = False
        picks_up = False
        if text.endswith("--"):
            text = text[:-2].rstrip()
            interrupted = True
        if text.startswith("--"):
            text = text[2:].lstrip()
            picks_up = True
        return Line(
            line_id=f"{episode_id}_{scene_number:02d}_{index:03d}",
            scene_number=scene_number,
            index=index,
            kind=self.kind,
            speaker=self.speaker,
            speaker_tag=self.speaker_tag,
            text=text,
            parenthetical=self.parenthetical,
            direction=self.direction,
            pause_before_ms=self.pause_before_ms,
            performer=self.performer,
            duration_ms=self.duration_ms,
            interrupted=interrupted,
            picks_up=picks_up,
            source_line=self.source_line,
        )


def _parse_bool(value: str, path: Path, line_no: int) -> bool:
    lowered = value.strip().lower()
    if lowered in {"true", "yes"}:
        return True
    if lowered in {"false", "no"}:
        return False
    raise ParseError(path, line_no, f"@reported must be a boolean, got {value!r}")


def _validate_front_matter(header: dict, path: Path) -> tuple[str, str]:
    unknown = set(header) - _FRONT_MATTER_KEYS
    if unknown:
        raise ParseError(
            path, 1, f"unknown front matter key(s): {', '.join(sorted(unknown))}"
        )
    missing = [key for key in ("episode_id", "title") if key not in header]
    if missing:
        raise ParseError(
            path, 1, f"missing required front matter key(s): {', '.join(missing)}"
        )
    episode_id, title = header["episode_id"], header["title"]
    if not isinstance(episode_id, str) or not episode_id.strip():
        raise ParseError(path, 1, "episode_id must be a non-empty string")
    if not isinstance(title, str) or not title.strip():
        raise ParseError(path, 1, "title must be a non-empty string")
    return episode_id, title


def _make_line_builder(
    tag_part: str,
    content: str,
    scene: Scene,
    scene_number: int,
    repo: SeriesRepo,
    path: Path,
    line_no: int,
) -> _LineBuilder:
    kind = _FIXED_TAGS.get(tag_part)

    if kind is LineKind.SILENCE:
        if not content:
            raise ParseError(path, line_no, "SILENCE requires a millisecond duration")
        try:
            duration_ms = int(content)
        except ValueError as exc:
            raise ParseError(
                path, line_no, f"SILENCE payload must be an integer, got {content!r}"
            ) from exc
        return _LineBuilder(
            kind=kind,
            speaker=None,
            speaker_tag=None,
            parenthetical=None,
            performer=None,
            duration_ms=duration_ms,
            source_line=line_no,
        )

    if kind is not None:
        if not content:
            raise ParseError(path, line_no, f"{tag_part} line has no content")
        if kind is LineKind.NARRATION:
            speaker = repo.series.narration.narrator_character_id
            # The narrator is usually synthesised, but a first-person show casts the human lead
            # in the role. Take the performer from the character rather than assuming.
            narrator = repo.characters.get(speaker)
            performer: Performer | None = narrator.performer if narrator else Performer.AI
        elif kind is LineKind.INTERIOR:
            speaker = repo.series.lead_character_id
            lead = repo.characters.get(speaker)
            performer = lead.performer if lead else Performer.HUMAN
        else:
            speaker = None
            performer = None
        builder = _LineBuilder(
            kind=kind,
            speaker=speaker,
            speaker_tag=tag_part,
            parenthetical=None,
            performer=performer,
            duration_ms=None,
            source_line=line_no,
        )
        builder.text_parts.append(content)
        return builder

    # Anything else in tag position is a character display name.
    name = tag_part
    parenthetical = None
    match = _PAREN_RE.match(tag_part)
    if match:
        name = match.group("name").strip()
        parenthetical = match.group("paren").strip()

    if not content:
        raise ParseError(path, line_no, f"{tag_part} line has no content")

    character_id = repo.resolve_speaker(name)
    if character_id is None:
        raise ParseError(path, line_no, f"unresolvable speaker {name!r}")
    if character_id not in scene.cast:
        raise ParseError(
            path,
            line_no,
            f"speaker {character_id!r} ({name}) is not in @cast for scene {scene_number}",
        )
    character = repo.characters.get(character_id)
    performer = character.performer if character is not None else None
    builder = _LineBuilder(
        kind=LineKind.DIALOGUE,
        speaker=character_id,
        speaker_tag=name,
        parenthetical=parenthetical,
        performer=performer,
        duration_ms=None,
        source_line=line_no,
    )
    builder.text_parts.append(content)
    return builder


def _apply_continuation(pending: _LineBuilder, rest: str, path: Path, line_no: int) -> None:
    key, sep, value = rest.strip().partition(":")
    key = key.strip()
    value = value.strip()
    if not sep:
        raise ParseError(path, line_no, f"malformed ^ continuation line: {rest!r}")
    if key == "direction":
        pending.direction = value
    elif key == "pause":
        try:
            pending.pause_before_ms = int(value)
        except ValueError as exc:
            raise ParseError(
                path, line_no, f"^pause must be an integer, got {value!r}"
            ) from exc
    else:
        raise ParseError(path, line_no, f"unknown continuation key ^{key}")


def _parse_scene_attrs(
    body_lines: list[str], i: int, base_line: int, heading_line_no: int, scene_number: int, path: Path
) -> tuple[dict[str, str], dict[str, int], int]:
    attrs: dict[str, str] = {}
    attr_line: dict[str, int] = {}
    n = len(body_lines)
    while i < n:
        raw = body_lines[i]
        line_no = base_line + i
        if raw.strip() == "":
            i += 1
            break
        stripped = raw.strip()
        if not stripped.startswith("@"):
            raise ParseError(
                path, line_no, f"expected an @attribute or blank line, got {raw!r}"
            )
        key, sep, value = stripped[1:].partition(":")
        key = key.strip()
        value = value.strip()
        if not sep:
            raise ParseError(path, line_no, f"malformed attribute line: {raw!r}")
        if key not in _SCENE_ATTRS:
            raise ParseError(path, line_no, f"unknown scene attribute @{key}")
        attrs[key] = value
        attr_line[key] = line_no
        i += 1

    for required in _SCENE_REQUIRED_ATTRS:
        if required not in attrs:
            raise ParseError(
                path, heading_line_no, f"scene {scene_number} is missing required @{required}"
            )
    return attrs, attr_line, i


def _build_scene(
    attrs: dict[str, str],
    attr_line: dict[str, int],
    scene_number: int,
    slug: str,
    heading_line_no: int,
    path: Path,
) -> Scene:
    cast = [c.strip() for c in attrs["cast"].split(",") if c.strip()]
    try:
        time_of_day = TimeOfDay(attrs["time"])
    except ValueError as exc:
        raise ParseError(
            path, attr_line["time"], f"invalid @time value {attrs['time']!r}"
        ) from exc

    beats = [b.strip() for b in attrs.get("beats", "").split(",") if b.strip()]

    reported = False
    if "reported" in attrs:
        reported = _parse_bool(attrs["reported"], path, attr_line["reported"])

    storyline = attrs.get("storyline", "A").strip().upper()
    if storyline not in _STORYLINES:
        raise ParseError(
            path, attr_line["storyline"], f"invalid @storyline value {attrs['storyline']!r}"
        )

    return Scene(
        scene_number=scene_number,
        slug=slug,
        location=attrs["location"],
        cast=cast,
        time=time_of_day,
        act=attrs["act"],
        beats=beats,
        storyline=storyline,
        reported=reported,
        source_line=heading_line_no,
    )


def _parse_scene_lines(
    body_lines: list[str], i: int, base_line: int, scene: Scene, scene_number: int, repo: SeriesRepo, path: Path
) -> tuple[list[_LineBuilder], int]:
    n = len(body_lines)
    builders: list[_LineBuilder] = []
    pending: _LineBuilder | None = None
    while i < n:
        raw = body_lines[i]
        line_no = base_line + i
        stripped = raw.strip()
        if stripped == "":
            pending = None
            i += 1
            continue
        if _SCENE_HEADING_RE.match(stripped):
            break
        if stripped.startswith("^"):
            if pending is None:
                raise ParseError(path, line_no, "^ continuation line with no preceding line")
            _apply_continuation(pending, stripped[1:], path, line_no)
            i += 1
            continue
        tag_part, sep, content = stripped.partition(":")
        if not sep or not _TAG_RE.match(tag_part.strip()):
            if pending is None:
                raise ParseError(path, line_no, f"unexpected content: {raw!r}")
            pending.text_parts.append(_collapse_ws(stripped))
            i += 1
            continue
        tag_part = tag_part.strip()
        content = content.strip()
        builder = _make_line_builder(tag_part, content, scene, scene_number, repo, path, line_no)
        builders.append(builder)
        pending = builder
        i += 1
    return builders, i


def _parse_scene(
    body_lines: list[str],
    i: int,
    base_line: int,
    episode_id: str,
    scene_number: int,
    slug: str,
    heading_line_no: int,
    repo: SeriesRepo,
    path: Path,
) -> tuple[Scene, int]:
    attrs, attr_line, i = _parse_scene_attrs(
        body_lines, i, base_line, heading_line_no, scene_number, path
    )
    scene = _build_scene(attrs, attr_line, scene_number, slug, heading_line_no, path)

    builders, i = _parse_scene_lines(body_lines, i, base_line, scene, scene_number, repo, path)
    for index, builder in enumerate(builders, start=1):
        scene.lines.append(builder.finalize(episode_id, scene_number, index))

    return scene, i


def parse_script(text: str, *, path: Path, repo: SeriesRepo) -> Script:
    try:
        header, body, body_start_line = split_front_matter(text)
    except ValueError as exc:
        raise ParseError(path, 1, str(exc)) from exc

    episode_id, title = _validate_front_matter(header, path)

    body_lines = body.splitlines()
    n = len(body_lines)
    scenes: list[Scene] = []
    expected_number = 1
    i = 0
    while i < n:
        line_no = body_start_line + i
        raw = body_lines[i]
        if raw.strip() == "":
            i += 1
            continue
        match = _SCENE_HEADING_RE.match(raw.strip())
        if not match:
            if not scenes:
                raise ParseError(path, line_no, "content before the first scene heading")
            raise ParseError(path, line_no, f"expected a scene heading, got {raw!r}")
        number = int(match.group(1))
        if number != expected_number:
            raise ParseError(
                path,
                line_no,
                f"scene numbers must be sequential from 1: expected {expected_number}, got {number}",
            )
        slug = (match.group(2) or "").strip()
        scene, i = _parse_scene(
            body_lines, i + 1, body_start_line, episode_id, number, slug, line_no, repo, path
        )
        scenes.append(scene)
        expected_number += 1

    if not scenes:
        raise ParseError(path, body_start_line, "script has no scenes")

    return Script(episode_id=episode_id, title=title, scenes=scenes)


def parse_script_file(path: Path, repo: SeriesRepo) -> Script:
    text = path.read_text(encoding="utf-8")
    return parse_script(text, path=path, repo=repo)


def load_script(repo: SeriesRepo, episode_id: str) -> Script:
    return parse_script_file(repo.script_path(episode_id), repo)
