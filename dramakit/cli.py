"""The `drama` command line.

Thin glue: every command resolves a `SeriesRepo` and hands off to a module. Heavy imports are
deferred so that a broken subsystem cannot stop unrelated commands from running.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import typer

from .errors import DramaKitError
from .loader import SeriesRepo, find_repo_root, list_series_ids
from .schemas import Approval, Stage
from .schemas.enums import GATED_STAGES

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Production tooling for a long-running, mostly AI-written audio drama.",
)

_state: dict[str, str | None] = {"series": None}


@app.callback()
def main(
    series: str = typer.Option(
        None, "--series", "-s", help="Series id; only needed when the repository holds several."
    ),
) -> None:
    _state["series"] = series


def _repo() -> SeriesRepo:
    return SeriesRepo.discover(_state["series"])


def _fail(message: str) -> None:
    typer.secho(message, fg=typer.colors.RED, err=True)
    raise typer.Exit(code=1)


# --------------------------------------------------------------------------- inspection


@app.command()
def status() -> None:
    """Print the production board."""
    from .index import render_board

    typer.echo(render_board(_repo()))


@app.command("series-list")
def series_list() -> None:
    """List the series in this repository."""
    root = find_repo_root()
    ids = list_series_ids(root)
    if not ids:
        typer.echo("no series found")
        return
    for series_id in ids:
        typer.echo(series_id)


@app.command()
def beats(
    scale: str = typer.Option("episode", "--scale", help="episode, season or series."),
) -> None:
    """Print a beat sheet from the framework."""
    from . import framework

    loaders = {
        "episode": framework.load_episode_beats,
        "season": framework.load_season_beats,
        "series": framework.load_series_beats,
    }
    if scale not in loaders:
        _fail(f"unknown scale {scale!r}; expected one of {', '.join(loaders)}")
    sheet = loaders[scale](find_repo_root())
    typer.echo(sheet.name)
    for beat in sheet.beats:
        marks = []
        if beat.pillar:
            marks.append("pillar")
        if beat.single_scene:
            marks.append("single-scene")
        suffix = f"  [{', '.join(marks)}]" if marks else ""
        where = beat.act or (f"{beat.at_pct:.0%}" if beat.at_pct is not None else "")
        typer.echo(f"{beat.order:2d}. {beat.name:<24} {where:<12}{suffix}")


# ------------------------------------------------------------------------------ writing


@app.command()
def context(
    episode_id: str = typer.Argument(..., help="Episode id, e.g. S01E04."),
    stage: str = typer.Option(..., "--stage", help="Pipeline stage to assemble a pack for."),
    scene: int = typer.Option(None, "--scene", help="Scene number; required for --stage draft."),
    report: bool = typer.Option(False, "--report", help="Print the token budget table instead."),
) -> None:
    """Assemble the context pack for a stage. This is what a writing model should read."""
    from .context import build_pack

    pack = build_pack(_repo(), episode_id, stage, scene=scene)
    if pack.over_budget() and not report:
        _fail(f"context exceeds budget ({pack.est_tokens()}/{pack.budget}); review with --report before drafting")
    typer.echo(pack.report() if report else pack.render())
    if pack.over_budget():
        typer.secho(
            f"pack is over budget: {pack.est_tokens()} of {pack.budget} tokens",
            fg=typer.colors.YELLOW,
            err=True,
        )


#: stage -> numeric prefix of its prompt file under prompts/. A glob resolves the
#: rest of the filename so a rename does not break this mapping.
_STAGE_PROMPT_PREFIX: dict[str, str] = {
    "premise": "20",
    "beats": "30",
    "scenes": "40",
    "draft": "50",
    "voice": "60",
    "continuity": "70",
}


def _find_stage_prompt(stage: str) -> Path | None:
    root = find_repo_root()
    prefix = _STAGE_PROMPT_PREFIX.get(stage)
    if prefix is None:
        return None
    matches = sorted((root / "prompts").glob(f"{prefix}-*.md"))
    return matches[0] if matches else None


@app.command()
def brief(
    episode_id: str = typer.Argument(None, help="Episode id, e.g. S01E04."),
    stage: str = typer.Option(None, "--stage", help="Pipeline stage to assemble a brief for."),
    scene: int = typer.Option(None, "--scene", help="Scene number; required for --stage draft."),
    out: Path = typer.Option(None, "--out", help="Write the brief to this file instead of stdout."),
    list_stages: bool = typer.Option(
        False, "--list-stages", help="Print the available stages and exit."
    ),
) -> None:
    """One pasteable block: the stage prompt plus its context pack, for use outside Cursor."""
    from .context import STAGES, build_pack

    if list_stages:
        for name in STAGES:
            typer.echo(name)
        return
    if episode_id is None or stage is None:
        _fail("brief requires an episode id and --stage unless --list-stages is passed")

    root = find_repo_root()
    prompt_path = _find_stage_prompt(stage)

    try:
        pack = build_pack(_repo(), episode_id, stage, scene=scene)
    except ValueError as exc:
        _fail(str(exc))

    parts: list[str] = []
    if prompt_path is not None:
        rel = prompt_path.relative_to(root)
        parts.append(f"# Brief for {episode_id} — stage: {stage} — prompt: {rel}")
        parts.append(prompt_path.read_text(encoding="utf-8"))
    else:
        typer.secho(
            f"no prompt file found for stage {stage!r}; printing the pack only",
            fg=typer.colors.YELLOW,
            err=True,
        )
        parts.append(f"# Brief for {episode_id} — stage: {stage} — prompt: (not found)")
    parts.append("---")
    parts.append(pack.render())
    brief_text = "\n\n".join(parts)
    if len(brief_text) // 4 > pack.budget:
        _fail(f"brief including prompt exceeds budget ({len(brief_text) // 4}/{pack.budget}); reduce context explicitly")

    if out is not None:
        out.write_text(brief_text, encoding="utf-8")
        typer.echo(f"wrote {out} ({len(brief_text) // 4} estimated tokens)")
    else:
        typer.echo(brief_text)

    if pack.over_budget():
        typer.secho(
            f"pack is over budget: {pack.est_tokens()} of {pack.budget} tokens",
            fg=typer.colors.YELLOW,
            err=True,
        )


@app.command()
def validate(
    episode_id: str = typer.Argument(None, help="Episode id; omit to check the whole series."),
) -> None:
    """Run every validator rule. Exits non-zero when there are errors."""
    from .validate import validate_episode, validate_series

    repo = _repo()
    report = validate_episode(repo, episode_id) if episode_id else validate_series(repo)
    output = report.render()
    if output.strip():
        typer.echo(output)
    errors, warnings = len(report.errors()), len(report.warnings())
    summary = f"{errors} error(s), {warnings} warning(s)"
    typer.secho(
        summary,
        fg=typer.colors.RED if errors else (typer.colors.YELLOW if warnings else typer.colors.GREEN),
    )
    if errors:
        raise typer.Exit(code=1)


@app.command()
def stage(
    episode_id: str = typer.Argument(...),
    to: str = typer.Option(..., "--to", help="Stage to advance to."),
    by: str = typer.Option(None, "--by", help="Approver; required for gated stages."),
    at: str = typer.Option(None, "--at", help="Approval timestamp; defaults to now."),
    force: bool = typer.Option(False, "--force", help="Advance even if validation fails."),
) -> None:
    """Advance an episode's stage once validation is clean."""
    from datetime import datetime, timezone

    from .validate import validate_episode

    repo = _repo()
    try:
        target = Stage(to)
    except ValueError:
        _fail(f"unknown stage {to!r}; expected one of {', '.join(s.value for s in Stage)}")
    episode = repo.episode(episode_id).model_copy(deep=True)

    if target in GATED_STAGES and episode.approval_for(target) is None:
        if not by:
            _fail(
                f"stage {target.value!r} is a human approval gate; pass --by to record who "
                "approved it"
            )
        episode.approvals.append(
            Approval(
                stage=target,
                by=by,
                at=at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            )
        )

    episode.stage = target
    report = validate_episode(repo, episode_id, candidate=episode)
    if report.errors() and not force:
        typer.echo(report.render())
        _fail(
            f"{episode_id} does not validate at stage {target.value!r}; fix the errors or pass "
            "--force"
        )
    repo.save_episode(episode)
    typer.secho(f"{episode_id} is now {target.value}", fg=typer.colors.GREEN)


