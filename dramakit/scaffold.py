"""Creating new series, seasons, and episodes.

Every writer here goes through a pydantic model and `write_yaml`: nothing constructs the
YAML text directly, so a scaffolded file cannot drift from the schema it will later be
loaded against. Markdown stubs are rendered from jinja2 templates defined below, sourced
from the framework's own beat sheets rather than hardcoded prose, so a change to the
method (a beat renamed, an act's percentage span moved) flows straight into new stubs.
"""

from __future__ import annotations

import re
from pathlib import Path
from textwrap import dedent

import jinja2

from .errors import RepoError
from .framework import BeatDef, load_episode_beats, load_season_beats
from .io import write_text, write_yaml
from .loader import (
    BEATS_FILE,
    PREMISE_FILE,
    SCENES_FILE,
    SCRIPT_FILE,
    SUMMARY_FILE,
    SeriesRepo,
)
from .schemas import (
    ArcBeat,
    Character,
    CharacterRole,
    Endgame,
    Episode,
    FranchiseType,
    HumanPerformer,
    InvariantFile,
    NarrationConfig,
    Performer,
    Pronunciation,
    SeasonArc,
    Series,
    SeriesArc,
    Stage,
    ThreadFile,
    UsageLedger,
    VoiceSpec,
    format_episode_id,
)

#: A generative writer with a fixed weekly container is the safest default engine to
#: scaffold into: episodes are order-independent from the start (see
#: framework/stc-tv/franchise-types.yaml), and the arc-density fallback below matches it.
DEFAULT_FRANCHISE_TYPE = FranchiseType.BLANK_OF_THE_WEEK

#: Used in a scaffolded script/premise stub until the premise stage picks a real one.
PLACEHOLDER_LOCATION_ID = "loc-tbd"

_FALLBACK_ARC_DENSITY = 0.25


def _title_case(identifier: str) -> str:
    return " ".join(word.capitalize() for word in re.split(r"[-_]+", identifier) if word)


def _character_display_name(character_id: str) -> str:
    """`char-mara` -> `Mara`. Falls back to the whole id if there is no prefix."""
    _, _, tail = character_id.partition("-")
    return _title_case(tail or character_id)


# --------------------------------------------------------------------------- templates

_BIBLE_PROSE_TEMPLATES: dict[str, jinja2.Template] = {
    "premise.md": jinja2.Template(
        dedent(
            """\
            # {{ series.title }} — Premise

            _TBD — the one-paragraph pitch: what the show is, who is in it, and why an
            episode happens every week._
            """
        )
    ),
    "tone.md": jinja2.Template(
        dedent(
            """\
            # {{ series.title }} — Tone

            _TBD — comparable shows, register (comic/serious/mixed), and the sound of the
            prose itself._
            """
        )
    ),
    "world.md": jinja2.Template(
        dedent(
            """\
            # {{ series.title }} — World

            _TBD — the setting's rules, what makes it distinct, and what a listener needs
            to accept once at the start and never be told again._
            """
        )
    ),
    "style.md": jinja2.Template(
        dedent(
            """\
            # {{ series.title }} — Style Guide

            _TBD — sentence-level house style for narration and dialogue: what this show
            never does, borrowed from `framework/narration-doctrine.md`._
            """
        )
    ),
}

_PREMISE_TEMPLATE = jinja2.Template(
    dedent(
        """\
        # {{ episode_id }} — Premise

        ## Logline

        _TBD — one sentence: hero, goal, obstacle, stakes, in the shape of what happens._

        ## Story DNA

        - **Hero:** {{ lead_name }}
        - **Goal:** _TBD_
        - **Obstacle:** _TBD_
        - **Stakes:** _TBD_

        ## Ledger Cell

        Choose this cell against `canon/ledger.usage.yaml`: pick an unused, or
        least-used, combination rather than the first one that comes to mind.

        - **Story engine:** _TBD_
        - **Pairing:** _TBD_
        - **Primary location:** _TBD_
        - **Escalation shape:** _TBD_
        - **Theme facet:** _TBD_
        - **Ending type:** _TBD_

        ## Season Arc Beats Served

        {% if arc_beats -%}
        {% for beat in arc_beats %}
        - `{{ beat.beat_id }}` (target episode {{ beat.target_episode }}): {{ beat.description }}
        {% endfor -%}
        {% else -%}
        None. This episode is not currently slotted against a season-arc beat and should
        stay standalone.
        {% endif %}
        """
    )
)

