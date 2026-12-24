# Rainer & Midnight

*One good light.*

A production system for a long-running audio drama written mostly by AI, and the show it produces.

**Rainer & Midnight** is a heroic pulp noir procedural set in the city of Emerald Harbor: in a rain-choked megaport where faces can be
stolen, analog PI Jack Rainer takes the dangerous cases the Verified world ignores, with dangerous help
from the information broker who calls herself Midnight. Jack narrates in first person, present tense.
The creator performs Jack; every other voice is synthesised (ElevenLabs at export). The design target
is ten or more seasons of the same cast in the same world, with episodes that resolve their cases
while relationships and season stories accumulate.

The art direction is deliberately counter to contemporary prestige-TV storytelling — early-pulp
sincerity, hardboiled compression, moral clarity, no irony armour — and that direction is enforced
rather than hoped for. `series/emerald-harbor/bible/authorial-intent.md` is the taste lock, it outranks any model's
instincts, and it is injected into every drafting context pack automatically.

## Source of truth

**This repository is the working SoT** for Emerald Harbor (canon + tooling), locked 2026-09-12.
`noir-procedural` is the pre-tooling archive — do not dual-edit. Do not store canon in ChatGPT
Projects, Gemini Gems, or chat history.

## How it works

Three ideas carry the whole thing.

**Canon is data.** Everything a future episode must not contradict lives in structured YAML — characters,
locations, facts, threads, invariants. Scripts are text artifacts parsed into a line model. Every index
and board is generated. Prose cards and structured mirrors currently overlap; update them together
when a shared fact changes and report any conflict instead of silently choosing a version.

**Episodes move through a pipeline.** Premise, beats, scene outline, draft, voice pass, continuity
extraction. Each stage is a bounded writing task with a check before the next one runs. An interactive
agent currently performs these tasks; the Python tooling does not call a model API.
Scenes are drafted one at a time with the previous scene in context, which is what keeps voice and
continuity from drifting across an episode.

**Nothing browses the repository.** Each stage receives a context pack assembled deterministically from
canon, filtered to the entities in play, with an estimated token-budget check. Only approved, locked
earlier episodes contribute facts and recent summaries. Relevant facts are not silently truncated;
an oversized brief must be reduced explicitly before drafting.

Two safeguards do most of the work of keeping a long run watchable. A usage ledger records each
episode's coordinates in a premise space — story engine, cast pairing, location, escalation shape, theme
facet, ending type — and no two episodes may occupy the same cell, which is what stops a fixed-cast show
from re-skinning a dozen plots forever. A per-season change budget caps permanent change, which is what
stops an unattended writer escalating until there is no premise left to reset to.

## The method

**Start with `framework/long-run.md`:** how this show is meant to run for decades. Decide the truth first, then let it out by the spoonful. The beats below come second.

Structure follows *Save the Cat! Writes for TV* by Jamie Nash, encoded as data in `framework/stc-tv/` at
three scales: the fifteen beats for an episode, the same beats at season scale placed as fractions of the
season, and again across a planned multi-season run. Franchise types, pillar beats, single-scene beats
and act mapping are all in there. Buy the book; this repository holds the scaffolding, not its contents.

The recommended configuration for a show meant to run this long is Blank of the Week with Buddy Love
underneath — a self-contained problem each week, a two-hander carrying the theme, and mythology seeded
lightly enough that the ending stays compressible. The reasoning, and the ratings for all eight franchise
types, are in `framework/stc-tv/franchise-types.yaml`.

## Locked for this show

Jack narrates. First person, present tense, no foreknowledge of how the case ends. That is the writing
lock; do not reopen it in a brief.

The creator records Jack (dialogue, narration, interior). Other roles go to ElevenLabs at export.
That is one `performer` field per character, and it can be recast later because `drama export` hashes
each line. `framework/narration-doctrine.md` is the series-agnostic method; Emerald Harbor's live
settings are `series.yaml` plus Jack's character file.

S01E01 is **Find Midnight**. S01E02 to S01E04 have full scripts, held at `slotted` until approved. All four wait for the creator's yes. Jack starts unaware that Mariko is Midnight and discovers
it by the finale through fair clues. The Singer’s Consent package is parked and is not this episode.

## Where the work lives

