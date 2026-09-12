"""End-to-end: one episode from scaffold to audio manifest.

The unit tests cover each module in isolation. This one exists to catch the failures that
only appear when the pieces meet — a scaffolded stub the parser rejects, a validator rule
that fires against an episode that has not been written yet, an export that cannot resolve a
voice. Those are the breakages that would otherwise be found by a human halfway through
writing season one.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml

from dramakit.export import export_episode
from dramakit.loader import SeriesRepo
from dramakit.scaffold import new_season
from dramakit.schemas import (
    Approval,
    CastEntry,
    ContinuityDelta,
    EndingType,
    EscalationShape,
    Fact,
    LedgerCell,
    Performer,
    Stage,
    StoryDNA,
    Storyline,
)
from dramakit.validate import validate_episode, validate_series

_FRAMEWORK_SRC = Path(__file__).resolve().parent.parent / "framework"

# A short-form configuration so a hand-written episode can satisfy every rule without being a
# full twenty-five minute script.
_SERIES = {
    "series_id": "pipeline-series",
    "title": "Small Favours",
    "theme": "what a favour costs the person who grants it",
    "theme_facets": ["the price of being owed", "who gets protected"],
    "franchise_type": "blank_of_the_week",
    "secondary_franchise_type": "buddy_love",
    "format": {
        "runtime_target_minutes": 3,
        "runtime_tolerance_pct": 60.0,
        "scene_count": {"min": 3, "max": 6},
        "episodes_per_season": 3,
    },
    "lead_character_id": "char-mara",
    "narration": {"narrator_character_id": "char-archivist"},
    "human": {"character_id": "char-mara"},
    "reset_contract": {"persists": ["debts owed"], "resets": ["the week's case"]},
}

_CHARACTERS = [
    {
        "character_id": "char-archivist",
        "name": "The Archivist",
        "role": "narrator",
        "performer": "ai",
        "voice": {"provider": "test", "voice_id": "voice-archivist"},
    },
    {"character_id": "char-mara", "name": "Mara", "role": "lead", "performer": "human"},
    {
        "character_id": "char-nora",
        "name": "Nora",
        "role": "main",
        "performer": "ai",
        "speech": {"never_says": ["sorry"]},
        "voice": {"provider": "test", "voice_id": "voice-nora"},
    },
]

_LOCATIONS = [
    {"location_id": "loc-office", "name": "The Office", "sound_bed": "radiator knock"},
    {"location_id": "loc-stairwell", "name": "The Stairwell", "sound_bed": "rain on iron"},
]

_SCRIPT = """---
episode_id: S01E01
title: A Small Favour
---

## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-office
@cast: char-mara
@time: late
@act: cold_open
@beats: opening_image, theme_stated

AMBIENCE: radiator knock, traffic four floors down.

NARRATION: The favour arrived on a Tuesday, which was how she later worked out
that it had been waiting for her to be tired.

INTERIOR: Nobody good knocks at this hour.

MARA: We're closed. Whatever it is, we're closed.

SFX: a knock, three times, unhurried.

## SCENE 2 — THE OFFICE, THE CLIENT
@location: loc-office
@cast: char-mara, char-nora
@time: late
@act: act_one
@beats: set_up, catalyst, debate, break_into_2

AMBIENCE: radiator knock, lower now.

NORA: I need you to lose something for me. A name, off a list.

MARA: Lists have owners. Owners notice.

NORA (flat): This one won't. He can't read anymore.

NARRATION: She should have asked which list. She has said so since, to anyone
who would sit still for it.

MARA: What does it pay?

NORA: It pays what you're owed. That's the whole point of it.

INTERIOR: Say no. Say it now, while it still costs nothing.

MARA: Give me the name.

## SCENE 3 — THE STAIRWELL
@location: loc-stairwell
@cast: char-mara, char-nora
@time: night
@act: act_two
@beats: b_story, fun_and_games, midpoint, bad_guys_close_in, all_is_lost

