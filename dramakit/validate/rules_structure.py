"""Pipeline/structural rules: does the episode have what its stage requires.

See `framework/stc-tv/beats.episode.yaml` and `framework/stc-tv/beats.season.yaml` for the
beat sheets these rules check against.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from dramakit.schemas import GATED_STAGES, ChangeCategory, Severity, Stage
from dramakit.loader import PREMISE_FILE, BEATS_FILE, SCENES_FILE, SCRIPT_FILE, SUMMARY_FILE

from . import Finding

if TYPE_CHECKING:
    from . import RuleContext


def artifacts_present(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    requirements = (
        (Stage.PREMISED, PREMISE_FILE),
        (Stage.BEATED, BEATS_FILE),
        (Stage.OUTLINED, SCENES_FILE),
        (Stage.DRAFTED, SCRIPT_FILE),
        (Stage.LOGGED, SUMMARY_FILE),
    )
    for minimum, filename in requirements:
        if ctx.episode.stage.order() < minimum.order():
            continue
        path = ctx.repo.episode_file(ctx.episode.episode_id, filename)
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            yield Finding(
                rule=artifacts_present.__name__, severity=Severity.ERROR,
                message=f"stage {ctx.episode.stage.value!r} requires non-empty {filename}",
            )


def stage_gate_approved(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    episode = ctx.episode
    for stage in sorted(GATED_STAGES, key=lambda s: s.order()):
        if stage.order() > episode.stage.order():
            continue
        if episode.approval_for(stage) is None:
            yield Finding(
                rule=stage_gate_approved.__name__,
                severity=Severity.ERROR,
                message=(
                    f"{episode.episode_id} is at stage {episode.stage.value!r} but has no "
                    f"approval on file for the gated stage {stage.value!r}"
                ),
            )


def beats_complete(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    episode = ctx.episode
    if episode.stage.order() < Stage.BEATED.order():
        return
    required = ctx.episode_beats.required_ids()
    pillar = ctx.episode_beats.pillar_ids()
    a_storyline = episode.storyline("A")
    if a_storyline is None:
        yield Finding(
            rule=beats_complete.__name__,
            severity=Severity.ERROR,
            message="no A storyline is defined, so the required beats cannot be checked",
        )
    else:
        missing = [b for b in required if not a_storyline.beats.get(b, "").strip()]
        if missing:
            yield Finding(
                rule=beats_complete.__name__,
                severity=Severity.ERROR,
                message=f"A storyline is missing required beats: {', '.join(missing)}",
            )
    for letter in ("B", "C"):
        storyline = episode.storyline(letter)
        if storyline is None:
            continue
        missing = [b for b in pillar if not storyline.beats.get(b, "").strip()]
        if missing:
            yield Finding(
                rule=beats_complete.__name__,
                severity=Severity.WARNING,
                message=f"{letter} storyline is missing pillar beats: {', '.join(missing)}",
            )


def pillar_beats_scened(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    if ctx.episode.stage.order() < Stage.OUTLINED.order():
        return
    scened = {beat_id for scene in ctx.script.scenes for beat_id in scene.beats}
    missing = [b for b in ctx.episode_beats.pillar_ids() if b not in scened]
    if missing:
        yield Finding(
            rule=pillar_beats_scened.__name__,
            severity=Severity.ERROR,
            message=f"pillar beats not carried by any scene: {', '.join(missing)}",
        )


def act_ids_valid(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    valid = set(ctx.episode_beats.act_ids())
    for scene in ctx.script.scenes:
        if scene.act not in valid:
            yield Finding(
                rule=act_ids_valid.__name__,
                severity=Severity.ERROR,
                message=(
                    f"scene act {scene.act!r} is not one of the episode beat sheet's acts "
                    f"({', '.join(sorted(valid))})"
                ),
                location=f"scene {scene.scene_number}",
            )


def beat_ids_valid(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    valid = set(ctx.episode_beats.beat_ids())
    if ctx.script is not None:
        for scene in ctx.script.scenes:
            for beat_id in scene.beats:
                if beat_id not in valid:
                    yield Finding(
                        rule=beat_ids_valid.__name__,
                        severity=Severity.ERROR,
                        message=f"scene carries unknown beat id {beat_id!r}",
                        location=f"scene {scene.scene_number}",
                    )
    for storyline in ctx.episode.storylines:
        for beat_id in storyline.beats:
            if beat_id not in valid:
                yield Finding(
                    rule=beat_ids_valid.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"storyline {storyline.letter} carries unknown beat id {beat_id!r}"
                    ),
                )


def scene_count_in_band(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    band = ctx.repo.series.format.scene_count
    count = len(ctx.script.scenes)
    if not band.contains(count):
        yield Finding(
            rule=scene_count_in_band.__name__,
            severity=Severity.ERROR,
            message=(
                f"{count} scenes, outside the configured band {band.min}-{band.max}"
            ),
        )


def runtime_in_band(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    try:
        from dramakit.estimate import estimate_runtime, within_target
    except ImportError:
        return
    estimate = estimate_runtime(ctx.script, ctx.repo.series)
    if not within_target(estimate, ctx.repo.series):
        target = ctx.repo.series.format.runtime_target_minutes
        tolerance = ctx.repo.series.format.runtime_tolerance_pct
        yield Finding(
            rule=runtime_in_band.__name__,
            severity=Severity.ERROR,
            message=(
                f"estimated runtime {estimate.minutes:.1f} min is outside the target of "
                f"{target} min +/-{tolerance:.0f}%"
            ),
        )


def storyline_dna_complete(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    for storyline in ctx.episode.storylines:
        blank = [
            field
            for field in ("hero", "goal", "obstacle", "stakes")
            if not getattr(storyline.dna, field).strip()
        ]
        if blank:
            yield Finding(
                rule=storyline_dna_complete.__name__,
                severity=Severity.ERROR,
                message=(
                    f"storyline {storyline.letter} Story DNA is blank for: {', '.join(blank)}"
                ),
            )


def cast_resolves(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    episode = ctx.episode
    characters = ctx.repo.characters
    locations = ctx.repo.locations
    for cast_entry in episode.cast:
        if cast_entry.character_id not in characters:
            yield Finding(
                rule=cast_resolves.__name__,
                severity=Severity.ERROR,
                message=f"episode.cast references unknown character {cast_entry.character_id!r}",
            )
    for location_id in episode.locations:
        if location_id not in locations:
            yield Finding(
                rule=cast_resolves.__name__,
                severity=Severity.ERROR,
                message=f"episode.locations references unknown location {location_id!r}",
            )
    if ctx.script is not None:
        for scene in ctx.script.scenes:
            if scene.location not in locations:
                yield Finding(
                    rule=cast_resolves.__name__,
                    severity=Severity.ERROR,
                    message=f"scene location {scene.location!r} has no location file",
                    location=f"scene {scene.scene_number}",
                )
            for character_id in scene.cast:
                if character_id not in characters:
                    yield Finding(
                        rule=cast_resolves.__name__,
                        severity=Severity.ERROR,
                        message=f"scene cast references unknown character {character_id!r}",
                        location=f"scene {scene.scene_number}",
                    )


def voice_budget(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or ctx.script is None:
        return
    budget = ctx.repo.series.voice_budget
    ai_voices = ctx.script.ai_voices()
    if len(ai_voices) > budget.max_ai_voices_per_episode:
        yield Finding(
            rule=voice_budget.__name__,
            severity=Severity.ERROR,
            message=(
                f"{len(ai_voices)} distinct synthesised voices "
                f"({', '.join(sorted(ai_voices))}) exceed the budget of "
                f"{budget.max_ai_voices_per_episode}"
            ),
        )
    from dramakit.schemas import LineKind

    speaking_roles = {
        line.speaker for line in ctx.script.lines_of_kind(LineKind.DIALOGUE) if line.speaker
    }
    if len(speaking_roles) > budget.max_speaking_roles_per_episode:
        yield Finding(
            rule=voice_budget.__name__,
            severity=Severity.ERROR,
            message=(
                f"{len(speaking_roles)} speaking roles ({', '.join(sorted(speaking_roles))}) "
                f"exceed the budget of {budget.max_speaking_roles_per_episode}"
            ),
        )
    for scene in ctx.script.scenes:
        speakers = set(scene.speakers())
        if len(speakers) > budget.max_speakers_per_scene:
            yield Finding(
                rule=voice_budget.__name__,
                severity=Severity.ERROR,
                message=(
                    f"scene has {len(speakers)} distinct speakers ({', '.join(sorted(speakers))}), "
                    f"over the per-scene limit of {budget.max_speakers_per_scene}"
                ),
                location=f"scene {scene.scene_number}",
            )


def arc_density(ctx: "RuleContext") -> Iterable[Finding]:
    """Series-wide: only meaningful outside a single-episode pass."""
    if ctx.episode is not None:
        return
    for season in ctx.repo.seasons():
        arc = ctx.repo.season_arc(season)
        if arc is None:
            continue
        arc_episodes = [e for e in ctx.repo.episodes(season=season) if e.arc_beats]
        budget = arc.arc_episode_budget()
        if len(arc_episodes) > budget:
            yield Finding(
                rule=arc_density.__name__,
                severity=Severity.WARNING,
                message=(
                    f"season {season} has {len(arc_episodes)} arc episodes "
                    f"({', '.join(e.episode_id for e in arc_episodes)}), over the budget of "
                    f"{budget} implied by arc_density={arc.arc_density}; this trades away "
                    "order-independence"
                ),
            )


def change_budget(ctx: "RuleContext") -> Iterable[Finding]:
    """Series-wide: the escalation brake, checked per season."""
    if ctx.episode is not None:
        return
    for season in ctx.repo.seasons():
        arc = ctx.repo.season_arc(season)
        budget = arc.change_budget if arc is not None else ctx.repo.series.default_change_budget
        deltas = [
            ctx.repo.delta(e.episode_id)
            for e in ctx.repo.episodes(season=season)
        ]
        deltas = [d for d in deltas if d is not None]
        # Each category is capped separately. Checking the sum against a combined cap would let
        # an unspent relationship allowance pay for a death, and character_deaths is usually 0.
        spent: dict[ChangeCategory, int] = {}
        for delta in deltas:
            for category, count in delta.permanent_changes_by_category().items():
                spent[category] = spent.get(category, 0) + count
        for category in ChangeCategory:
            used = spent.get(category, 0)
            cap = budget.cap_for(category)
            if used > cap:
                yield Finding(
                    rule=change_budget.__name__,
                    severity=Severity.ERROR,
                    message=(
                        f"season {season} logged {used} permanent {category.value} change(s) "
                        f"against a budget of {cap}"
                    ),
                )
        recurring_total = sum(len(d.new_recurring_characters) for d in deltas)
        if recurring_total > budget.new_recurring_characters:
            yield Finding(
                rule=change_budget.__name__,
                severity=Severity.ERROR,
                message=(
                    f"season {season} introduced {recurring_total} new recurring characters "
                    f"against a budget of {budget.new_recurring_characters}"
                ),
            )
