# Emerald Harbor

A production system for a long-running audio drama written mostly by AI, and the show it produces.

**Emerald Harbor** is a heroic pulp noir procedural: in a rain-choked megaport where faces can be
stolen, analog PI Jack Rainer takes the dangerous cases the Verified world ignores, with dangerous help
from the information broker who calls herself Midnight. Jack narrates in first person and is human-performed; every other voice is
synthesised. The design target is ten or more seasons of the same cast in the same world, with episodes
that resolve their cases while relationships and season stories accumulate.

The art direction is deliberately counter to contemporary prestige-TV storytelling — early-pulp
sincerity, hardboiled compression, moral clarity, no irony armour — and that direction is enforced
rather than hoped for. `series/emerald-harbor/bible/authorial-intent.md` is the taste lock, it outranks any model's
instincts, and it is injected into every drafting context pack automatically.

## Source of truth

**This repository is the working SoT** for Emerald Harbor (canon + tooling), locked 2026-09-12.
`noir-procedural` is the pre-tooling archive — do not dual-edit.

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

Structure follows *Save the Cat! Writes for TV* by Jamie Nash, encoded as data in `framework/stc-tv/` at
three scales: the fifteen beats for an episode, the same beats at season scale placed as fractions of the
season, and again across a planned multi-season run. Franchise types, pillar beats, single-scene beats
and act mapping are all in there. Buy the book; this repository holds the scaffolding, not its contents.

The recommended configuration for a show meant to run this long is Blank of the Week with Buddy Love
underneath — a self-contained problem each week, a two-hander carrying the theme, and mythology seeded
lightly enough that the ending stays compressible. The reasoning, and the ratings for all eight franchise
types, are in `framework/stc-tv/franchise-types.yaml`.

## Narration

Two separate decisions, and conflating them causes most of the confusion. **Whose head the show is in**
is a writing decision: Emerald Harbor is first person, present tense, Jack's. **Who speaks the words** is
a production decision: Jack is human-performed by the creator; all other roles are synthesised.
The first is a lock; the second is one field
per character and is reversible without re-rendering anyone else's audio, because the export manifest
carries a content hash per line. `framework/narration-doctrine.md` has the full reasoning.

## Getting started

```bash
pip install -e ".[dev]"
drama status                              # what needs doing, per episode
drama brief S01E01 --stage scenes         # one block to paste into ChatGPT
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
