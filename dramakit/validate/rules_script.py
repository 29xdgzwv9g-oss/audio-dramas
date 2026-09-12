"""Script-text rules: the narration doctrine, checked against the parsed script.

See `framework/narration-doctrine.md`.
"""

from __future__ import annotations

import re
import string
from collections.abc import Iterable
from typing import TYPE_CHECKING

from dramakit.schemas import LineKind, Severity

from . import Finding

if TYPE_CHECKING:
    from dramakit.schemas import Line, Scene

    from . import RuleContext

#: Common sentence-openers, capitalised only because they start a sentence.
_SENTENCE_START_STOPWORDS = {
    "The", "A", "An", "He", "She", "It", "They", "We", "I", "You", "This", "That",
    "These", "Those", "There", "But", "And", "So", "If", "When", "After", "Before",
    "Then", "Now", "Here", "Yes", "No", "Oh", "Well", "Maybe", "Look", "Wait", "What",
    "Why", "Who", "How", "Because", "Okay", "Not",
}

_SENTENCE_ENDERS = ".!?"


def _location(scene: "Scene", line: "Line") -> str:
    return f"scene {scene.scene_number}, line {line.index}"


def narration_share(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    band = ctx.repo.series.narration.narration_word_share
    share = ctx.script.word_share(LineKind.NARRATION)
    if not band.contains(share):
        yield Finding(
            rule=narration_share.__name__,
            severity=Severity.ERROR,
            message=(
                f"NARRATION is {share:.1%} of the script, outside the target band "
                f"{band.min:.0%}-{band.max:.0%}"
            ),
        )


def interior_share(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    band = ctx.repo.series.narration.interior_word_share
    share = ctx.script.word_share(LineKind.INTERIOR)
    if not band.contains(share):
        yield Finding(
            rule=interior_share.__name__,
            severity=Severity.ERROR,
            message=(
                f"INTERIOR is {share:.1%} of the script, outside the target band "
                f"{band.min:.0%}-{band.max:.0%}"
            ),
        )


def narration_block_length(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    cfg = ctx.repo.series.narration
    for scene in ctx.script.scenes:
        exempt = bool(scene.beats) and all(
            b in cfg.long_block_exempt_beats for b in scene.beats
        )
        if exempt:
            continue
        for line in scene.lines:
            if line.kind is LineKind.NARRATION and line.word_count > cfg.max_narration_block_words:
                yield Finding(
                    rule=narration_block_length.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"NARRATION block is {line.word_count} words, "
                        f"{line.word_count - cfg.max_narration_block_words} over the "
                        f"{cfg.max_narration_block_words}-word limit"
                    ),
                    location=_location(scene, line),
                )


def interior_block_length(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    cfg = ctx.repo.series.narration
    for scene in ctx.script.scenes:
        for line in scene.lines:
            if line.kind is LineKind.INTERIOR and line.word_count > cfg.max_interior_block_words:
                yield Finding(
                    rule=interior_block_length.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"INTERIOR block is {line.word_count} words, "
                        f"{line.word_count - cfg.max_interior_block_words} over the "
                        f"{cfg.max_interior_block_words}-word limit; INTERIOR is a scalpel, not "
                        "a channel for exposition"
                    ),
                    location=_location(scene, line),
                )


def scene_establishes_place(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    for scene in ctx.script.scenes:
        first_three = scene.lines[:3]
        if not any(
            line.kind in (LineKind.AMBIENCE, LineKind.NARRATION) for line in first_three
        ):
            yield Finding(
                rule=scene_establishes_place.__name__,
                severity=Severity.WARNING,
                message=(
                    "no AMBIENCE or NARRATION line in the first three lines; place is not "
                    "established through sound"
                ),
                location=f"scene {scene.scene_number}",
            )


def lead_present_or_reported(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    lead_id = ctx.repo.series.lead_character_id
    for scene in ctx.script.scenes:
        if scene.reported:
            continue
        if lead_id not in scene.cast:
            yield Finding(
                rule=lead_present_or_reported.__name__,
                severity=Severity.ERROR,
                message=(
                    f"lead {lead_id!r} is absent from this scene's cast and the scene is not "
                    "marked reported"
                ),
                location=f"scene {scene.scene_number}",
            )


def climax_not_narrated(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    for scene in ctx.script.scenes:
        if "finale" not in scene.beats:
            continue
        spoken = scene.spoken_lines()
        if spoken and spoken[-1].kind is LineKind.NARRATION:
            yield Finding(
                rule=climax_not_narrated.__name__,
                severity=Severity.ERROR,
                message=(
                    "the Finale beat's last spoken line is NARRATION; this is the most common "
                    "structural mistake in generated audio drama — the climax must be played "
                    "in scene, not reported"
                ),
                location=f"scene {scene.scene_number}",
            )
        total_words = scene.word_count()
        narration_words = sum(
            line.word_count for line in scene.lines if line.kind is LineKind.NARRATION
        )
        if total_words and narration_words >= total_words / 2:
            yield Finding(
                rule=climax_not_narrated.__name__,
                severity=Severity.ERROR,
                message=(
                    f"the Finale scene is {narration_words}/{total_words} words NARRATION "
                    f"({narration_words / total_words:.0%}), at or above half; this is the "
                    "most common structural mistake in generated audio drama — the climax "
                    "must be played in scene, not reported"
                ),
                location=f"scene {scene.scene_number}",
            )


def interruption_budget(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    limit = ctx.repo.series.voice_budget.max_cross_performer_interruptions
    offenders: list[str] = []
    for scene in ctx.script.scenes:
        spoken = scene.spoken_lines()
        for earlier, later in zip(spoken, spoken[1:]):
            if (
                earlier.interrupted
                and earlier.performer is not None
                and later.performer is not None
                and earlier.performer != later.performer
            ):
                offenders.append(_location(scene, later))
    if len(offenders) > limit:
        yield Finding(
            rule=interruption_budget.__name__,
            severity=Severity.ERROR,
            message=(
                f"{len(offenders)} cross-performer interruptions exceed the budget of {limit}: "
                f"{', '.join(offenders)}"
            ),
        )


def _strip_token(word: str) -> str:
    word = word.strip(string.punctuation)
    for suffix in ("'s", "\u2019s", "'", "\u2019"):
        if word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    return word


def pronunciation_coverage(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    known = ctx.repo.pronunciation.known()
    offenders: dict[str, set[str]] = {}
    for scene in ctx.script.scenes:
        for line in scene.lines:
            if not line.kind.is_spoken():
                continue
            sentence_start = True
            for raw in line.text.split():
                token = _strip_token(raw)
                is_sentence_start = sentence_start
                sentence_start = raw.rstrip()[-1:] in _SENTENCE_ENDERS
                if not token or not token.isalpha() or not token[0].isupper():
                    continue
                if is_sentence_start or token in _SENTENCE_START_STOPWORDS:
                    continue
                if token.upper() in known:
                    continue
                if ctx.repo.resolve_speaker(token) is not None:
                    continue
                offenders.setdefault(token, set()).add(f"scene {scene.scene_number}")
    for token in sorted(offenders):
        yield Finding(
            rule=pronunciation_coverage.__name__,
            severity=Severity.WARNING,
            message=(
                f"{token!r} looks like a proper noun and is not in bible/pronunciation.yaml"
            ),
            location=", ".join(sorted(offenders[token])),
        )


def banned_phrases(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    phrases = ctx.repo.series.banned_phrases
    if not phrases:
        return
    for scene in ctx.script.scenes:
        for line in scene.lines:
            if not line.kind.is_spoken():
                continue
            lowered = line.text.lower()
            for phrase in phrases:
                if phrase.lower() in lowered:
                    yield Finding(
                        rule=banned_phrases.__name__,
                        severity=Severity.ERROR,
                        message=f"banned phrase {phrase!r} found in line text",
                        location=_location(scene, line),
                    )


def speaker_in_scene_cast(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    for scene in ctx.script.scenes:
        for line in scene.lines:
            if line.kind is LineKind.DIALOGUE and line.speaker and line.speaker not in scene.cast:
                yield Finding(
                    rule=speaker_in_scene_cast.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"speaker {line.speaker!r} is not in this scene's cast {scene.cast}"
                    ),
                    location=_location(scene, line),
                )


def narrator_only_narrates(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    series = ctx.repo.series
    narrator_id = series.narration.narrator_character_id
    lead_id = series.lead_character_id
    # When the lead narrates, both halves of this rule collapse: the narrator is a character in
    # scene by design, and narration is the lead's channel. Voice separation is then a matter
    # for the voice pass, not a structural error.
    if series.narrator_is_lead:
        return
    for scene in ctx.script.scenes:
        for line in scene.lines:
            if line.kind is LineKind.DIALOGUE and line.speaker == narrator_id:
                yield Finding(
                    rule=narrator_only_narrates.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"narrator {narrator_id!r} speaks a DIALOGUE line; the narrator is a "
                        "synthesised voice and never appears in scene"
                    ),
                    location=_location(scene, line),
                )
            if line.kind is LineKind.NARRATION and line.speaker == lead_id:
                yield Finding(
                    rule=narrator_only_narrates.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"lead {lead_id!r} is credited as the speaker of a NARRATION line; "
                        "narration is the synthesised narrator's channel, not the lead's"
                    ),
                    location=_location(scene, line),
                )


def register_discipline(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    terms = ctx.repo.series.banned_register
    if not terms:
        return
    for scene in ctx.script.scenes:
        for line in scene.lines:
            if not line.kind.is_spoken():
                continue
            seen: set[str] = set()
            for term in terms:
                if term in seen:
                    continue
                if re.search(r"\b" + re.escape(term) + r"\b", line.text, re.I):
                    seen.add(term)
                    yield Finding(
                        rule=register_discipline.__name__,
                        severity=Severity.WARNING,
                        message=(
                            f"{term!r} breaks the house register; see bible/02-tone-style.md"
                        ),
                        location=_location(scene, line),
                    )


def narration_distribution(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    ceiling = ctx.repo.series.narration.max_act_narration_share
    #: A cold open under this many spoken words is legitimately narration-heavy.
    minimum_words = 150
    acts: dict[str, list["Scene"]] = {}
    for scene in ctx.script.scenes:
        acts.setdefault(scene.act, []).append(scene)
    for act, scenes in acts.items():
        spoken_words = sum(scene.word_count() for scene in scenes)
        if spoken_words < minimum_words:
            continue
        narration_words = sum(
            line.word_count
            for scene in scenes
            for line in scene.lines
            if line.kind is LineKind.NARRATION
        )
        share = narration_words / spoken_words
        if share > ceiling:
            yield Finding(
                rule=narration_distribution.__name__,
                severity=Severity.WARNING,
                message=(
                    f"act {act!r} is {share:.1%} NARRATION, over the "
                    f"{ceiling:.0%} per-act ceiling; narration is front-loaded"
                ),
            )