AMBIENCE: rain on iron, steady, low.

NARRATION: The list was not a list. It was a ledger, and her own name was
four lines above the one she had been paid to remove.

MARA: You knew. You stood in my office and you knew.

NORA: I knew you'd take it either way. That's not the same as lying.

MARA: It's near enough that I can't tell the difference from here--

NORA: --Then stop looking from there.

SILENCE: 1400

MUSIC: low sting, two bars, out.

## SCENE 4 — THE OFFICE, BEFORE DAWN
@location: loc-office
@cast: char-mara, char-nora
@time: dawn
@act: act_three
@beats: dark_night_of_the_soul, break_into_3, finale

AMBIENCE: radiator cold, no traffic.

INTERIOR: I can burn the page, or I can burn the favour. Not both.

NARRATION: What she chose is the reason there is a record of any of this.

MARA: I'm keeping the name on. Mine too. You can tell whoever's counting.

NORA: They'll come for the both of us.

MARA: Then they'll know where to find me. That's more than I had yesterday.

SFX: a page torn cleanly from a ledger.

## SCENE 5 — THE OFFICE, MORNING
@location: loc-office
@cast: char-mara
@time: morning
@act: tag
@beats: final_image

AMBIENCE: radiator knock, traffic four floors down, as before.

NARRATION: The office looked exactly as it had. That was the part she never
managed to explain to anyone.

