"""The validation subsystem: rules that check an episode or series against the doctrine.

Each rule is a plain function `RuleContext -> Iterable[Finding]`. Rules never raise for a
data problem they are checking for; they yield a `Finding` instead. A rule that does not
apply to the current context (wrong stage, no script yet, a series-wide check being run
inside a single-episode pass) yields nothing.

`RULES` holds every rule in a stable order, split by concern across `rules_structure`,
`rules_script` and `rules_canon`. `validate_episode` runs them against one episode;
`validate_series` runs them once series-wide (with `ctx.episode is None`) and then once
per episode.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from dramakit.errors import ParseError
from dramakit.framework import BeatSheet, load_episode_beats, load_season_beats
from dramakit.loader import SeriesRepo
from dramakit.schemas import Episode, SeasonArc, Script, Severity, Stage


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: Severity
    message: str
    episode_id: str | None = None
    #: Human-readable, e.g. "scene 4, line 12".
    location: str | None = None


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)

    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity is Severity.ERROR]

    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.severity is Severity.WARNING]

    def ok(self) -> bool:
        return not self.errors()

    def extend(self, other: "Report") -> None:
        self.findings.extend(other.findings)

    def render(self) -> str:
        grouped: dict[str, list[Finding]] = {}
        for finding in self.findings:
            grouped.setdefault(finding.episode_id or "series", []).append(finding)
        lines: list[str] = []
        for group in sorted(grouped):
            lines.append(f"{group}:")
            for finding in sorted(grouped[group], key=lambda f: (f.rule, f.message)):
                where = f" ({finding.location})" if finding.location else ""
                lines.append(
                    f"  [{finding.severity.value.upper()}] {finding.rule}{where}: {finding.message}"
                )
        return "\n".join(lines)


@dataclass
class RuleContext:
    repo: SeriesRepo
    episode: Episode | None
    script: Script | None
    episode_beats: BeatSheet
    season_beats: BeatSheet
    season_arc: SeasonArc | None


Rule = Callable[[RuleContext], Iterable[Finding]]


from .rules_canon import (  # noqa: E402
    delta_present_when_logged,
    echoed_phrases,
    episode_in_ledger,
    invariants_respected,
    ledger_cell_unique,
    ledger_cooldowns,
    standalone_uses_stable_canon,
    thread_close_targets,
    threads_resolve,
    truth_page_present,
)
from .rules_script import (  # noqa: E402
    banned_phrases,
    climax_not_narrated,
    interior_block_length,
    interior_share,
    interruption_budget,
    lead_present_or_reported,
    narration_block_length,
    narration_distribution,
    narration_share,
    narrator_only_narrates,
    pronunciation_coverage,
    register_discipline,
    scene_establishes_place,
    speaker_in_scene_cast,
)
from .rules_structure import (  # noqa: E402
    artifacts_present,
    act_ids_valid,
    arc_density,
    beat_ids_valid,
    beats_complete,
    cast_resolves,
    change_budget,
    pillar_beats_scened,
    runtime_in_band,
    scene_count_in_band,
    stage_gate_approved,
    storyline_dna_complete,
    voice_budget,
)

#: Every rule, in a stable order. Structure, then script, then canon; within a module,
#: the order the doctrine introduces the concern.
RULES: tuple[Rule, ...] = (
    stage_gate_approved,
    artifacts_present,
    beats_complete,
    pillar_beats_scened,
    act_ids_valid,
    beat_ids_valid,
    scene_count_in_band,
    runtime_in_band,
    storyline_dna_complete,
    cast_resolves,
    voice_budget,
    arc_density,
    change_budget,
    narration_share,
    interior_share,
    narration_block_length,
    interior_block_length,
    scene_establishes_place,
    lead_present_or_reported,
    climax_not_narrated,
    interruption_budget,
    pronunciation_coverage,
    banned_phrases,
    register_discipline,
    narration_distribution,
    speaker_in_scene_cast,
    narrator_only_narrates,
    standalone_uses_stable_canon,
    delta_present_when_logged,
    invariants_respected,
    threads_resolve,
    thread_close_targets,
    ledger_cell_unique,
    ledger_cooldowns,
    episode_in_ledger,
    truth_page_present,
    echoed_phrases,
)


#: Earliest stage at which a rule is meaningful. A scaffolded episode carries a placeholder
#: script by design, so measuring its narration balance or runtime reports noise rather than
#: problems, and a board full of noise gets ignored. Rules absent from this map always run.
#: Rules that gate themselves internally are also absent.
MIN_STAGE: dict[str, Stage] = {
    "scene_count_in_band": Stage.DRAFTED,
    "runtime_in_band": Stage.DRAFTED,
    "voice_budget": Stage.DRAFTED,
    "narration_share": Stage.DRAFTED,
    "interior_share": Stage.DRAFTED,
    "narration_block_length": Stage.DRAFTED,
    "interior_block_length": Stage.DRAFTED,
    "scene_establishes_place": Stage.DRAFTED,
    "lead_present_or_reported": Stage.DRAFTED,
    "climax_not_narrated": Stage.DRAFTED,
    "interruption_budget": Stage.DRAFTED,
    "pronunciation_coverage": Stage.DRAFTED,
    "register_discipline": Stage.DRAFTED,
    "narration_distribution": Stage.DRAFTED,
    "storyline_dna_complete": Stage.PREMISED,
}


def applies_at(rule: Rule, stage: Stage) -> bool:
    minimum = MIN_STAGE.get(rule.__name__)
    return minimum is None or stage.order() >= minimum.order()


def _load_script(repo: SeriesRepo, episode_id: str) -> tuple[Script | None, list[Finding]]:
    path = repo.script_path(episode_id)
    if not path.exists():
        return None, []
    try:
        from dramakit.script import load_script
    except ImportError as exc:
        return None, [
            Finding(
                rule="script_parses",
                severity=Severity.ERROR,
                message=f"cannot import dramakit.script: {exc}",
                episode_id=episode_id,
            )
        ]
    try:
        return load_script(repo, episode_id), []
    except ParseError as exc:
        return None, [
            Finding(
                rule="script_parses",
                severity=Severity.ERROR,
                message=str(exc),
                episode_id=episode_id,
            )
        ]


def validate_episode(repo: SeriesRepo, episode_id: str, *, candidate: Episode | None = None) -> Report:
    episode = candidate if candidate is not None else repo.episode(episode_id)
    script, script_findings = _load_script(repo, episode_id)
    ctx = RuleContext(
        repo=repo,
        episode=episode,
        script=script,
        episode_beats=load_episode_beats(repo.root),
        season_beats=load_season_beats(repo.root),
        season_arc=repo.season_arc(episode.season),
    )
    findings = list(script_findings)
    for rule in RULES:
        if not applies_at(rule, episode.stage):
            continue
        for finding in rule(ctx):
            if finding.episode_id is None:
                finding = Finding(
                    rule=finding.rule,
                    severity=finding.severity,
                    message=finding.message,
                    episode_id=episode_id,
                    location=finding.location,
                )
            findings.append(finding)
    return Report(findings=findings)


def validate_series(repo: SeriesRepo) -> Report:
    ctx = RuleContext(
        repo=repo,
        episode=None,
        script=None,
        episode_beats=load_episode_beats(repo.root),
        season_beats=load_season_beats(repo.root),
        season_arc=None,
    )
    report = Report()
    for rule in RULES:
        report.findings.extend(rule(ctx))
    for episode_id in repo.episode_ids():
        report.extend(validate_episode(repo, episode_id))
    return report


def rule_names() -> list[str]:
    return [rule.__name__ for rule in RULES]