@app.command()
def suggest(
    count: int = typer.Option(5, "--count", "-n", help="How many premise cells to suggest."),
) -> None:
    """Suggest unused cells in the premise space, least-used first."""
    from .dedupe import next_cell_suggestions

    cells = next_cell_suggestions(_repo(), count)
    if not cells:
        typer.echo("no available cells; widen the cast, locations or theme facets")
        return
    for i, cell in enumerate(cells, 1):
        typer.echo(
            f"{i}. engine={cell.story_engine}  pairing={'+'.join(cell.pairing)}  "
            f"location={cell.primary_location}  escalation={cell.escalation_shape.value}  "
            f"ending={cell.ending_type.value}\n   facet: {cell.theme_facet}"
        )


@app.command()
def ledger(episode_id: str = typer.Argument(...)) -> None:
    """Record an episode's premise cell in the usage ledger."""
    from .dedupe import append_to_ledger

    updated = append_to_ledger(_repo(), episode_id)
    typer.secho(
        f"recorded {episode_id}; ledger holds {len(updated.entries)} episode(s)",
        fg=typer.colors.GREEN,
    )


# ------------------------------------------------------------------------------- output


@app.command()
def estimate(episode_id: str = typer.Argument(...)) -> None:
    """Estimate runtime from word counts."""
    from .estimate import estimate_runtime, within_target
    from .script import load_script

    repo = _repo()
    result = estimate_runtime(load_script(repo, episode_id), repo.series)
    target = repo.series.format.runtime_target_minutes
    typer.echo(f"{episode_id}: {result.minutes:.1f} min estimated, target {target} min")
    typer.echo(f"  words {result.word_count}, cues {result.cue_seconds:.0f}s, pauses {result.pause_seconds:.0f}s")
    for kind, seconds in sorted(result.by_kind_seconds.items(), key=lambda kv: kv[0].value):
        typer.echo(f"  {kind.value:<10} {seconds / 60:.1f} min")
    if not within_target(result, repo.series):
        typer.secho("outside the runtime tolerance", fg=typer.colors.YELLOW)