_BEATS_TEMPLATE = jinja2.Template(
    dedent(
        """\
        # {{ episode_id }} — Beats

        {% for letter in storyline_letters %}
        # Storyline {{ letter }}

        {% for act in acts %}
        ## {{ act.name }} ({{ act.start_pct }}\u2013{{ act.end_pct }}%)

        {% for beat in beats_by_act.get(act.id, []) %}
        ### {{ beat.name }}{% if beat.pillar %} \u2605 pillar{% endif %}

        > {{ beat.purpose }}

        {% endfor %}
        {% endfor %}
        {% endfor %}
        """
    )
)

_SCENES_TEMPLATE = jinja2.Template(
    dedent(
        """\
        # {{ episode_id }} — Scene Cards

        A card with no emotional turn should be a line of narration instead.

        {{ table }}
        """
    )
)

_SCRIPT_TEMPLATE = jinja2.Template(
    dedent(
        """\
        ---
        episode_id: {{ episode_id }}
        title: {{ title | tojson }}
        ---

        ## SCENE 1 \u2014 {{ scene_slug }}
        @location: {{ location }}
        @cast: {{ lead_id }}
        @time: night
        @act: cold_open
        @beats: opening_image

        AMBIENCE: {{ ambience }}

        NARRATION: {{ narration }}

        {{ lead_name }}: {{ dialogue }}
        """
    )
)

_SUMMARY_TEMPLATE = jinja2.Template(
    dedent(
        """\
        # {{ episode_id }} — Rolling Summary

        _TBD — replace with the finished episode's summary once it is voiced._

        Keep this under about 150 words: it is what keeps later context packs bounded as
        the series grows past what any single prompt can hold in full.
        """
    )
)


def _markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    def render_row(cells: list[str]) -> str:
        return "| " + " | ".join(cell if cell else " " for cell in cells) + " |"

    lines = [render_row(headers), render_row(["---"] * len(headers))]
    lines.extend(render_row(row) for row in rows)
    return "\n".join(lines)


# ------------------------------------------------------------------------------ series


def new_series(
    root: Path,
    series_id: str,
    *,
    title: str = "",
    lead_id: str = "char-lead",
    narrator_id: str = "char-narrator",
) -> Path:
    series_dir = root / "series" / series_id
    if series_dir.exists():
        raise RepoError(f"series directory already exists: {series_dir}")

    display_title = title or _title_case(series_id)

    series = Series(
        series_id=series_id,
        title=display_title,
        franchise_type=DEFAULT_FRANCHISE_TYPE,
        lead_character_id=lead_id,
        narration=NarrationConfig(narrator_character_id=narrator_id),
        human=HumanPerformer(character_id=lead_id),
    )
    write_yaml(series_dir / "series.yaml", series)

    narrator = Character(
        character_id=narrator_id,
        name=_character_display_name(narrator_id),
        role=CharacterRole.NARRATOR,
        performer=Performer.AI,
        voice=VoiceSpec(provider="placeholder", voice_id=f"{narrator_id}-voice"),
    )
    lead = Character(
        character_id=lead_id,
        name=_character_display_name(lead_id),
        role=CharacterRole.LEAD,
        performer=Performer.HUMAN,
    )
    write_yaml(series_dir / "bible" / "characters" / f"{narrator_id}.yaml", narrator)
    write_yaml(series_dir / "bible" / "characters" / f"{lead_id}.yaml", lead)

    write_yaml(series_dir / "bible" / "pronunciation.yaml", Pronunciation())

    for filename, template in _BIBLE_PROSE_TEMPLATES.items():
        write_text(series_dir / "bible" / filename, template.render(series=series))

    write_yaml(series_dir / "canon" / "invariants.yaml", InvariantFile())
    write_yaml(series_dir / "canon" / "threads.yaml", ThreadFile())
    write_yaml(series_dir / "canon" / "ledger.usage.yaml", UsageLedger())

    write_yaml(
        series_dir / "arcs" / "series-arc.yaml",
        SeriesArc(title=f"{display_title} Series Arc"),
    )
    write_yaml(series_dir / "arcs" / "endgame.yaml", Endgame())

    (series_dir / "episodes").mkdir(parents=True, exist_ok=True)

    return series_dir


# ------------------------------------------------------------------------------ season


