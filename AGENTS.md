# Working in this repository

This repository produces **Rainer & Midnight** (tagline: *One good light*), a long-running audio drama set in the city of Emerald Harbor and written mostly by AI. The
system exists so that an unattended writer can produce episode 187 without contradicting episode 12,
without repeating episode 40, and without reading either of them.

## Order of authority

When two documents disagree, the higher one wins. This is not negotiable and it is the most important
thing on this page.

1. **`series/emerald-harbor/bible/authorial-intent.md`** — the creator's taste lock. It outranks any model's instinct to
   modernise, soften, or add irony. If a draft conflicts with it, the draft is wrong. It is injected
   into every drafting context pack automatically; you will not have to go looking for it.
2. **`series/emerald-harbor/bible/series-foundation.md`** — case scope, protagonist and viewpoint policy, technology, relationship progression and the debt book.
3. **`series/emerald-harbor/bible/`** — locked canon. The prose character cards and world documents are
   the authority on everything except the structured fields listed in their YAML mirrors.
4. **`framework/`** — the method and the format: beat sheets, premise taxonomy, script grammar,
   narration doctrine. Series-agnostic mechanics.
5. **`dramakit/`** — the tooling, which enforces the mechanically checkable subset of all of the above.

The art direction here is deliberately counter to contemporary prestige-TV storytelling: early-pulp
sincerity, hardboiled compression, moral clarity, a heroic lead, an unapologetically feminine femme
fatale seat, and no irony armour. Read the authorial intent document before writing a line. Do not
"improve" it.

## Before any stage: the truth

Read `framework/long-run.md` once. Then, for each episode, write `05-truth.md` first: what really happened, who knows what, and each clue with the two places it's heard. `bible/long-clocks.md` says which rung each slow story is on. Write on that rung. **Never climb one, and never explain the war or Jack's limp.**

After the script passes validation, run `prompts/65-cold-read.md` in a fresh session that has seen nothing else.

## Two ways to run a stage

**Inside Cursor** — run `drama brief <id> --stage <stage>` (preferred) or `drama context` and work
from what it prints. Save artifacts in the repo; validate; report back.

**In ChatGPT or Gemini** — run `drama brief <id> --stage <stage>`, which prepends the stage prompt to
the same pack and produces one block to paste. `--out FILE` writes it to disk. Accepted text comes
back into the repo; those chats are drafting windows, not storage.

Either way the packet is assembled deterministically, which is what the manual packet discipline in
`framework/workflow/context-packets.md` was doing by hand.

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

**Never browse the repository to write.** Run `drama brief <episode-id> --stage <stage>` (or
`drama context`) and work from the pack it prints. The pack is assembled deterministically, filtered
to what the stage needs, and sized to a token budget. Browsing does not scale past about thirty
episodes, and it is what produces continuity errors: a model that reads whatever it happens to find
will confidently contradict what it did not.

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

**Review the season plan, the episode premise, and the finished script.** The episode code requires
approval at `premised` and `locked`; the season plan records approval separately. The agent handles
intermediate files, checks and revisions. Mechanical validation does not establish mystery fairness,
voice quality or emotional credibility: also use `framework/review-rubric.md`. Record only approvals
the creator actually gave. A changed story proposal must be reviewed again, not passed under an old
approval. Do not enter a gated stage without the matching approval.

## Current operating mode: subscription sessions

Use an interactive agent with repository and terminal access as the operator. The Python commands
assemble context, validate and export; they do not call an LLM and need no model API credits. The
creator initiates a bounded task and reviews the result. Prefer `drama brief` even inside an agent
session, so the stage prompt and its context travel together. Use one editing session at a time.
ChatGPT and Gemini are paste windows when a second opinion is useful; Cursor writes the files.

S01E01 is drafted. S01E02 to S01E04 have full scripts but stay `slotted` until the creator approves their
premises. All four wait for the creator's yes on premise and script.
The Singer’s Consent package is parked and is not the active episode.

When a second chat cannot edit the repository, give it one generated brief and bring its response
back to the editing agent. Treat that response as a proposal until checked and saved. Report the
branch/commit, episode, completed stage, exact next action and unresolved decisions when stopping.
Do not require the creator to assemble packets, edit YAML or maintain indexes. Do not add API calls,
paid services or unattended scheduling without a separate request.

## Commands

```
drama status                             # the production board
drama brief <id> --stage <stage>         # stage prompt + pack (Cursor, ChatGPT, Gemini)
drama context <id> --stage <stage>       # pack only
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

- **Narration stays inside its band** (22–34% for Emerald Harbor), and **no single act may be more than
  55% narration**. An unconstrained writer drifts toward wall-to-wall narration, which produces an
  audiobook rather than a drama, and front-loads it into the first act where the whole-episode figure
  cannot see it.
- **The climax is never narrated.** The Finale beat is played in scene. This is the most common
  structural failure in generated audio drama.
- **The lead is in every scene, or the scene is marked `reported`.** Emerald Harbor is first person:
  Jack is the sole active viewpoint. Future Mariko first-person sections are deferred, with no debut date; they require explicit format and tooling changes.
- **Register discipline.** Modern idiom, therapy-speak and corporate cant are flagged. A period-flavoured
  pulp voice does not say "boundaries", "processing", "circle back", or "okay".
- **Cold-open shape rotates.** Seven shapes; you may not repeat either of the last two episodes'. Every
  episode opening the same way is the most recognisable tell of a formulaic procedural.
- **An episode marked `standalone` may plant arc crumbs but may not pick one up.** Seeding series
  material from a self-contained episode is exactly how a procedural keeps its ending compressible;
  *advancing* or *closing* a series thread requires the listener to have heard an earlier episode.
  Crumbs are capped at two per episode. Case closure does not reset earned relationship changes.
- **No two episodes may share a premise cell.** Engine, pairing and ending together must be unique. Left
  untracked, the effective premise space of a fixed-cast show is about a dozen episodes endlessly
  re-skinned.
- **The season change budget caps permanent change.** The escalation brake. Without it the premise is
  spent by season two.
- **Invariants are absolute.** If an episode breaks one, change the episode, not the canon.

## Repository layout

```
packets/            dated record of how the show got decided; an archive, not a working directory
framework/          the method: beat sheets, franchise types, premise taxonomy, doctrine, grammar
prompts/            one prompt per pipeline stage
templates/          live scaffold Jinja sources and optional authoring forms
dramakit/           the tooling
series/emerald-harbor/
  bible/            prose canon (the authority) plus YAML mirrors (what the tooling reads)
  canon/            invariants, threads (ongoing plots), the usage ledger
  arcs/             series arc, season arcs, endgame
  episodes/S01E01/  pipeline artifacts: 10-premise, 20-beats, 30-scenes,
                    40-script.audio.md, 50-summary, 60-continuity.delta.yaml
```

Creative rules live in the series bible; `framework/` holds shared mechanics and workflow.
Where a bible character card and its YAML mirror overlap, the card is the authority on prose and the
mirror is the authority on the structured fields the tooling reads; change both in the same commit
(`framework/workflow/repository-maintenance.md`).

Do not tidy `packets/`. It is the record of how the show's decisions got made, and it is worth more as
history than as documentation.

## Working on the tooling

Python 3.12, pydantic 2. `pip install -e ".[dev]"`, then `make check` (which runs `pytest` and
`drama validate`). Every model in `dramakit/schemas/` forbids extra keys, so a mistyped field is an
error rather than a silent no-op. Add a validator rule by writing a generator function in the
appropriate `dramakit/validate/rules_*.py` and registering it in `RULES`.

Comment style: comments state constraints the code cannot show. Do not narrate what the code does.
