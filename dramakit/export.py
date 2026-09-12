"""Turns a parsed script into the four build artifacts a real episode needs.

Export is idempotent per line via content hashes: rewriting one exchange re-renders that
exchange rather than the whole episode, which over two hundred episodes is the difference
between a tolerable synthesis bill and an absurd one.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .loader import SeriesRepo
from .schemas import Episode, Line, LineKind, Performer, Scene, Script

_CUE_KINDS = {LineKind.SFX, LineKind.MUSIC, LineKind.AMBIENCE, LineKind.SILENCE}


@dataclass(frozen=True)
class ExportResult:
    lines_path: Path
    human_record_path: Path
    cue_sheet_path: Path
    manifest_path: Path
    line_count: int
    human_line_count: int
    ai_line_count: int
    changed_line_ids: list[str]
    unchanged_line_ids: list[str]


# --------------------------------------------------------------------- TTS normalisation

_ONES = [
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
    "eighteen", "nineteen",
]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def _spell_0_to_100(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        return _TENS[tens] + (f" {_ONES[ones]}" if ones else "")
    return "one hundred"


def _spell_round(n: int) -> str | None:
    if 0 <= n <= 100:
        return _spell_0_to_100(n)
    if n % 1000 == 0 and 0 < n // 1000 <= 999:
        return f"{_spell_0_to_100(n // 1000)} thousand"
    if n % 100 == 0 and n < 1000:
        return f"{_ONES[n // 100]} hundred"
    return None


#: Table-driven so the substitutions stay short and each one is independently testable.
_ABBREVIATIONS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bMrs\."), "Missus"),
    (re.compile(r"\bMr\."), "Mister"),
    (re.compile(r"\bMs\."), "Miz"),
    (re.compile(r"\bDr\."), "Doctor"),
    (re.compile(r"\bSt\."), "Saint"),
    (re.compile(r"\bNo\."), "Number"),
    (re.compile(r"\bvs\."), "versus"),
    (re.compile(r"\betc\."), "et cetera"),
    (re.compile(r"\s*&\s*"), " and "),
    (re.compile(r"\s*%"), " percent"),
]

_TIME_RE = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\b")
_NUMBER_RE = re.compile(r"(?<!\w)\d+(?!\w)")
_EMPHASIS_RE = re.compile(r"\*([^*]+)\*")
_WHITESPACE_RE = re.compile(r"\s+")


def _expand_abbreviations(text: str) -> str:
    for pattern, replacement in _ABBREVIATIONS:
        text = pattern.sub(replacement, text)
    return text


def _replace_times(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        hour, minute = int(match.group(1)), int(match.group(2))
        hour_word = _spell_0_to_100(hour) if hour <= 100 else str(hour)
        if minute == 0:
            return f"{hour_word} o'clock"
        return f"{hour_word} {_spell_0_to_100(minute)}"

    return _TIME_RE.sub(repl, text)


def _replace_numbers(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        spelled = _spell_round(int(match.group(0)))
        return spelled if spelled is not None else match.group(0)

    return _NUMBER_RE.sub(repl, text)


def normalize_for_tts(text: str) -> str:
    text = _EMPHASIS_RE.sub(r"\1", text).replace("*", "")
    text = _expand_abbreviations(text)
    text = _replace_times(text)
    text = _replace_numbers(text)
    return _WHITESPACE_RE.sub(" ", text).strip()


# ------------------------------------------------------------------------------ artifacts


def _asset_name(episode_id: str, line: Line) -> str:
    tag = line.speaker or line.kind.value
    return f"{episode_id}_{line.scene_number:02d}{line.index:03d}_{tag}.wav"


def _merge_direction(line: Line) -> str | None:
    parts = [p for p in (line.parenthetical, line.direction) if p]
    return ", ".join(parts) if parts else None


def _line_record(repo: SeriesRepo, episode_id: str, line: Line) -> dict:
    character = repo.characters.get(line.speaker) if line.speaker else None
    voice = character.voice if character is not None else None
    return {
        "line_id": line.line_id,
        "content_hash": line.content_hash,
        "episode_id": episode_id,
        "scene": line.scene_number,
        "index": line.index,
        "kind": line.kind.value,
        "speaker": line.speaker,
        "speaker_name": character.name if character is not None else None,
        "performer": line.performer.value if line.performer is not None else None,
        "provider": voice.provider if voice is not None else None,
        "voice_id": voice.voice_id if voice is not None else None,
        "voice_settings": dict(voice.settings) if voice is not None else None,
        "text": normalize_for_tts(line.text) if line.text else "",
        "text_raw": line.text,
        "direction": _merge_direction(line),
        "pause_before_ms": line.pause_before_ms,
        "duration_ms": line.duration_ms,
        "asset": _asset_name(episode_id, line),
    }


def _preceding_synthesised_line(scene: Scene, line: Line) -> Line | None:
    index = next((i for i, candidate in enumerate(scene.lines) if candidate is line), None)
    if index is None:
        return None
    for candidate in reversed(scene.lines[:index]):
        if candidate.kind.is_spoken() and candidate.performer is Performer.AI:
            return candidate
    return None


def _scene_pronunciation(repo: SeriesRepo, scene: Scene) -> dict[str, str]:
    spoken = " ".join(line.text for line in scene.lines if line.kind.is_spoken()).upper()
    return {k: v for k, v in repo.pronunciation.entries.items() if k.upper() in spoken}


def _render_human_record(repo: SeriesRepo, episode: Episode, script: Script) -> str:
    human_lines = [line for line in script.lines() if line.performer is Performer.HUMAN]
    total_words = sum(line.word_count for line in human_lines)

    parts = [
        f"# {episode.episode_id} — {script.title or episode.title}",
        "",
        f"Human lines: {len(human_lines)} · Words: {total_words}",
        "",
    ]

    if not human_lines:
        # An empty sheet reads like a broken export, so say which it is.
        reason = (
            "This series has no human performer; every voice is synthesised."
            if not repo.series.has_human_performer
            else "No line in this episode is assigned to the human performer."
        )
        parts += [reason, "", "Nothing to record. Every line is in `lines.json` for rendering.", ""]
        return "\n".join(parts)

    for scene in script.scenes:
        scene_human_lines = [line for line in scene.lines if line.performer is Performer.HUMAN]
        if not scene_human_lines:
            continue

        parts.append(f"## Scene {scene.scene_number} — {scene.slug or scene.location}")
        parts.append("")

        pron = _scene_pronunciation(repo, scene)
        if pron:
            parts.append("Pronunciation:")
            parts.extend(f"- {k}: {v}" for k, v in pron.items())
            parts.append("")

        for line in scene_human_lines:
            cue = _preceding_synthesised_line(scene, line)
            if cue is not None:
                parts.append(f"> cue: {cue.text}")
            header = f"**{line.line_id}** ({line.kind.value})"
            direction = _merge_direction(line)
            if direction:
                header += f" — {direction}"
            parts.append(header)
            parts.append("")
            parts.append(line.text)
            parts.append("")

    return "\n".join(parts).rstrip() + "\n"


def _write_cue_sheet(path: Path, script: Script) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["line_id", "scene", "act", "kind", "location", "text", "duration_ms"])
        for scene in script.scenes:
            for line in scene.lines:
                if line.kind not in _CUE_KINDS:
                    continue
                writer.writerow(
                    [
                        line.line_id,
                        scene.scene_number,
                        scene.act,
                        line.kind.value,
                        scene.location,
                        line.text,
                        line.duration_ms if line.duration_ms is not None else "",
                    ]
                )


def export_episode(repo: SeriesRepo, episode_id: str, *, out_dir: Path | None = None) -> ExportResult:
    from dramakit.script import load_script

    script = load_script(repo, episode_id)
    episode = repo.episode(episode_id)
    out_dir = out_dir if out_dir is not None else repo.build_dir(episode_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = out_dir / "manifest.json"
    old_hashes: dict[str, str] = {}
    if manifest_path.exists():
        try:
            old_hashes = json.loads(manifest_path.read_text(encoding="utf-8")).get("hashes", {})
        except json.JSONDecodeError:
            old_hashes = {}

    all_lines = script.lines()
    changed: list[str] = []
    unchanged: list[str] = []
    for line in all_lines:
        (unchanged if old_hashes.get(line.line_id) == line.content_hash else changed).append(
            line.line_id
        )

    lines_path = out_dir / "lines.json"
    lines_path.write_text(
        json.dumps([_line_record(repo, episode_id, ln) for ln in all_lines], indent=2),
        encoding="utf-8",
    )

    human_record_path = out_dir / "human-record.md"
    human_record_path.write_text(_render_human_record(repo, episode, script), encoding="utf-8")

    cue_sheet_path = out_dir / "cue-sheet.csv"
    _write_cue_sheet(cue_sheet_path, script)

    human_count = sum(1 for ln in all_lines if ln.performer is Performer.HUMAN)
    ai_count = sum(1 for ln in all_lines if ln.performer is Performer.AI)

    manifest = {
        "episode_id": episode_id,
        "title": script.title,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "line_count": len(all_lines),
        "human_line_count": human_count,
        "ai_line_count": ai_count,
        "word_count": script.word_count(),
        "hashes": {ln.line_id: ln.content_hash for ln in all_lines},
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return ExportResult(
        lines_path=lines_path,
        human_record_path=human_record_path,
        cue_sheet_path=cue_sheet_path,
        manifest_path=manifest_path,
        line_count=len(all_lines),
        human_line_count=human_count,
        ai_line_count=ai_count,
        changed_line_ids=changed,
        unchanged_line_ids=unchanged,
    )