def new_season(
    repo: SeriesRepo,
    season: int,
    *,
    episode_count: int | None = None,
    title: str = "",
) -> Path:
    path = repo.season_arc_path(season)
    if path.exists():
        raise RepoError(f"season arc already exists: {path}")

    count = episode_count if episode_count is not None else repo.series.format.episodes_per_season

    sheet = load_season_beats(repo.root)
    resolved = sheet.resolve_to_episodes(count)

    recommended = (sheet.raw.get("arc_density") or {}).get("recommended") or {}
    arc_density = recommended.get(repo.series.franchise_type.value, _FALLBACK_ARC_DENSITY)

    beats = [
        ArcBeat(
            beat_id=beat.id,
            description=beat.purpose,
            target_episode=resolved.get(beat.id),
        )
        for beat in sheet.beats
    ]

    arc = SeasonArc(
        season=season,
        title=title or f"Season {season:02d}",
        episode_count=count,
        arc_density=arc_density,
        beats=beats,
    )
    repo.save_season_arc(arc)

    for episode in range(1, count + 1):
        new_episode(repo, season, episode)

    return path


# ----------------------------------------------------------------------------- episode


def new_episode(repo: SeriesRepo, season: int, episode: int, *, title: str = "") -> Path:
    episode_id = format_episode_id(season, episode)
    episode_dir = repo.episode_dir(episode_id)
    if episode_dir.exists():
        raise RepoError(f"episode directory already exists: {episode_dir}")

    ep = Episode(
        episode_id=episode_id,
        season=season,
        episode=episode,
        title=title,
        stage=Stage.SLOTTED,
        runtime_target_minutes=repo.series.format.runtime_target_minutes,
    )
    repo.save_episode(ep)

    for path, content in episode_stub_files(repo, episode_id).items():
        write_text(path, content)

    return episode_dir


def episode_stub_files(repo: SeriesRepo, episode_id: str) -> dict[Path, str]:
    episode = repo.episode(episode_id)
    lead = repo.lead()
    sheet = load_episode_beats(repo.root)
    season_arc = repo.season_arc(episode.season)

    files: dict[Path, str] = {
        repo.episode_file(episode_id, PREMISE_FILE): _render_premise(episode, lead, season_arc),
        repo.episode_file(episode_id, BEATS_FILE): _render_beats(episode, sheet),
        repo.episode_file(episode_id, SCENES_FILE): _render_scenes(repo, episode),
        repo.episode_file(episode_id, SCRIPT_FILE): _render_script(repo, episode, lead, sheet),
        repo.episode_file(episode_id, SUMMARY_FILE): _render_summary(episode),
    }
    return files


def _render_premise(episode: Episode, lead: Character, season_arc: SeasonArc | None) -> str:
    arc_beats = []
    if season_arc is not None:
        arc_beats = [b for b in season_arc.beats if b.target_episode == episode.episode]
    return _PREMISE_TEMPLATE.render(
        episode_id=episode.episode_id,
        lead_name=lead.name,
        arc_beats=arc_beats,
    )


def _render_beats(episode: Episode, sheet) -> str:
    beats_by_act: dict[str, list[BeatDef]] = {}
    for beat in sheet.beats:
        beats_by_act.setdefault(beat.act or "", []).append(beat)
    return _BEATS_TEMPLATE.render(
        episode_id=episode.episode_id,
        storyline_letters=["A", "B"],
        acts=sheet.acts,
        beats_by_act=beats_by_act,
    )


def _render_scenes(repo: SeriesRepo, episode: Episode) -> str:
    n = repo.series.format.scene_count.min
    headers = ["#", "Location", "Cast", "Act", "Beats", "Conflict", "Turn (+/-)"]
    rows = [[str(i), "", "", "", "", "", ""] for i in range(1, n + 1)]
    table = _markdown_table(headers, rows)
    return _SCENES_TEMPLATE.render(episode_id=episode.episode_id, table=table)


def _render_script(repo: SeriesRepo, episode: Episode, lead: Character, sheet) -> str:
    # A stub that references a location with no file fails validation on arrival, so prefer any
    # real location over the placeholder id.
    location = next(
        (loc for loc in (*episode.locations, *sorted(repo.locations)) if loc in repo.locations),
        PLACEHOLDER_LOCATION_ID,
    )
    #: Front matter requires a non-empty title; a freshly slotted episode may not have one yet.
    title = episode.title or f"Untitled \u2014 {episode.episode_id}"
    return _SCRIPT_TEMPLATE.render(
        episode_id=episode.episode_id,
        title=title,
        scene_slug=(episode.title or "COLD OPEN").upper(),
        location=location,
        lead_id=repo.series.lead_character_id,
        lead_name=lead.name.upper(),
        ambience=f"{location.replace('-', ' ')}, low and steady; replace before drafting.",
        narration=(
            f"{lead.name} had no reason yet to expect the day would go sideways. "
            "[placeholder narration \u2014 replace before drafting]"
        ),
        dialogue="[placeholder line \u2014 replace before drafting]",
    )


def _render_summary(episode: Episode) -> str:
    return _SUMMARY_TEMPLATE.render(episode_id=episode.episode_id)
