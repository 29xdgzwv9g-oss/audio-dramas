"""Deterministic context-pack assembly for the generative writer.

A generative writer must never browse the repository. It receives one of these, sized to
a token budget, per pipeline stage. Canon is filtered by the entities actually in play,
never dumped wholesale, which is what makes two hundred episodes tractable to write against.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .dedupe import next_cell_suggestions
from .errors import ParseError
from .framework import BeatSheet, load_episode_beats, load_story_engines, read_doc
from .loader import BEATS_FILE, PREMISE_FILE, SCENES_FILE, TRUTH_FILE, VOICE_EXCERPTS_FILE, SeriesRepo
from .schemas import (
    Character,
    ContinuityDelta,
    Episode,
    Fact,
    LedgerCell,
    LineKind,
    Location,
    Scene,
    Script,
    Stage,
    parse_episode_id,
)

STAGES: tuple[str, ...] = ("premise", "beats", "scenes", "draft", "voice", "continuity")

_RECENT_EPISODES = 3

#: Stages that must see the creator's taste lock. Continuity does not draft prose.
_AUTHORIAL_INTENT_STAGES = frozenset({"premise", "beats", "scenes", "draft", "voice"})
_ANTI_SLOP_CHECKLIST_DOC = "framework/workflow/draft-checklist.md"


@dataclass(frozen=True)
class Section:
    name: str
    body: str

    @property
    def est_tokens(self) -> int:
        """A deliberate rough proxy: four characters to a token."""
        return len(self.body) // 4


@dataclass
class ContextPack:
    stage: str
    episode_id: str
    sections: list[Section]
    budget: int

    def render(self) -> str:
        return "\n\n".join(f"## {section.name}\n\n{section.body}" for section in self.sections)

    def est_tokens(self) -> int:
        return sum(section.est_tokens for section in self.sections)

    def over_budget(self) -> bool:
        return self.est_tokens() > self.budget

    def report(self) -> str:
        width = max((len(s.name) for s in self.sections), default=len("section"))
        lines = [f"{'section':<{width}}  tokens"]
        for section in self.sections:
            lines.append(f"{section.name:<{width}}  {section.est_tokens}")
        total = self.est_tokens()
        status = "OVER BUDGET" if total > self.budget else "within budget"
        lines.append(f"{'TOTAL':<{width}}  {total} / {self.budget}  ({status})")
        return "\n".join(lines)


# ------------------------------------------------------------------------- card helpers


def _character_card(character: Character, *, full: bool) -> str:
    lines = [f"**{character.name}** (`{character.character_id}`) — {character.role.value}"]
    if character.aliases:
        lines.append(f"aliases: {', '.join(character.aliases)}")
    for label, value in (
        ("concept", character.concept),
        ("want", character.want),
        ("need", character.need),
        ("flaw", character.flaw),
        ("broken compass", character.broken_compass),
    ):
        if value:
            lines.append(f"{label}: {value}")
    if full:
        speech = character.speech
        for label, value in (
            ("diction", speech.diction),
            ("rhythm", speech.rhythm),
            ("sentence length", speech.sentence_length),
        ):
            if value:
                lines.append(f"{label}: {value}")
        for label, values in (
            ("verbal tics", speech.verbal_tics),
            ("signature phrases", speech.signature_phrases),
            ("never says", speech.never_says),
        ):
            if values:
                lines.append(f"{label}: {', '.join(values)}")
        if character.voice and character.voice.notes:
            lines.append(f"performance: {character.voice.notes}")
    if character.relationships:
        lines.append("relationships: " + "; ".join(
            f"{cid}: {description}" for cid, description in character.relationships.items()
        ))
    if character.notes:
        lines.append(f"author-only continuity notes (not permission to reveal): {character.notes}")
    return "\n".join(lines)


def _speech_block(character: Character) -> str:
    return _character_card(character, full=True)


def _location_card(location: Location) -> str:
    lines = [f"**{location.name}** (`{location.location_id}`)"]
    for label, value in (
        ("type", location.type),
        ("description", location.description),
        ("story use", location.story_use),
        ("sound bed", location.sound_bed),
    ):
        if value:
            lines.append(f"{label}: {value}")
    if location.sound_cues:
        lines.append(f"sound cues: {', '.join(location.sound_cues)}")
    return "\n".join(lines)


def _cast_cards(repo: SeriesRepo, character_ids: list[str], *, full: bool) -> str:
    cards = [
        _character_card(repo.characters[cid], full=full)
        for cid in character_ids
        if cid in repo.characters
    ]
    return "\n\n".join(cards)


def _beat_sheet_text(sheet: BeatSheet) -> str:
    lines: list[str] = []
    for beat in sheet.beats:
        header = f"- **{beat.name}** (`{beat.id}`)"
        if beat.act:
            header += f" — act {beat.act}"
        if beat.target_pct is not None:
            header += f" — target {beat.target_pct:.0%}"
        lines.append(header)
        if beat.purpose:
            lines.append(f"  purpose: {beat.purpose}")
        if beat.audio_note:
            lines.append(f"  audio: {beat.audio_note}")
    return "\n".join(lines)


def _fact_list_text(facts: list[Fact]) -> str:
    lines = []
    for fact in facts:
        tag = "stable" if fact.stable else "recent"
        entities = ", ".join(fact.entities)
        lines.append(f"- {fact.statement} [{tag}; {fact.established_in}; {entities}]")
    return "\n".join(lines)


def _render_cell(cell: LedgerCell) -> str:
    return (
        f"engine={cell.story_engine}, pairing={'+'.join(cell.pairing)}, "
        f"location={cell.primary_location}, escalation={cell.escalation_shape.value}, "
        f"theme_facet={cell.theme_facet}, ending={cell.ending_type.value}"
    )


def _extract_md_section(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == heading.strip()), None)
    if start is None:
        return ""
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("## "):
            end = i
            break
    return "\n".join(lines[start + 1 : end]).strip()


_SCENE_BLOCK_TEMPLATE = r"(?im)^#{{1,6}}\s*.*\bscene\s+0*{number}\b"


def _extract_scene_block(text: str, scene_number: int) -> str:
    lines = text.splitlines()
    heading_re = re.compile(_SCENE_BLOCK_TEMPLATE.format(number=scene_number))
    start = next((i for i, line in enumerate(lines) if heading_re.match(line.strip())), None)
    if start is None:
        return ""
    heading_level = len(lines[start]) - len(lines[start].lstrip("#"))
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("#"):
            level = len(lines[i]) - len(lines[i].lstrip("#"))
            if level <= heading_level:
                end = i
                break
    return "\n".join(lines[start:end]).strip()


def _read_episode_text(repo: SeriesRepo, episode_id: str, filename: str) -> str:
    path = repo.episode_file(episode_id, filename)
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def _render_scene_lines(scene: Scene) -> str:
    lines = []
    for line in scene.lines:
        if line.kind is LineKind.SILENCE:
            lines.append(f"SILENCE: {line.duration_ms}ms")
        elif line.kind.is_spoken():
            tag = line.speaker_tag or line.speaker or line.kind.value.upper()
            lines.append(f"{tag}: {line.text}")
        else:
            lines.append(f"{line.kind.value.upper()}: {line.text}")
    return "\n".join(lines)


def _render_script(script: Script) -> str:
    blocks = []
    for scene in script.scenes:
        header = f"SCENE {scene.scene_number} — {scene.slug or scene.location}"
        rendered = _render_scene_lines(scene)
        blocks.append(f"{header}\n{rendered}" if rendered else header)
    return "\n\n".join(blocks)


def _try_load_script(repo: SeriesRepo, episode_id: str) -> Script | None:
    """A script that does not exist yet, or does not parse yet, is simply absent context."""
    try:
        from dramakit.script import load_script
    except ImportError:
        return None
    try:
        return load_script(repo, episode_id)
    except (FileNotFoundError, ParseError):
        return None


def _continuity_delta_shape(delta: ContinuityDelta) -> str:
    lines = [f"episode: {delta.episode_id}", f"reset_restored: {delta.reset_restored}"]
    for label, values in (
        ("facts_added", [f.fact_id for f in delta.facts_added]),
        ("threads_opened", delta.threads_opened),
        ("threads_advanced", delta.threads_advanced),
        ("threads_closed", delta.threads_closed),
        ("motifs_used", delta.motifs_used),
        ("gags_used", delta.gags_used),
    ):
        if values:
            lines.append(f"{label}: {', '.join(values)}")
    return "\n".join(lines)


# ------------------------------------------------------------------------ always sections


def _read_repo_doc(repo: SeriesRepo, relative: str) -> str | None:
    """A path under `repo.root`; `None` when it is not there yet.

    Optional authoring documents may not exist for a new series, so every
    caller of this must treat absence as ordinary, not as an error.
    """
    path = repo.root / relative
    return path.read_text(encoding="utf-8") if path.exists() else None


def _authorial_intent_section(repo: SeriesRepo) -> Section | None:
    path = repo.bible_dir / "authorial-intent.md"
    text = path.read_text(encoding="utf-8") if path.exists() else None
    if text is None:
        return None
    lead_in = (
        "This document outranks model taste. A draft that conflicts with it is wrong, "
        "not the document."
    )
    return Section("Authorial Intent", f"{lead_in}\n\n{text}")


def _anti_slop_checklist_section(repo: SeriesRepo) -> Section | None:
    text = _read_repo_doc(repo, _ANTI_SLOP_CHECKLIST_DOC)
    if text is None:
        return None
    return Section("Anti-Slop Checklist", text)


def _series_section(repo: SeriesRepo) -> Section:
    s = repo.series
    lines = [f"id: {s.series_id}", f"title: {s.title}"]
    if s.logline:
        lines.append(f"logline: {s.logline}")
    if s.theme:
        lines.append(f"theme: {s.theme}")
    if s.theme_facets:
        lines.append(f"theme facets: {', '.join(s.theme_facets)}")
    franchise = s.franchise_type.value
    if s.secondary_franchise_type:
        franchise += f" / {s.secondary_franchise_type.value}"
    lines.append(f"franchise type: {franchise}")
    fmt = s.format
    lines.append(
        f"format: {fmt.runtime_target_minutes}min, scenes {fmt.scene_count.min}-{fmt.scene_count.max}, "
        f"cold open: {fmt.cold_open}, tag: {fmt.tag}"
    )
    reset = s.reset_contract
    if reset.persists:
        lines.append(f"persists: {', '.join(reset.persists)}")
    if reset.resets:
        lines.append(f"resets: {', '.join(reset.resets)}")
    return Section("Series", "\n".join(lines))


def _narration_doctrine_section(repo: SeriesRepo, stage: str) -> Section:
    n = repo.series.narration
    vb = repo.series.voice_budget
    narrator_line = f"NARRATION — {n.narrator_character_id}, {n.narrator_person} person, {n.narrator_tense} tense"
    if n.narrator_stance:
        narrator_line += f" ({n.narrator_stance})"
    lines = [
        narrator_line,
        f"narrator knows outcome: {n.narrator_knows_outcome}; performer: {repo.narrator().performer.value}",
        f"INTERIOR — {repo.series.lead_character_id}, first person, present tense",
        (
            f"word share: NARRATION {n.narration_word_share.min:.0%}-{n.narration_word_share.max:.0%}, "
            f"INTERIOR up to {n.interior_word_share.max:.0%}"
        ),
        f"block caps: NARRATION {n.max_narration_block_words}w, INTERIOR {n.max_interior_block_words}w",
        (
            f"scene rules: lead in every scene or reported; max {vb.max_speakers_per_scene} "
            f"speakers per scene; max {vb.max_ai_voices_per_episode} synthesised voices per "
            f"episode; max {vb.max_cross_performer_interruptions} cross-performer interruptions"
        ),
    ]
    if n.long_block_exempt_beats:
        lines.append(f"long-block exempt beats: {', '.join(n.long_block_exempt_beats)}")
    if stage in {"draft", "voice"}:
        doc = read_doc(repo.root, "narration-doctrine.md")
        synthesis = _extract_md_section(doc, "## Writing for synthesis")
        if synthesis:
            lines.append("")
            lines.append(synthesis)
    return Section("Narration Doctrine", "\n".join(lines))


def _episode_section(episode: Episode) -> Section:
    lines = [f"episode: {episode.episode_id} — {episode.title or '(untitled)'}"]
    if episode.logline:
        lines.append(f"logline: {episode.logline}")
    lines.append(f"standalone: {episode.standalone}")
    if episode.cell:
        lines.append(f"cell: {_render_cell(episode.cell)}")
    if episode.cast:
        cast_bits = [
            f"{c.character_id}({c.performer.value}{'' if c.speaking else ', non-speaking'})"
            for c in episode.cast
        ]
        lines.append(f"cast: {', '.join(cast_bits)}")
    if episode.locations:
        lines.append(f"locations: {', '.join(episode.locations)}")
    return Section("Episode", "\n".join(lines))


def _recent_episodes_section(repo: SeriesRepo, episode: Episode) -> Section | None:
    previous = [
        e for e in repo.episodes()
        if parse_episode_id(e.episode_id) < parse_episode_id(episode.episode_id)
        and e.stage.order() >= Stage.LOCKED.order()
        and e.approval_for(Stage.LOCKED) is not None
    ][-_RECENT_EPISODES:]
    blocks = []
    for prior in previous:
        summary = repo.summary(prior.episode_id) or prior.logline
        if summary:
            blocks.append(f"### {prior.episode_id}\n{summary.strip()}")
    if not blocks:
        return None
    return Section("Recent Episodes", "\n\n".join(blocks))


def _relevant_canon_section(repo: SeriesRepo, entities: set[str], episode_id: str) -> Section | None:
    facts = repo.facts_for_entities(entities, before_episode=episode_id, accepted_only=True)
    if not facts:
        return None

    def sort_key(fact: Fact) -> tuple[int, int]:
        try:
            return parse_episode_id(fact.established_in)
        except ValueError:
            return (-1, -1)

    # Do not silently drop old facts. An oversized brief must be resolved before drafting.
    ranked = sorted(facts, key=sort_key, reverse=True)
    return Section("Relevant Canon", _fact_list_text(ranked))


# ------------------------------------------------------------------------- stage sections


def _premise_sections(repo: SeriesRepo, episode: Episode) -> list[Section]:
    sections: list[Section] = []

    arc = repo.season_arc(episode.season)
    if arc and arc.beats:
        lines = [
            f"- {beat.beat_id} ({'delivered' if beat.delivered_in else 'open'}): {beat.description}"
            for beat in arc.beats
        ]
        sections.append(Section("Season Arc", "\n".join(lines)))

    open_threads = repo.threads.open_threads()
    if open_threads:
        lines = [f"- {t.thread_id} [{t.status.value}]: {t.summary or t.title}" for t in open_threads]
        sections.append(Section("Open Threads", "\n".join(lines)))

    previous = repo.previous_episodes(episode.episode_id, 5)
    if previous:
        lines = []
        for prior in previous:
            suffix = f" — {_render_cell(prior.cell)}" if prior.cell else ""
            lines.append(f"- {prior.episode_id}: {prior.logline}{suffix}")
        sections.append(Section("Recent Loglines & Cells", "\n".join(lines)))

    suggestions = next_cell_suggestions(repo)
    if suggestions:
        lines = [f"- {_render_cell(cell)}" for cell in suggestions]
        sections.append(Section("Suggested Premise Cells", "\n".join(lines)))

    if repo.series.banned_phrases:
        lines = [f"- {p}" for p in repo.series.banned_phrases]
        sections.append(Section("Banned Phrases", "\n".join(lines)))

    rules = load_story_engines(repo.root).selection_rules()
    if rules:
        sections.append(Section("Premise Selection Rules", "\n".join(f"- {r}" for r in rules)))

    return sections


def _beats_sections(repo: SeriesRepo, episode: Episode) -> list[Section]:
    sections: list[Section] = []

    sheet = load_episode_beats(repo.root)
    sections.append(Section("Episode Beat Sheet", _beat_sheet_text(sheet)))

    premise_text = _read_episode_text(repo, episode.episode_id, PREMISE_FILE)
    if premise_text:
        sections.append(Section("Episode Premise", premise_text))

    cast_ids = [c.character_id for c in episode.cast]
    cast_text = _cast_cards(repo, cast_ids, full=False)
    if cast_text:
        sections.append(Section("Character Cards", cast_text))

    arc = repo.season_arc(episode.season)
    if arc and episode.arc_beats:
        served = [b for b in arc.beats if b.beat_id in episode.arc_beats]
        if served:
            lines = [f"- {b.beat_id}: {b.description}" for b in served]
            sections.append(Section("Season Arc Beats This Episode Serves", "\n".join(lines)))

    return sections


def _voice_excerpts_section(repo: SeriesRepo, episode_id: str) -> Section | None:
    text = _read_episode_text(repo, episode_id, VOICE_EXCERPTS_FILE)
    if not text:
        return None
    return Section("Voice Excerpts", text)


def _scenes_sections(repo: SeriesRepo, episode: Episode) -> list[Section]:
    sections: list[Section] = []

    sheet = load_episode_beats(repo.root)
    if sheet.acts:
        lines = [f"- {a.name} ({a.start_pct:.0%}\u2013{a.end_pct:.0%})" for a in sheet.acts]
        sections.append(Section("Acts", "\n".join(lines)))

    beats_text = _read_episode_text(repo, episode.episode_id, BEATS_FILE)
    if beats_text:
        sections.append(Section("Episode Beats", beats_text))

    excerpts = _voice_excerpts_section(repo, episode.episode_id)
    if excerpts is not None:
        sections.append(excerpts)

    cast_ids = [c.character_id for c in episode.cast]
    cast_text = _cast_cards(repo, cast_ids, full=False)
    if cast_text:
        sections.append(Section("Character Cards", cast_text))

    loc_cards = [_location_card(repo.locations[lid]) for lid in episode.locations if lid in repo.locations]
    if loc_cards:
        sections.append(Section("Location Cards", "\n\n".join(loc_cards)))

    band = repo.series.format.scene_count
    sections.append(Section("Scene Count Band", f"{band.min}\u2013{band.max} scenes"))

    return sections


def _draft_sections(
    repo: SeriesRepo,
    episode: Episode,
    scene_number: int,
    script: Script | None,
    scene: Scene | None,
    prev_scene: Scene | None,
) -> list[Section]:
    sections: list[Section] = []

    cast_ids = scene.cast if scene else [c.character_id for c in episode.cast]
    cast_text = _cast_cards(repo, cast_ids, full=True)
    if cast_text:
        sections.append(Section("Character Cards", cast_text))

    location_id = scene.location if scene else None
    if location_id and location_id in repo.locations:
        sections.append(Section("Location Card", _location_card(repo.locations[location_id])))

    excerpts = _voice_excerpts_section(repo, episode.episode_id)
    if excerpts is not None:
        sections.append(excerpts)

    scenes_text = _read_episode_text(repo, episode.episode_id, SCENES_FILE)
    if scenes_text:
        sections.append(Section("Episode Scene Outline (plan, not established facts)", scenes_text))
        block = _extract_scene_block(scenes_text, scene_number)
        if block:
            sections.append(Section("Scene Card", block))
    if location_id is None:
        cards = [_location_card(repo.locations[lid]) for lid in episode.locations if lid in repo.locations]
        if cards:
            sections.append(Section("Episode Location Cards", "\n\n".join(cards)))

    if scene and scene.beats:
        sheet = load_episode_beats(repo.root)
        lines = []
        for beat_id in scene.beats:
            beat = sheet.by_id(beat_id)
            lines.append(f"- {beat_id}: {beat.purpose if beat else ''}")
        sections.append(Section("Scene Beats", "\n".join(lines)))

    if prev_scene is not None:
        rendered = _render_scene_lines(prev_scene)
        if rendered:
            sections.append(Section("Previous Scene", rendered))

    entities = {e.upper() for e in cast_ids}
    if location_id:
        entities.add(location_id.upper())
    pron = {k: v for k, v in repo.pronunciation.entries.items() if k.upper() in entities}
    if pron:
        sections.append(Section("Pronunciation", "\n".join(f"- {k}: {v}" for k, v in pron.items())))

    if repo.series.banned_phrases:
        sections.append(Section("Banned Phrases", "\n".join(f"- {p}" for p in repo.series.banned_phrases)))

    return sections


def _voice_sections(repo: SeriesRepo, episode: Episode, script: Script | None) -> list[Section]:
    sections: list[Section] = []
    excerpts = _voice_excerpts_section(repo, episode.episode_id)
    if excerpts is not None:
        sections.append(excerpts)
    if script is None:
        return sections

    speaker_ids = sorted({line.speaker for line in script.lines() if line.speaker})
    blocks = [_speech_block(repo.characters[cid]) for cid in speaker_ids if cid in repo.characters]
    if blocks:
        sections.append(Section("Character Speech Blocks", "\n\n".join(blocks)))

    rendered = _render_script(script)
    if rendered:
        sections.append(Section("Full Script", rendered))

    if repo.pronunciation.entries:
        lines = [f"- {k}: {v}" for k, v in repo.pronunciation.entries.items()]
        sections.append(Section("Pronunciation", "\n".join(lines)))

    if repo.series.banned_phrases:
        sections.append(Section("Banned Phrases", "\n".join(f"- {p}" for p in repo.series.banned_phrases)))

    return sections


def _continuity_sections(repo: SeriesRepo, episode: Episode, script: Script | None) -> list[Section]:
    sections: list[Section] = []

    if script is not None:
        rendered = _render_script(script)
        if rendered:
            sections.append(Section("Full Script", rendered))

    threads = repo.threads.threads
    if threads:
        lines = [f"- {t.thread_id} [{t.status.value}]: {t.summary or t.title}" for t in threads]
        sections.append(Section("Threads", "\n".join(lines)))

    invariants = repo.invariants.invariants
    if invariants:
        lines = [f"- {inv.invariant_id} ({inv.kind.value}): {inv.rule}" for inv in invariants]
        sections.append(Section("Invariants", "\n".join(lines)))

    reset = repo.series.reset_contract
    if reset.persists or reset.resets:
        lines = []
        if reset.persists:
            lines.append(f"persists: {', '.join(reset.persists)}")
        if reset.resets:
            lines.append(f"resets: {', '.join(reset.resets)}")
        sections.append(Section("Reset Contract", "\n".join(lines)))

    previous = repo.previous_episodes(episode.episode_id, 1)
    if previous:
        delta = repo.delta(previous[0].episode_id)
        if delta is not None:
            sections.append(
                Section("Previous Continuity Delta (shape example)", _continuity_delta_shape(delta))
            )

    return sections


# --------------------------------------------------------------------------------- build


def build_pack(
    repo: SeriesRepo, episode_id: str, stage: str, *, scene: int | None = None
) -> ContextPack:
    if stage not in STAGES:
        raise ValueError(f"unknown context stage {stage!r}; expected one of {STAGES}")
    if stage == "draft" and scene is None:
        raise ValueError("the draft stage requires a scene number")

    episode = repo.episode(episode_id)
    sections: list[Section] = [_series_section(repo)]
    if stage in _AUTHORIAL_INTENT_STAGES:
        intent = _authorial_intent_section(repo)
        if intent is not None:
            sections.append(intent)
    sections.append(_narration_doctrine_section(repo, stage))
    sections.append(_episode_section(episode))
    if stage in _AUTHORIAL_INTENT_STAGES:
        invariants = repo.invariants.invariants
        if invariants:
            sections.append(Section("Invariants", "\n".join(
                f"- {inv.invariant_id}: {inv.rule}" for inv in invariants
            )))
        for filename, title in (("series-foundation.md", "Series Foundation"), ("debt-book.md", "Debt Book"), ("long-clocks.md", "Slow Stories (write on the rung marked now; never climb)"), ("mist-rules.md", "Mist Rules"), ("city-snapshot.md", "City Snapshot")):
            path = repo.bible_dir / filename
            if path.exists():
                sections.append(Section(title, path.read_text(encoding="utf-8")))
    if stage == "scenes":
        outline_format = read_doc(repo.root, "scene-outline-format.md")
        if outline_format:
            sections.append(Section("Scene Outline Format", outline_format))
    if stage in {"draft", "voice"}:
        grammar = read_doc(repo.root, "script-format.md")
        if grammar:
            sections.append(Section("Script Format", grammar))

    entities = {c.character_id for c in episode.cast} | set(episode.locations)

    truth = _read_episode_text(repo, episode_id, TRUTH_FILE)
    if truth and stage in _AUTHORIAL_INTENT_STAGES:
        sections.append(Section("The Truth (author-side; never quoted on mic)", truth))

    if stage == "premise":
        sections.extend(_premise_sections(repo, episode))
    elif stage == "beats":
        sections.extend(_beats_sections(repo, episode))
    elif stage == "scenes":
        sections.extend(_scenes_sections(repo, episode))
    elif stage == "draft":
        script = _try_load_script(repo, episode_id)
        scene_obj = script.scene(scene) if script else None
        prev_scene = script.scene(scene - 1) if script and scene > 1 else None
        sections.extend(_draft_sections(repo, episode, scene, script, scene_obj, prev_scene))
        if scene_obj is not None:
            entities |= set(scene_obj.cast)
            entities.add(scene_obj.location)
    elif stage == "voice":
        script = _try_load_script(repo, episode_id)
        sections.extend(_voice_sections(repo, episode, script))
        anti_slop = _anti_slop_checklist_section(repo)
        if anti_slop is not None:
            sections.append(anti_slop)
    elif stage == "continuity":
        script = _try_load_script(repo, episode_id)
        sections.extend(_continuity_sections(repo, episode, script))

    if stage != "premise":
        recent = _recent_episodes_section(repo, episode)
        if recent is not None:
            sections.append(recent)

    canon = _relevant_canon_section(repo, entities, episode_id)
    if canon is not None:
        sections.append(canon)

    sections = [s for s in sections if s.body.strip()]
    return ContextPack(
        stage=stage,
        episode_id=episode_id,
        sections=sections,
        budget=repo.series.context_token_budget,
    )
