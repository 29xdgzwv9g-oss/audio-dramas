# Working in this repository

This repository produces a long-running audio drama. Most of the writing is done by AI; one human
performs the lead. The system is built so that an unattended writer can produce episode 187 without
contradicting episode 12, without repeating episode 40, and without reading either of them.

Read this file before doing anything. Then read `framework/narration-doctrine.md`, because the
production facts it describes determine almost every other rule here.

## The three principles

**Canon is data, scripts are artifacts, indexes are generated.** Anything a future episode must not
contradict lives in YAML under `series/<id>/canon/` and `series/<id>/bible/`. Scripts are text and are
parsed, never scraped. Every index, board and table is produced by `drama index` from the underlying
data — never hand-edit one, and never add a second place where a fact lives. The version of this
repository before this system had its production pointer stored in three files at once, and they
desynced immediately.

**Each episode is a pipeline, not a folder.** An episode has a `stage`, and the stage in
`episode.yaml` is the only truth about where it stands. Work happens in one narrow stage at a time,
each with its own prompt in `prompts/`, each checked before the next one runs.

**Never browse the repository to write.** Run `drama context <episode-id> --stage <stage>` and work
from the pack it prints. The pack is assembled deterministically, filtered to what the stage needs, and
sized to a token budget. Browsing does not scale past about thirty episodes, and it is what produces
continuity errors: a model that reads whatever it happens to find will confidently contradict what it
did not.

## The pipeline

```
slotted → premised → beated → outlined → drafted → voiced → logged → locked → recorded → mixed
```

| Stage transition | Prompt | Produces |
| --- | --- | --- |
| → premised | `prompts/20-episode-premise.md` | `10-premise.md` |
| → beated | `prompts/30-episode-beats.md` | `20-beats.md` |
| → outlined | `prompts/40-scene-outline.md` | `30-scenes.md` |
| → drafted | `prompts/50-scene-draft.md`, once per scene | `40-script.audio.md` |
| → voiced | `prompts/60-voice-pass.md` | revised script |
| → logged | `prompts/70-continuity-extract.md` | `60-continuity.delta.yaml`, `50-summary.md` |

Season planning (`prompts/10-season-plan.md`) and series creation (`prompts/00-series-bible.md`) sit
above the episode pipeline.

**Human approval is required at exactly two gates: the season plan and the episode premise.** Those are
the decisions that determine whether a season is worth hearing. Everything after them is craft and can
be checked mechanically. Do not advance past a gated stage without an `approvals` entry; the validator
will stop you.

## Commands

```
drama status                             # the production board
drama context <id> --stage <stage>       # assemble the pack for a stage
drama validate [<id>]                    # every rule; no arguments checks the whole series
drama stage <id> --to <stage>            # advance, once validation is clean
drama index                              # regenerate every index and board
drama estimate <id>                      # runtime from word counts
drama suggest [--count N]                # unused premise cells, ranked
drama ledger <id>                        # record the episode's premise cell
drama export <id>                        # lines.json, human-record.md, cue-sheet.csv
drama calibrate                          # tune the words-per-minute constants from real durations
drama new-series / new-season / new-episode
```

## Rules that are enforced, and why

`drama validate` is the quality system. When it fails, fix the script rather than the rule. The rules
that surprise people:

- **Narration between 25% and 40% of the words, interior under 15%.** An unconstrained writer drifts
  toward wall-to-wall narration, which produces an audiobook rather than a drama.
- **The climax is never narrated.** The Finale beat is played in scene. This is the most common
  structural failure in generated audio drama.
- **The narrator never speaks dialogue and the lead never narrates.** The whole casting design rests on
  this split.
- **The lead is in every scene, or the scene is marked `reported`.** There is one human performer.
- **An episode marked `standalone` may only rely on canon established before its season, and must
  restore the reset contract.** This is what makes the show listenable in any order rather than
  hopefully-listenable in any order.
- **No two episodes may share a premise cell.** Engine, pairing and ending together must be unique. Left
  untracked, the effective premise space of a fixed-cast show is about a dozen episodes endlessly
  re-skinned.
- **The season change budget caps permanent change.** The escalation brake. Without it the premise is
  spent by season two.
- **Invariants are absolute.** If an episode breaks one, change the episode, not the canon.

## Repository layout

```
framework/          the method: beat sheets, franchise types, premise taxonomy, doctrine, grammar
prompts/            one prompt per pipeline stage
dramakit/           the tooling
series/<id>/        series.yaml, bible/, canon/, arcs/, episodes/
```

`framework/` is series-agnostic and holds the method as data, so it can be corrected without touching
code. `series/<id>/` holds one show. A repository may hold several series in the same setting, which is
the point of making the narrator diegetic.

## Working on the tooling

Python 3.12, pydantic 2. `pip install -e ".[dev]"`, then `make check` (which runs `pytest` and
`drama validate`). Every model in `dramakit/schemas/` forbids extra keys, so a mistyped field is an
error rather than a silent no-op. Add a validator rule by writing a generator function in the
appropriate `dramakit/validate/rules_*.py` and registering it in `RULES`.

Comment style: comments state constraints the code cannot show. Do not narrate what the code does.