@app.command()
def export(
    episode_id: str = typer.Argument(...),
    out: Path = typer.Option(None, "--out", help="Output directory; defaults to the build dir."),
) -> None:
    """Write the audio manifest, human recording script and cue sheet."""
    from .export import export_episode

    result = export_episode(_repo(), episode_id, out_dir=out)
    typer.echo(f"{result.line_count} lines: {result.human_line_count} human, {result.ai_line_count} synthesised")
    typer.echo(f"  {result.lines_path}")
    typer.echo(f"  {result.human_record_path}")
    typer.echo(f"  {result.cue_sheet_path}")
    changed = len(result.changed_line_ids)
    if result.unchanged_line_ids:
        typer.secho(
            f"{changed} line(s) changed since the last export; {len(result.unchanged_line_ids)} "
            "can be reused",
            fg=typer.colors.GREEN,
        )


@app.command()
def calibrate(
    observations: Path = typer.Argument(
        ..., help="CSV of episode_id,seconds giving real recorded durations."
    ),
    write: bool = typer.Option(False, "--write", help="Save the tuned rates into series.yaml."),
) -> None:
    """Tune the words-per-minute constants from real recorded durations."""
    from .estimate import calibrate as solve
    from .io import write_yaml
    from .script import load_script

    repo = _repo()
    pairs = []
    with observations.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            pairs.append((load_script(repo, row["episode_id"].strip()), float(row["seconds"])))
    if not pairs:
        _fail(f"no observations in {observations}")

    tuned = solve(pairs, repo.series)
    if tuned == repo.series.wpm:
        typer.secho(
            "not enough usable observations to re-solve; rates left unchanged",
            fg=typer.colors.YELLOW,
        )
        return
    typer.echo(json.dumps(tuned.model_dump(), indent=2))
    if write:
        repo.series.wpm = tuned
        write_yaml(repo.series_dir / "series.yaml", repo.series)
        typer.secho("written to series.yaml", fg=typer.colors.GREEN)


@app.command()
def index() -> None:
    """Regenerate every index and the production board."""
    from .index import write_indexes

    for path in write_indexes(_repo()):
        typer.echo(str(path))


# --------------------------------------------------------------------------- scaffolding


@app.command("new-series")
def new_series_cmd(
    series_id: str = typer.Argument(...),
    title: str = typer.Option("", "--title"),
    lead_id: str = typer.Option("char-lead", "--lead-id"),
    narrator_id: str = typer.Option("char-narrator", "--narrator-id"),
) -> None:
    """Create a new series tree."""
    from .scaffold import new_series

    path = new_series(
        find_repo_root(), series_id, title=title, lead_id=lead_id, narrator_id=narrator_id
    )
    typer.secho(f"created {path}", fg=typer.colors.GREEN)
    typer.echo("next: fill in the bible with prompts/00-series-bible.md")


@app.command("new-season")
def new_season_cmd(
    season: int = typer.Argument(...),
    episodes: int = typer.Option(None, "--episodes", help="Defaults to the series format."),
    title: str = typer.Option("", "--title"),
) -> None:
    """Create a season arc and its episode directories."""
    from .scaffold import new_season

    path = new_season(_repo(), season, episode_count=episodes, title=title)
    typer.secho(f"created {path}", fg=typer.colors.GREEN)
    typer.echo("next: break the season with prompts/10-season-plan.md")


@app.command("new-episode")
def new_episode_cmd(
    season: int = typer.Argument(...),
    episode: int = typer.Argument(...),
    title: str = typer.Option("", "--title"),
) -> None:
    """Create a single episode directory."""
    from .scaffold import new_episode

    path = new_episode(_repo(), season, episode, title=title)
    typer.secho(f"created {path}", fg=typer.colors.GREEN)


def run() -> None:
    try:
        app()
    except DramaKitError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        sys.exit(1)


if __name__ == "__main__":
    run()
