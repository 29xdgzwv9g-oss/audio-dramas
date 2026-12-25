"""Canon and continuity rules: order-independence, the escalation brake, anti-repetition."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import TYPE_CHECKING

from dramakit.loader import EPISODE_DIR_RE, TRUTH_FILE
from dramakit.dedupe import is_core_duo
from dramakit.schemas import ContinuityDelta, InvariantKind, Severity, Stage, ThreadScope, ThreadStatus

from . import Finding

if TYPE_CHECKING:
    from . import RuleContext


def standalone_uses_stable_canon(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None or not ctx.episode.standalone:
        return
    episode = ctx.episode
    delta = ctx.repo.delta(episode.episode_id)
    if delta is not None and delta.facts_superseded:
        yield Finding(
            rule=standalone_uses_stable_canon.__name__,
            severity=Severity.ERROR,
            message=(
                f"standalone episode supersedes facts {delta.facts_superseded}; a standalone "
                "episode may only rely on canon established before this season, not rewrite it"
            ),
        )
    # A standalone episode may *plant* series material — that is the crumb, and seeding lightly
    # across self-contained episodes is exactly what keeps an ending compressible. What it may not do
    # is pick up or resolve a thread, because either requires the listener to have heard something
    # else first. Only the delta distinguishes the two; `episode.threads` records mere contact.
    if delta is not None:
        for thread_id in (*delta.threads_advanced, *delta.threads_closed):
            thread = ctx.repo.threads.by_id(thread_id)
            if thread is None or thread.scope is not ThreadScope.SERIES:
                continue
            verb = "closes" if thread_id in delta.threads_closed else "advances"
            yield Finding(
                rule=standalone_uses_stable_canon.__name__,
                severity=Severity.ERROR,
                message=(
                    f"standalone episode {verb} series-scope thread {thread_id!r}; planting a crumb "
                    "is fine, but picking one up requires the listener to have heard an earlier "
                    "episode. Set standalone: false or move this to an arc episode"
                ),
            )

        crumb_cap = ctx.season_arc.crumbs_per_episode_max if ctx.season_arc else 2
        planted = [
            t
            for t in delta.threads_opened
            if (thread := ctx.repo.threads.by_id(t)) is not None
            and thread.scope is not ThreadScope.EPISODE
        ]
        if len(planted) > crumb_cap:
            yield Finding(
                rule=standalone_uses_stable_canon.__name__,
                severity=Severity.ERROR,
                message=(
                    f"episode plants {len(planted)} arc crumbs ({', '.join(planted)}) against a "
                    f"budget of {crumb_cap}; crumbs must never outweigh the A-plot"
                ),
            )
    if delta is not None and not delta.reset_restored:
        yield Finding(
            rule=standalone_uses_stable_canon.__name__,
            severity=Severity.ERROR,
            message=(
                "standalone episode's delta has reset_restored=false; a standalone episode "
                "must restore the reset contract by its Final Image"
            ),
        )


def delta_present_when_logged(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    if ctx.episode.stage.order() < Stage.LOGGED.order():
        return
    if ctx.repo.delta(ctx.episode.episode_id) is None:
        yield Finding(
            rule=delta_present_when_logged.__name__,
            severity=Severity.ERROR,
            message=(
                f"episode is at stage {ctx.episode.stage.value!r} but has no continuity "
                "delta file"
            ),
        )


def _delta_text(delta: ContinuityDelta) -> str:
    parts: list[str] = [fact.statement for fact in delta.facts_added]
    parts.extend(delta.facts_superseded)
    parts.extend(delta.threads_opened)
    parts.extend(delta.threads_advanced)
    parts.extend(delta.threads_closed)
    parts.extend(change.change for change in delta.character_changes)
    parts.extend(delta.motifs_used)
    parts.extend(delta.gags_used)
    parts.extend(delta.new_recurring_characters)
    return "\n".join(parts)


def invariants_respected(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    delta = ctx.repo.delta(ctx.episode.episode_id)
    if delta is None:
        return
    text = _delta_text(delta).lower()
    for invariant in ctx.repo.invariants.invariants:
        for tripwire in invariant.tripwires:
            if tripwire.lower() not in text:
                continue
            if invariant.kind is InvariantKind.NOT_BEFORE:
                if invariant.until_season is not None and ctx.episode.season < invariant.until_season:
                    yield Finding(
                        rule=invariants_respected.__name__,
                        severity=invariant.severity,
                        message=(
                            f"delta trips invariant {invariant.invariant_id!r} ({invariant.rule}) "
                            f"before season {invariant.until_season}: matched {tripwire!r}"
                        ),
                    )
            else:
                yield Finding(
                    rule=invariants_respected.__name__,
                    severity=invariant.severity,
                    message=(
                        f"delta trips {invariant.kind.value} invariant {invariant.invariant_id!r} "
                        f"({invariant.rule}): matched {tripwire!r}"
                    ),
                )


def threads_resolve(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    known = {t.thread_id for t in ctx.repo.threads.threads}
    for thread_id in ctx.episode.threads:
        if thread_id not in known:
            yield Finding(
                rule=threads_resolve.__name__,
                severity=Severity.ERROR,
                message=f"episode.threads references unknown thread {thread_id!r}",
            )
    delta = ctx.repo.delta(ctx.episode.episode_id)
    if delta is not None:
        for thread_id in (*delta.threads_opened, *delta.threads_advanced, *delta.threads_closed):
            if thread_id not in known:
                yield Finding(
                    rule=threads_resolve.__name__,
                    severity=Severity.ERROR,
                    message=f"continuity delta references unknown thread {thread_id!r}",
                )


def thread_close_targets(ctx: "RuleContext") -> Iterable[Finding]:
    """Series-wide: needs the whole broadcast order to know what has passed."""
    if ctx.episode is not None:
        return
    episode_ids = ctx.repo.episode_ids()
    if not episode_ids:
        return
    latest_id = episode_ids[-1]
    latest_season = ctx.repo.episode(latest_id).season
    open_statuses = {ThreadStatus.OPEN, ThreadStatus.ADVANCING, ThreadStatus.DORMANT}
    for thread in ctx.repo.threads.threads:
        if thread.target_close is None or thread.status not in open_statuses:
            continue
        target = thread.target_close
        if EPISODE_DIR_RE.match(target):
            passed = target in episode_ids and target <= latest_id
        else:
            try:
                season = int(target)
            except ValueError:
                continue
            passed = season < latest_season
        if passed:
            yield Finding(
                rule=thread_close_targets.__name__,
                severity=Severity.WARNING,
                message=(
                    f"thread {thread.thread_id!r} targets close by {target!r}, which has "
                    f"passed, but the thread is still {thread.status.value}"
                ),
            )


def ledger_cell_unique(ctx: "RuleContext") -> Iterable[Finding]:
    """Series-wide: the anti-repetition guarantee."""
    if ctx.episode is not None:
        return
    seen: dict[str, str] = {}
    for episode in ctx.repo.episodes():
        if episode.cell is None:
            continue
        key = episode.cell.key()
        if key in seen:
            yield Finding(
                rule=ledger_cell_unique.__name__,
                severity=Severity.ERROR,
                message=(
                    f"{episode.episode_id} and {seen[key]} share ledger cell key {key!r}"
                ),
            )
        else:
            seen[key] = episode.episode_id


def ledger_cooldowns(ctx: "RuleContext") -> Iterable[Finding]:
    """Series-wide, broadcast order."""
    if ctx.episode is not None:
        return
    episodes = [e for e in ctx.repo.episodes() if e.cell is not None]
    cooldown = ctx.repo.series.dedupe.pairing_cooldown
    for i, episode in enumerate(episodes):
        if i > 0:
            previous = episodes[i - 1]
            for attribute in ("story_engine", "escalation_shape", "ending_type"):
                current_value = getattr(episode.cell, attribute)
                if current_value == getattr(previous.cell, attribute):
                    yield Finding(
                        rule=ledger_cooldowns.__name__,
                        severity=Severity.WARNING,
                        message=(
                            f"{episode.episode_id} repeats {attribute}="
                            f"{current_value!r} from the immediately preceding episode "
                            f"{previous.episode_id}"
                        ),
                    )
        if episode.cell.pairing and not is_core_duo(ctx.repo, episode.cell.pairing):
            window = episodes[max(0, i - cooldown) : i]
            for earlier in window:
                if earlier.cell.pairing == episode.cell.pairing:
                    yield Finding(
                        rule=ledger_cooldowns.__name__,
                        severity=Severity.WARNING,
                        message=(
                            f"{episode.episode_id} reuses pairing {episode.cell.pairing} from "
                            f"{earlier.episode_id}, inside the {cooldown}-episode cooldown"
                        ),
                    )


def episode_in_ledger(ctx: "RuleContext") -> Iterable[Finding]:
    if ctx.episode is None:
        return
    if ctx.episode.stage.order() < Stage.LOGGED.order():
        return
    known = {entry.episode_id for entry in ctx.repo.ledger.entries}
    if ctx.episode.episode_id not in known:
        yield Finding(
            rule=episode_in_ledger.__name__,
            severity=Severity.ERROR,
            message=(
                f"episode is at stage {ctx.episode.stage.value!r} but has no entry in "
                "canon/ledger.usage.yaml"
            ),
        )


def truth_page_present(ctx: "RuleContext") -> Iterable[Finding]:
    """What really happened is written before anything is drafted. See framework/long-run.md."""
    if ctx.episode is None or ctx.episode.stage.order() < Stage.DRAFTED.order():
        return
    path = ctx.repo.episode_file(ctx.episode.episode_id, TRUTH_FILE)
    if not path.is_file() or not path.read_text(encoding="utf-8").strip():
        yield Finding(
            rule=truth_page_present.__name__,
            severity=Severity.WARNING,
            message=f"no {TRUTH_FILE}: write down what really happened before drafting",
        )


#: Shorter runs than this repeat by chance ("in the middle of the").
_ECHO_WORDS = 7


def _spoken_runs(script) -> set[str]:
    runs: set[str] = set()
    for line in script.lines():
        if not line.kind.is_spoken():
            continue
        words = re.findall(r"[a-z']+", line.text.lower().replace("\u2019", "'"))
        runs.update(
            " ".join(words[i : i + _ECHO_WORDS]) for i in range(len(words) - _ECHO_WORDS + 1)
        )
    return runs


def echoed_phrases(ctx: "RuleContext") -> Iterable[Finding]:
    """Series-wide: a writer with no memory of its own output reuses lines, not only plots."""
    if ctx.episode is not None:
        return
    from dramakit.errors import ParseError
    from dramakit.script import load_script

    first_used: dict[str, str] = {}
    for episode_id in ctx.repo.episode_ids():
        try:
            runs = _spoken_runs(load_script(ctx.repo, episode_id))
        except (FileNotFoundError, ParseError):
            continue
        for run in sorted(runs):
            earlier = first_used.setdefault(run, episode_id)
            if earlier != episode_id:
                yield Finding(
                    rule=echoed_phrases.__name__,
                    severity=Severity.WARNING,
                    message=f"{run!r} was already used in {earlier}; reword it unless it is meant",
                    episode_id=episode_id,
                )
