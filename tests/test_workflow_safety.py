"""Regression checks for subscription-session handoffs and canon boundaries."""

from pathlib import Path

from typer.testing import CliRunner

from dramakit.cli import app
from dramakit.context import build_pack
from dramakit.dedupe import next_cell_suggestions
from dramakit.io import write_yaml
from dramakit.loader import DELTA_FILE, SeriesRepo
from dramakit.schemas import Approval, CastEntry, ContinuityDelta, Episode, Fact, Stage, InvariantFile
from dramakit.validate import validate_episode


def episode(repo, number, *, accepted=False):
    item = Episode(
        episode_id=f"S01E{number:02d}", season=1, episode=number,
        cast=[CastEntry(character_id="char-mara", performer="human")],
    )
    if accepted:
        item.stage = Stage.LOCKED
        item.approvals = [Approval(stage=Stage.LOCKED, by="test", at="2026-09-12")]
    repo.save_episode(item)
    return item


def delta(repo, item, statement, *, supersedes=None):
    fact = Fact(fact_id=f"f-{item.episode_id}", statement=statement,
                entities=["char-mara"], established_in=item.episode_id, supersedes=supersedes)
    write_yaml(repo.episode_file(item.episode_id, DELTA_FILE),
               ContinuityDelta(episode_id=item.episode_id, facts_added=[fact]))


def test_future_and_unaccepted_deltas_cannot_rewrite_earlier_context(repo):
    first = episode(repo, 1, accepted=True)
    delta(repo, first, "Mara has the original key.")
    second = episode(repo, 2)
    delta(repo, second, "UNACCEPTED key destroyed", supersedes="f-S01E01")
    current = episode(repo, 3)
    delta(repo, current, "CURRENT draft discovery", supersedes="f-S01E01")
    future = episode(repo, 4, accepted=True)
    delta(repo, future, "FUTURE key sold", supersedes="f-S01E01")
    rendered = build_pack(repo, current.episode_id, "beats").render()
    assert "Mara has the original key." in rendered
    for forbidden in ("UNACCEPTED", "CURRENT draft discovery", "FUTURE"):
        assert forbidden not in rendered


def test_unapproved_locked_delta_is_not_accepted(repo):
    first = episode(repo, 1)
    first.stage = Stage.LOCKED
    repo.save_episode(first)
    delta(repo, first, "UNAPPROVED reveal")
    current = episode(repo, 2)
    assert "UNAPPROVED" not in build_pack(repo, current.episode_id, "beats").render()


def test_drafted_requires_script_and_prior_artifacts(repo):
    item = episode(repo, 1)
    item.stage = Stage.DRAFTED
    repo.save_episode(item)
    report = validate_episode(repo, item.episode_id)
    assert any(f.rule == "artifacts_present" and "40-script.audio.md" in f.message
               for f in report.errors())


def test_failed_stage_change_preserves_file_and_approval_history(repo, monkeypatch):
    item = episode(repo, 1)
    path = repo.episode_file(item.episode_id, "episode.yaml")
    before = path.read_bytes()
    monkeypatch.chdir(repo.root)
    result = CliRunner().invoke(app, ["stage", item.episode_id, "--to", "premised", "--by", "test"])
    assert result.exit_code != 0
    assert path.read_bytes() == before


def test_first_person_lead_remains_in_suggested_pairings(repo):
    repo.series.narration.narrator_character_id = "char-mara"
    repo.series.theme_facets = ["trust"]
    suggestions = next_cell_suggestions(repo)
    assert suggestions
    assert all("char-mara" in c.pairing for c in suggestions)


def test_draft_packet_carries_secrets_relationships_performance_and_grammar(repo):
    item = episode(repo, 1)
    repo.characters["char-mara"].notes = "Do not reveal the hidden surname."
    repo.characters["char-mara"].relationships = {"char-nora": "Owes Nora one favour."}
    write_yaml(repo.canon_dir / "invariants.yaml", InvariantFile.model_validate({
        "invariants": [{"invariant_id": "secret", "rule": "The surname stays secret."}]
    }))
    (repo.bible_dir / "mist-rules.md").write_text("Do not explain the fog.")
    packet = build_pack(repo, item.episode_id, "draft", scene=1).render()
    assert "Do not reveal the hidden surname." in packet
    assert "Owes Nora one favour." in packet
    assert "The surname stays secret." in packet
    assert "Do not explain the fog." in packet
    assert "## Script Format" in packet


