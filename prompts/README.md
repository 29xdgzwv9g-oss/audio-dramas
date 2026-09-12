# Stage Prompts

One prompt per pipeline stage. Each is a separate model call with a narrow job, a fixed set of
files it may write, and a gate it has to clear before the next stage runs.

The reason for splitting it this way rather than asking for "an episode": a single call drifts in
voice, collapses the middle of the story, ignores canon it was given, and blows the context budget
as soon as the series has any history. A staged pipeline keeps each call small enough to be good at
one thing and checkable before the next one depends on it.

Paste the matching `drama brief` into Cursor, ChatGPT, or Gemini. Accepted text is saved in the
episode folder; the chat is not storage.

## The room

| Stage | Prompt | Role | Writes | Gate |
| --- | --- | --- | --- | --- |
| — | `00-series-bible.md` | Creator | `bible/`, `series.yaml`, `arcs/series-arc.yaml` | Human approval |
| Season plan | `10-season-plan.md` | Showrunner | `arcs/season-NN.arc.yaml`, `arcs/endgame.yaml` | Human approval |
| Premise | `20-episode-premise.md` | Staff writer | `10-premise.md`, `episode.yaml` | Human approval + dedupe |
| Beats | `30-episode-beats.md` | Staff writer | `20-beats.md`, `episode.yaml` | `drama validate` |
| Scenes | `40-scene-outline.md` | Staff writer | `30-scenes.md` | `drama validate` |
| Draft | `50-scene-draft.md` | Scene writer | one scene of `40-script.audio.md` | `drama validate` |
| Voice | `60-voice-pass.md` | Script editor | `40-script.audio.md` | `drama validate` |
| Continuity | `70-continuity-extract.md` | Continuity supervisor | `60-continuity.delta.yaml`, `50-summary.md` | `drama validate` |

Human approval is required at exactly two points: the season plan and the episode premise. Those are
the two decisions that determine whether a season is worth listening to. Everything after them is
craft, and craft can be checked mechanically. Unattended season planning is where a long-running
show quietly dies.

## Protocol

1. Get the context: `drama brief <episode-id> --stage <stage>` (or `drama context`). Do not read the
   repository. The pack is assembled deterministically and contains what the stage needs; if something
   is missing from it, that is a bug in `dramakit/context.py`, not an invitation to browse.
2. Write only the files the stage owns.
3. Run `drama validate <episode-id>`. Fix every error. Warnings are judgement calls; say why if you
   leave one.
4. Advance the stage with `drama stage <episode-id> --to <stage>`.

## Drafting is per scene

`50-scene-draft.md` runs once per scene, in order, with the previous scene's full text in context.
This is the single highest-leverage choice in the pipeline. Whole-episode drafting produces a strong
opening, a vague middle, and a voice that has drifted by the end.
