# Audio Drama

A production system for a long-running audio drama that is mostly written by AI. One human performs the
lead; every other voice, including the narrator, is synthesised. The design target is ten or more
seasons of the same cast in the same world, with episodes that can be heard in any order.

## How it works

Three ideas carry the whole thing.

**Canon is data.** Everything a future episode must not contradict lives in structured YAML — characters,
locations, facts, threads, invariants. Scripts are text artifacts parsed into a line model. Every index
and board is generated. Nothing important is stored in two places.

**Episodes move through a pipeline.** Premise, beats, scene outline, draft, voice pass, continuity
extraction. Each stage is a separate model call with a narrow job and a check before the next one runs.
Scenes are drafted one at a time with the previous scene in context, which is what keeps voice and
continuity from drifting across an episode.

**Nothing browses the repository.** Each stage receives a context pack assembled deterministically from
canon, filtered to the entities in play, and sized to a token budget. Rolling per-episode summaries
stand in for scripts, so the pack stays bounded whether the series has four episodes or two hundred.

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

The narrator is a synthesised character with an entry in the bible; the human performs the lead and does
not narrate. That decision keeps the human's recording load to roughly a third of what it would otherwise
be, puts each performer where they are strongest, and gives the show a voice that sounds identical in
episode 200 and episode 1. First-person interiority survives as a separate rationed channel performed by
the human. The full reasoning and the rules that follow from it are in `framework/narration-doctrine.md`.

## Getting started

```bash
pip install -e ".[dev]"
drama new-series my-series --title "My Series"
# fill in the bible with prompts/00-series-bible.md, then:
drama new-season 1
drama status
```

Then work the board. `drama status` always knows what the next action is for every episode.

## Layout

| Path | Contents |
| --- | --- |
| `framework/` | The method as data: beat sheets, franchise types, premise taxonomy, narration doctrine, script grammar, review rubric |
| `prompts/` | One prompt per pipeline stage |
| `dramakit/` | Tooling: parser, validator, context packs, exporter, CLI |
| `series/<id>/` | One show: `series.yaml`, `bible/`, `canon/`, `arcs/`, `episodes/` |
| `tests/` | Test suite |

`AGENTS.md` is the working protocol, and it is the right thing to read next.

## Audio

`drama export` produces a per-line JSON manifest with voice assignments and TTS-normalised text, a
human recording script containing only the performer's lines with slate IDs and cue context, and a cue
sheet for sound and music. Export is idempotent per line via content hashes, so rewriting one exchange
re-renders that exchange rather than the episode.

Audio files themselves are not tracked; the manifests that describe them are.