def test_oversized_brief_does_not_overwrite_handoff(repo, monkeypatch, tmp_path):
    item = episode(repo, 1)
    repo.series.context_token_budget = 1
    write_yaml(repo.series_dir / "series.yaml", repo.series)
    monkeypatch.chdir(repo.root)
    out = tmp_path / "handoff.md"
    out.write_text("previous good handoff")
    result = CliRunner().invoke(app, ["brief", item.episode_id, "--stage", "beats", "--out", str(out)])
    assert result.exit_code != 0
    assert out.read_text() == "previous good handoff"


def test_real_harbor_brief_preserves_first_person_and_human_narrator():
    root = Path(__file__).resolve().parents[1]
    repo = SeriesRepo.load(root / "series" / "emerald-harbor", root=root)
    packet = build_pack(repo, "S01E01", "draft", scene=1).render()
    prompt = (root / "prompts" / "50-scene-draft.md").read_text()
    assert "first person, present tense" in packet
    assert "narrator knows outcome: False; performer: human" in packet
    assert "third person, past tense, knows how this ended" not in prompt
    assert "## Invariants" in packet
    assert "## Mist Rules" in packet


def test_real_harbor_can_suggest_next_episode_with_its_core_duo():
    root = Path(__file__).resolve().parents[1]
    repo = SeriesRepo.load(root / "series" / "emerald-harbor", root=root)
    suggestions = next_cell_suggestions(repo)
    assert len(suggestions) == 5
    assert all(c.pairing == ["char-001-jack-rainer", "char-002-mariko"] for c in suggestions)
    assert len({c.story_engine for c in suggestions}) > 1


def test_real_harbor_find_midnight_keeps_durable_locks():
    """Live S01E01 may advance stage; CI must not pin slotted/beated/outlined.

    Useful failures: wrong title, parked singer guests resurrected, packs missing
    series fences, or stage claiming work whose files are missing. Stage churn alone
    is not a failure — `drama validate` in Actions covers series health.
    """
    root = Path(__file__).resolve().parents[1]
    repo = SeriesRepo.load(root / "series" / "emerald-harbor", root=root)
    episode = repo.episode("S01E01")
    ep_dir = root / "series" / "emerald-harbor" / "episodes" / "S01E01"

    assert episode.title == "Find Midnight"
    assert "char-s01e01-singer" not in repo.characters
    assert "char-s01e01-contractor" not in repo.characters

    # Artifact ↔ stage: advancing without the files is a real bug; the stage label itself is not.
    order = [s.value for s in Stage]
    stage_i = order.index(episode.stage.value)
    if stage_i >= order.index(Stage.PREMISED.value):
        assert (ep_dir / "10-premise.md").is_file()
    if stage_i >= order.index(Stage.BEATED.value):
        assert (ep_dir / "20-beats.md").is_file()
    if stage_i >= order.index(Stage.OUTLINED.value):
        assert (ep_dir / "30-scenes.md").is_file()

    packet = build_pack(repo, "S01E01", "premise").render()
    assert "Find Midnight" in packet
    assert "## Bearer Certificates" in packet
    assert "discovers it by the end of episode one" in packet
    assert "char-s01e01-singer" not in packet
    assert "Do not reveal Midnight as Mariko" not in packet

    readme = (root / "README.md").read_text()
    assert "Locked for this show" in readme
    assert "drama brief S01E01 --stage premise" in readme
    assert "conflating them causes most of the confusion" not in readme
    assert "engine/" not in readme

    agents = (root / "AGENTS.md").read_text()
    assert "engine/" not in agents
    assert not (root / "engine").exists()


def test_real_harbor_scenes_pack_does_not_require_parked_singer_guests():
    root = Path(__file__).resolve().parents[1]
    repo = SeriesRepo.load(root / "series" / "emerald-harbor", root=root)
    packet = build_pack(repo, "S01E01", "scenes").render()
    assert "## Scene Outline Format" in packet
    assert "char-s01e01-singer" not in packet
    assert "narrator knows outcome: False; performer: human" in packet
    assert "conflating them causes most of the confusion" not in packet