| What | Where | How a later episode sees it |
| --- | --- | --- |
| This week's script | `series/emerald-harbor/episodes/SxxEyy/40-script.audio.md` | Not re-read. After lock, later packs get the summary + facts instead. |
| Scene board | `…/30-scenes.md` | Used while drafting this episode; not canon. |
| Beats / premise | `…/20-beats.md`, `…/10-premise.md` | Intent for this episode. Continuity records what the *script* did. |
| Weekly case brief | `bible/cases/` | Reference. Mystery question lives here and in the premise. |
| Ongoing plots | `canon/threads.yaml` | Injected into premise and continuity packs as open threads. |
| Facts later writers must not contradict | `…/60-continuity.delta.yaml` after the episode is locked | Context packs filter these by the characters and locations in play. |
| Rolling memory | `…/50-summary.md` (~150 words) | Last few *locked* episodes only. |
| Season question + crumb budget | `episodes/season-01-compact.md` and `arcs/season-01.arc.yaml` | Premise packs include the season beats. |
| Never-break rules | `canon/invariants.yaml` plus `bible/authorial-intent.md` | Injected into every writing pack. |
| The debt book (what Mariko wants) | `bible/debt-book.md` | Injected into writing packs. |

Do not store canon in ChatGPT Projects, Gemini Gems, or chat history. The repo is the memory.

## Writing an episode (Cursor, ChatGPT, Gemini)

The Python tools do not call a model and need no API credits. Subscription chat is the writer.

1. `drama status` — the board. S01E01's next action is currently **write the premise**.
2. **In Cursor** (repo access): `drama brief S01E01 --stage premise`, continue `10-premise.md` from
   that pack (captive, debt book, fair clues, guests, locations, ledger cell), `drama validate S01E01`,
   and stop for premise review. Do not board the parked singer episode.
3. **In ChatGPT or Gemini** (paste window): run the same `drama brief` command, paste the block,
   bring the reply back to Cursor. Chat is not storage.
4. After the premise is approved: `drama stage S01E01 --to premised`, then beats, then scenes.
   Draft **one scene at a time** with `drama brief S01E01 --stage draft --scene N`.

`AGENTS.md` is the working protocol. `series/emerald-harbor/WORKING-STATE.md` is the current
checkpoint. `framework/scene-outline-format.md` is the card grammar the drafter will extract later.

## Getting started

```bash
pip install -e ".[dev]"
drama status                              # what needs doing, per episode
drama brief S01E01 --stage premise        # one block: stage prompt + pack
drama validate                            # every rule
```

Then work the board. `drama status` always knows the next action for every episode.

With a repository-capable agent, ask it to run `drama brief` and carry out the next stage, save the
artifacts, validate them and report back. This is the preferred subscription-only workflow: no model
API credits are needed by the Python tools. Session/model usage limits still apply.

If you choose a chat without file-editing access for a second opinion, send one generated brief and
return its response to the editing agent for integration. You do not need to manually assemble files
or keep continuity in chat history. Keep one active editing session and hand off by branch/commit,
episode and stage. `AGENTS.md` describes the review gates and session checkpoint.

## Layout

| Path | Contents |
| --- | --- |
| `series/emerald-harbor/bible/` | Series foundation, authorial intent, character arcs and world canon |
| `framework/workflow/` | Shared context, review and production procedures |
| `packets/` | Dated record of how the show got decided. An archive |
| `framework/` | The method as data: beat sheets, franchise types, premise taxonomy, narration doctrine, script grammar, review rubric |
| `prompts/` | One prompt per pipeline stage |
| `dramakit/` | Tooling: parser, validator, context packs, exporter, CLI |
| `series/emerald-harbor/` | The show: `series.yaml`, `bible/`, `canon/`, `arcs/`, `episodes/` |
| `tests/` | Test suite |

`AGENTS.md` is the working protocol, and it is the right thing to read next.

## Audio

`drama export` produces a per-line JSON manifest with voice assignments and TTS-normalised text, a
human recording script containing only the performer's lines with slate IDs and cue context, and a cue
sheet for sound and music. Export is idempotent per line via content hashes, so rewriting one exchange
re-renders that exchange rather than the episode.

Audio files themselves are not tracked; the manifests that describe them are.
