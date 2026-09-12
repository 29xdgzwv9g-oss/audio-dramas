from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import pytest

from dramakit.errors import ParseError
from dramakit.schemas import LineKind, Performer
from dramakit.script import load_script, parse_script, parse_script_file


def _parse(text: str, repo):
    return parse_script(text, path=Path("40-script.audio.md"), repo=repo)


# --------------------------------------------------------------------------- happy path


def test_parses_every_tag_kind(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    kinds = {ln.kind for ln in script.lines()}
    assert kinds == {
        LineKind.AMBIENCE,
        LineKind.NARRATION,
        LineKind.SFX,
        LineKind.INTERIOR,
        LineKind.DIALOGUE,
        LineKind.MUSIC,
        LineKind.SILENCE,
    }


def test_speaker_resolution_including_alias(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    scene = script.scene(1)
    dialogue = [ln for ln in scene.lines if ln.kind is LineKind.DIALOGUE]
    by_tag = {ln.speaker_tag: ln.speaker for ln in dialogue}
    assert by_tag["MARA"] == "char-mara"
    assert by_tag["NORA"] == "char-nora"
    assert by_tag["THE BROKER"] == "char-nora"  # alias resolves to the same character
    assert by_tag["VIDAL"] == "char-vidal"


def test_performer_assignment(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    scene = script.scene(1)
    by_kind = {ln.kind: ln for ln in scene.lines}
    assert by_kind[LineKind.NARRATION].performer is Performer.AI
    assert by_kind[LineKind.INTERIOR].performer is Performer.HUMAN
    mara_line = next(ln for ln in scene.lines if ln.speaker_tag == "MARA")
    assert mara_line.performer is Performer.HUMAN
    nora_line = next(ln for ln in scene.lines if ln.speaker_tag == "NORA")
    assert nora_line.performer is Performer.AI
    for cue_kind in (LineKind.SFX, LineKind.MUSIC, LineKind.AMBIENCE):
        cue_line = by_kind[cue_kind]
        assert cue_line.speaker is None
        assert cue_line.performer is None


def test_parenthetical_captured(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    nora_line = next(ln for ln in script.scene(1).lines if ln.speaker_tag == "NORA")
    assert nora_line.parenthetical == "wary"


def test_direction_and_pause_continuation(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    nora_line = next(ln for ln in script.scene(1).lines if ln.speaker_tag == "NORA")
    assert nora_line.direction == "clipped, half a laugh underneath"
    assert nora_line.pause_before_ms == 400


def test_silence_line(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    silence = next(ln for ln in script.scene(1).lines if ln.kind is LineKind.SILENCE)
    assert silence.duration_ms == 1200
    assert silence.text == ""
    assert silence.speaker is None
    assert silence.performer is None


def test_interruption_and_pickup(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    scene = script.scene(1)
    mara_line = next(ln for ln in scene.lines if ln.speaker_tag == "MARA")
    nora_line = next(ln for ln in scene.lines if ln.speaker_tag == "NORA")
    assert mara_line.interrupted is True
    assert mara_line.text == "We're closed"
    assert nora_line.picks_up is True
    assert nora_line.text == "Or we were, until you knocked like that."


def test_continuation_joining_collapses_whitespace(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    scene1_narration = next(ln for ln in script.scene(1).lines if ln.kind is LineKind.NARRATION)
    assert scene1_narration.text == (
        "The case that cost her the most began the way the cheap ones always did, "
        "with somebody asking for a favour and calling it a job."
    )
    scene2_narration = next(ln for ln in script.scene(2).lines if ln.kind is LineKind.NARRATION)
    assert scene2_narration.text == (
        "She had been on that fire escape twice before, and both times she had come "
        "down poorer than she went up."
    )


def test_line_id_format_and_stability(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    for scene in script.scenes:
        for index, line in enumerate(scene.lines, start=1):
            assert line.line_id == f"S01E04_{scene.scene_number:02d}_{index:03d}"

    reparsed = _parse(sample_script_text, repo)
    first_ids = [ln.line_id for ln in script.lines()]
    second_ids = [ln.line_id for ln in reparsed.lines()]
    assert first_ids == second_ids


def test_scene_attributes_reported_and_storyline_default(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    scene1 = script.scene(1)
    scene2 = script.scene(2)
    assert scene1.storyline == "B"
    assert scene1.reported is False
    assert scene2.storyline == "A"  # default
    assert scene2.reported is True
    assert scene2.cast == ["char-nora"]


def test_word_count_and_word_share(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    total = script.word_count()
    assert total == sum(ln.word_count for ln in script.lines())
    narration_words = script.word_count_of_kind(LineKind.NARRATION)
    assert narration_words > 0
    share = script.word_share(LineKind.NARRATION)
    assert share == pytest.approx(narration_words / total)


def test_emphasis_markers_preserved_verbatim(repo, sample_script_text):
    script = _parse(sample_script_text, repo)
    vidal_line = next(ln for ln in script.scene(1).lines if ln.speaker_tag == "VIDAL")
    assert vidal_line.text == "*Nobody* asked you."


def test_scene_heading_accepts_en_dash_and_plain_hyphen_and_missing_slug(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 – EN DASH SLUG
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA: Hello.

        ## SCENE 2 - HYPHEN SLUG
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA: Hello again.

        ## SCENE 3
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA: No slug at all.
        """
    )
    script = _parse(text, repo)
    assert script.scene(1).slug == "EN DASH SLUG"
    assert script.scene(2).slug == "HYPHEN SLUG"
    assert script.scene(3).slug == ""


def test_load_script_file(repo, sample_script_text, tmp_path):
    episode_dir = repo.episode_dir("S01E04")
    episode_dir.mkdir(parents=True)
    script_path = episode_dir / "40-script.audio.md"
    script_path.write_text(sample_script_text, encoding="utf-8")

    from_file = parse_script_file(script_path, repo)
    from_loader = load_script(repo, "S01E04")
    assert from_file.episode_id == "S01E04"
    assert from_loader.episode_id == "S01E04"
    assert len(from_file.scenes) == len(from_loader.scenes)


# --------------------------------------------------------------------------- error paths


def test_unknown_front_matter_key_raises(repo):
    text = "---\nepisode_id: S01E01\ntitle: T\nextra: nope\n---\n\n## SCENE 1\n"
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 1
    assert "extra" in excinfo.value.detail


def test_missing_front_matter_key_raises(repo):
    text = "---\nepisode_id: S01E01\n---\n\n## SCENE 1\n"
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 1
    assert "title" in excinfo.value.detail


def test_missing_required_scene_attribute_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — MISSING ACT
        @location: loc-office
        @cast: char-mara
        @time: day

        MARA: Hello.
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 6  # the heading line
    assert "act" in excinfo.value.detail


def test_non_sequential_scene_numbers_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — FIRST
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA: Hello.

        ## SCENE 3 — SKIPPED TWO
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA: Hello again.
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 14
    assert "sequential" in excinfo.value.detail


def test_unresolvable_speaker_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — GHOST
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        GHOST: Boo.
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 12
    assert "GHOST" in excinfo.value.detail


def test_speaker_not_in_cast_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — CAST MISMATCH
        @location: loc-office
        @cast: char-nora
        @time: day
        @act: act_one

        MARA: I shouldn't be here.
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 12
    assert "char-mara" in excinfo.value.detail
    assert "scene 1" in excinfo.value.detail


def test_unknown_continuation_key_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — BAD CONTINUATION
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA: Hello.
        ^whisper: too quiet
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 13
    assert "whisper" in excinfo.value.detail


def test_bad_silence_payload_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — BAD SILENCE
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        SILENCE: soon
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 12
    assert "integer" in excinfo.value.detail


def test_content_before_first_scene_raises(repo):
    text = "---\nepisode_id: S01E01\ntitle: T\n---\n\nSome stray text.\n\n## SCENE 1\n@location: loc-office\n@cast: char-mara\n@time: day\n@act: act_one\n\nMARA: Hi.\n"
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 6
    assert "before the first scene" in excinfo.value.detail


def test_zero_scenes_raises(repo):
    text = "---\nepisode_id: S01E01\ntitle: T\n---\n\n"
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert "no scenes" in excinfo.value.detail


def test_unknown_scene_attribute_key_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — UNKNOWN ATTR
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one
        @mood: tense

        MARA: Hello.
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 11
    assert "mood" in excinfo.value.detail


def test_empty_content_raises_for_non_silence_tags(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — EMPTY CONTENT
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        MARA:
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 12


def test_bad_time_of_day_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — BAD TIME
        @location: loc-office
        @cast: char-mara
        @time: noon
        @act: act_one

        MARA: Hi.
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 9


def test_continuation_with_no_preceding_line_raises(repo):
    text = dedent(
        """\
        ---
        episode_id: S01E01
        title: T
        ---

        ## SCENE 1 — ORPHAN CONTINUATION
        @location: loc-office
        @cast: char-mara
        @time: day
        @act: act_one

        ^direction: nobody said anything yet
        """
    )
    with pytest.raises(ParseError) as excinfo:
        _parse(text, repo)
    assert excinfo.value.line_number == 12


def test_colon_inside_narration_is_not_a_speaker_tag(repo: SeriesRepo, tmp_path) -> None:
    """Hardboiled prose is full of colons; a lower-case clause is never a speaker tag."""
    text = """---
episode_id: S01E04
title: Colons
---

## SCENE 1 — THE OFFICE
@location: loc-office
@cast: char-mara
@time: late
@act: cold_open

NARRATION: The shutter came down while the message was still talking. That is the part I
write down first, later, in pencil: the shop closed itself around a voice.
"""
    path = tmp_path / "40-script.audio.md"
    script = parse_script(text, path=path, repo=repo)

    lines = script.scenes[0].lines
    assert len(lines) == 1
    assert lines[0].kind is LineKind.NARRATION
    assert "in pencil: the shop closed itself" in lines[0].text


def test_narration_performer_follows_the_narrator_character(repo: SeriesRepo, tmp_path) -> None:
    """When the human lead narrates, narration must not be routed to synthesis."""
    repo.series.narration.narrator_character_id = repo.series.human.character_id
    text = """---
episode_id: S01E04
title: First Person
---

## SCENE 1 — THE OFFICE
@location: loc-office
@cast: char-mara
@time: late
@act: cold_open

NARRATION: Rain finds every seam in the coat.
"""
    script = parse_script(text, path=tmp_path / "s.md", repo=repo)

    line = script.scenes[0].lines[0]
    assert line.speaker == repo.series.human.character_id
    assert line.performer is Performer.HUMAN