MARA: We're open.
"""

_BEATS_A = {
    "opening_image": "Mara alone in the office, closed to everyone.",
    "theme_stated": "Mara says a favour is only a job with worse paperwork.",
    "set_up": "The office, the debts, the reputation she trades on.",
    "catalyst": "Nora asks her to remove a name from a list.",
    "debate": "Mara weighs the fee against not knowing whose list it is.",
    "break_into_2": "Mara takes the name.",
    "fun_and_games": "Working the ledger, enjoying being the one who can.",
    "midpoint": "The list is a ledger and Mara's own name is on it.",
    "bad_guys_close_in": "Nora admits she knew, and the count is already running.",
    "all_is_lost": "Mara cannot remove the name without removing herself.",
    "dark_night_of_the_soul": "Mara sits with having been bought cheaply.",
    "break_into_3": "Nora's line about where Mara is standing gives her the answer.",
    "finale": "Mara leaves both names on and says so out loud.",
    "final_image": "The office unchanged, and open.",
}

_BEATS_B = {
    "opening_image": "Nora outside, deciding to come in.",
    "catalyst": "Nora spends a favour she cannot afford.",
    "break_into_2": "Nora lets Mara take the job knowing the cost.",
    "midpoint": "Nora's protection is what put Mara on the ledger.",
    "all_is_lost": "Nora is found out by the only person she wanted to keep clear.",
    "break_into_3": "Nora tells the truth without softening it.",
    "final_image": "Nora gone, and owed to.",
}


@pytest.fixture
def pipeline_repo(tmp_path: Path) -> SeriesRepo:
    shutil.copytree(_FRAMEWORK_SRC, tmp_path / "framework")
    shutil.copytree(_FRAMEWORK_SRC.parent / "templates", tmp_path / "templates")
    series_dir = tmp_path / "series" / "pipeline-series"

    def dump(path: Path, data: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    dump(series_dir / "series.yaml", _SERIES)
    for character in _CHARACTERS:
        dump(series_dir / "bible" / "characters" / f"{character['character_id']}.yaml", character)
    for location in _LOCATIONS:
        dump(series_dir / "bible" / "locations" / f"{location['location_id']}.yaml", location)
    dump(
        series_dir / "bible" / "pronunciation.yaml",
        {"entries": {"Mara": "MAH-ruh", "Nora": "NOR-uh"}},
    )
    return SeriesRepo.load(series_dir)


def _write_episode(repo: SeriesRepo) -> None:
    """Take S01E01 from a scaffolded stub to a locked, logged episode."""
    episode = repo.episode("S01E01")
    episode.title = "A Small Favour"
    episode.logline = (
        "Asked to erase a name from a list, Mara discovers her own name on it and refuses to "
        "buy her way off."
    )
    episode.standalone = True
    episode.locations = ["loc-office", "loc-stairwell"]
    episode.cell = LedgerCell(
        story_engine="obligation_trap",
        pairing=["char-mara", "char-nora"],
        primary_location="loc-office",
        escalation_shape=EscalationShape.SPIRAL,
        theme_facet="the price of being owed",
        ending_type=EndingType.PYRRHIC,
    )
    episode.cast = [
        CastEntry(character_id="char-mara", speaking=True, performer=Performer.HUMAN),
        CastEntry(character_id="char-nora", speaking=True, performer=Performer.AI),
        CastEntry(character_id="char-archivist", speaking=True, performer=Performer.AI),
    ]
    episode.storylines = [
        Storyline(
            letter="A",
            dna=StoryDNA(
                hero="Mara",
                goal="clear the debt by doing one clean favour",
                obstacle="the favour requires erasing someone, and then herself",
                stakes="the reputation that is the only thing she trades on",
            ),
            cast=["char-mara", "char-nora"],
            beats=_BEATS_A,
        ),
        Storyline(
            letter="B",
            dna=StoryDNA(
                hero="Nora",
                goal="keep Mara off the ledger without telling her why",
                obstacle="the only way to do it is to use her",
                stakes="the one person she has not yet spent",
            ),
            cast=["char-nora", "char-mara"],
            beats=_BEATS_B,
        ),
    ]
    episode.approvals = [
        Approval(stage=Stage.PREMISED, by="test", at="2026-01-01T00:00:00+00:00"),
        Approval(stage=Stage.LOCKED, by="test", at="2026-01-02T00:00:00+00:00"),
    ]
    episode.stage = Stage.LOCKED
    repo.save_episode(episode)

    repo.script_path("S01E01").write_text(_SCRIPT, encoding="utf-8")

    delta = ContinuityDelta(
        episode_id="S01E01",
        facts_added=[
            Fact(
                fact_id="fact-ledger-exists",
                statement="A ledger of protected names circulates, and Mara is on it.",
                entities=["char-mara", "char-nora"],
                established_in="S01E01",
            )
        ],
        motifs_used=["the torn page"],
        reset_restored=True,
    )
    from dramakit.io import write_yaml

    write_yaml(repo.episode_file("S01E01", "60-continuity.delta.yaml"), delta)
    repo.episode_file("S01E01", "50-summary.md").write_text(
        "Mara takes a favour from Nora and finds her own name on the ledger she was paid to "
        "edit. She leaves both names on. Nora is now owed to, and the count has started.\n",
        encoding="utf-8",
    )

    from dramakit.dedupe import append_to_ledger

    append_to_ledger(repo, "S01E01")
    repo.invalidate()


def test_scaffolded_season_validates_clean(pipeline_repo: SeriesRepo) -> None:
    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()

    report = validate_series(pipeline_repo)
    assert report.ok(), report.render()


def test_scaffolded_script_stub_parses(pipeline_repo: SeriesRepo) -> None:
    from dramakit.script import load_script

    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()

    script = load_script(pipeline_repo, "S01E01")
    assert script.scenes
    assert script.scenes[0].location in pipeline_repo.locations


def test_written_episode_validates_clean(pipeline_repo: SeriesRepo) -> None:
    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()
    _write_episode(pipeline_repo)

    report = validate_episode(pipeline_repo, "S01E01")
    assert report.ok(), report.render()


def test_written_episode_exports_audio_products(pipeline_repo: SeriesRepo) -> None:
    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()
    _write_episode(pipeline_repo)

    result = export_episode(pipeline_repo, "S01E01")

    lines = json.loads(result.lines_path.read_text(encoding="utf-8"))
    assert result.line_count == len(lines)
    assert result.human_line_count > 0
    assert result.ai_line_count > 0

    by_kind = {}
    for line in lines:
        by_kind.setdefault(line["kind"], []).append(line)

    # The casting decision, as it lands in the manifest: narration is synthesised, the lead's
    # interior monologue is not.
    assert all(line["performer"] == "ai" for line in by_kind["narration"])
    assert all(line["performer"] == "human" for line in by_kind["interior"])
    assert all(line["voice_id"] == "voice-archivist" for line in by_kind["narration"])

    record = result.human_record_path.read_text(encoding="utf-8")
    assert "S01E01_01_" in record
    assert "The Archivist" not in record.replace("> cue:", "")

    cue_sheet = result.cue_sheet_path.read_text(encoding="utf-8")
    assert "line_id,scene,act,kind,location,text,duration_ms" in cue_sheet.splitlines()[0]


def test_export_is_incremental_across_a_single_line_edit(pipeline_repo: SeriesRepo) -> None:
    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()
    _write_episode(pipeline_repo)

    first = export_episode(pipeline_repo, "S01E01")
    assert not first.unchanged_line_ids

    path = pipeline_repo.script_path("S01E01")
    path.write_text(
        _SCRIPT.replace("MARA: We're open.", "MARA: We're open, and we're cheap."),
        encoding="utf-8",
    )

    second = export_episode(pipeline_repo, "S01E01")
    assert len(second.changed_line_ids) == 1, second.changed_line_ids
    assert len(second.unchanged_line_ids) == first.line_count - 1


def _make_all_synthesised(repo: SeriesRepo) -> None:
    """Recast the lead as synthesised and remove the human performer entirely."""
    repo.series.human = None
    lead_path = repo.bible_dir / "characters" / "char-mara.yaml"
    lead = yaml.safe_load(lead_path.read_text(encoding="utf-8"))
    lead["performer"] = "ai"
    lead["voice"] = {"provider": "test", "voice_id": "voice-mara"}
    lead_path.write_text(yaml.safe_dump(lead, sort_keys=False), encoding="utf-8")
    repo.invalidate()


def test_all_synthesised_cast_is_a_supported_configuration(pipeline_repo: SeriesRepo) -> None:
    """A series may have no human performer at all, and still narrate in first person."""
    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()
    _write_episode(pipeline_repo)
    _make_all_synthesised(pipeline_repo)

    assert not pipeline_repo.series.has_human_performer
    assert pipeline_repo.lead().performer is Performer.AI
    assert pipeline_repo.human_performed() == []

    report = validate_episode(pipeline_repo, "S01E01")
    assert report.ok(), report.render()

    result = export_episode(pipeline_repo, "S01E01")
    assert result.human_line_count == 0
    assert result.ai_line_count > 0

    lines = json.loads(result.lines_path.read_text(encoding="utf-8"))
    spoken = [ln for ln in lines if ln["kind"] in {"narration", "interior", "dialogue"}]
    assert spoken and all(ln["performer"] == "ai" for ln in spoken)

    record = result.human_record_path.read_text(encoding="utf-8")
    assert "every voice is synthesised" in record


def test_first_person_lead_narration_reaches_the_human_record(pipeline_repo: SeriesRepo) -> None:
    """The other configuration: the lead narrates and a human performs it."""
    pipeline_repo.series.narration.narrator_character_id = pipeline_repo.series.lead_character_id
    new_season(pipeline_repo, 1)
    pipeline_repo.invalidate()
    pipeline_repo.series.narration.narrator_character_id = pipeline_repo.series.lead_character_id
    _write_episode(pipeline_repo)

    assert pipeline_repo.series.narrator_is_lead

    result = export_episode(pipeline_repo, "S01E01")
    lines = json.loads(result.lines_path.read_text(encoding="utf-8"))
    narration = [ln for ln in lines if ln["kind"] == "narration"]
    assert narration and all(ln["performer"] == "human" for ln in narration)
    assert all(ln["speaker"] == "char-mara" for ln in narration)

