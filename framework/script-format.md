# Audio Script Format

The authored script format. Plain text, so a generative writer produces it well and a human reads it
without tooling; strict enough that `dramakit.script.parse` can turn it into structured lines without
ambiguity. Fountain was considered and rejected: it has no vocabulary for layered sound, and screen
scene headings carry assumptions that do not apply here.

Files are named `40-script.audio.md` inside an episode directory. The parser is the authority; this
document and the parser's tests are kept in agreement.

**Person and tense are not in this grammar.** Copy tags, attributes, and cue kinds from the examples.
Copy person and tense from the series pack. Emerald Harbor is first person, present tense, Jack's.
The Mara/Nora sample below is grammar only — do not imitate its third-person past. An Emerald Harbor
shaped sample is at the end of this file.

## Document header

```
---
episode_id: S01E04
title: The Weight of Small Favours
---
```

Only these two keys, both required, both checked against `episode.yaml`. Everything else about the
episode lives in `episode.yaml`; duplicating it here is how the two drift apart.

## Scenes

A scene begins with a level-two heading and is followed by an attribute block. Attribute lines start
with `@`, come immediately after the heading, and end at the first blank line.

```
## SCENE 4 — RAIN ON THE FIRE ESCAPE
@location: loc-eastside-tenements
@cast: char-mara, char-nora
@time: night
@act: act_two
@beats: fun_and_games
```

| Attribute | Required | Meaning |
| --- | --- | --- |
| `@location` | yes | A location id defined in `bible/locations/` |
| `@cast` | yes | Character ids present, whether or not they speak |
| `@time` | yes | `dawn`, `morning`, `day`, `dusk`, `night`, `late` |
| `@act` | yes | An act id from `framework/stc-tv/beats.episode.yaml` |
| `@beats` | no | Beat ids this scene carries, comma-separated |
| `@reported` | no | `true` when the narrator relays a scene the lead is absent from |
| `@storyline` | no | `A`, `B`, or `C`; defaults to `A` |

Scene numbers must be sequential from 1. The text after the em dash is a slug for human use and is not
parsed for meaning.

## Lines

One line per utterance or cue. The form is a tag, a colon, then content. Content may wrap onto
following indented or unindented lines and ends at a blank line.

```
AMBIENCE: rain on iron, steady, low.
SFX: a window sash forced upward.

NARRATION: She had been on that fire escape twice before, and both times
she had come down poorer than she went up.

INTERIOR: Don't ask her about the coat.

MARA: You said the file was in the safe.

NORA (wary): I said it was near the safe.
    ^direction: clipped, half a laugh underneath

MUSIC: sting, two bars, out.

SILENCE: 1200
```

### Tags

| Tag | Kind | Performer | Notes |
| --- | --- | --- | --- |
| `NARRATION` | narration | configured narrator's performer | Person, tense and knowledge follow the series configuration. Emerald Harbor: Jack, human, first person, present tense, no foreknowledge. |
| `INTERIOR` | interior | configured lead's performer | The lead's brief first-person present-tense private thought. |
| `<CHARACTER NAME>` | dialogue | resolved from the character file | Must resolve to a character in `@cast`. |
| `SFX` | sfx | — | A discrete sound event. |
| `MUSIC` | music | — | A music cue. Include an out as well as an in. |
| `AMBIENCE` | ambience | — | A sustained bed, which plays until another `AMBIENCE` line replaces it or the scene ends. Always carries content; there is no bare `AMBIENCE:` meaning "keep going", because a bed continues by default. |
| `SILENCE` | silence | — | A deliberate pause, in milliseconds. |

Character tags are upper-case display names, mapped to ids through each character file's `name` and
`aliases`. An unresolvable or non-present speaker is a lint error, not a warning: it is the earliest
detectable sign that the writer has lost track of the scene.

### Parentheticals and directions

A short parenthetical after the speaker gives a delivery note: `NORA (wary):`. For anything longer,
use a `^direction:` continuation line beneath the utterance. Both are carried into `lines.json` and
mapped to synthesis parameters at export; neither is ever spoken.

`^pause:` sets a pause in milliseconds before the line, as an alternative to a standalone `SILENCE`
when the pause belongs to a specific delivery.

### Interruption

A line ending in `--` is cut off; a line beginning with `--` picks up mid-thought. The parser flags
both, and the linter counts the ones that cross the human/synthesised boundary against the per-episode
cap, because those are the expensive ones to edit.

## Emphasis

`*single asterisks*` mark stress on a word or phrase and are carried through to synthesis as emphasis
where the provider supports it. No other markup is interpreted inside a line.

## What the parser produces

`dramakit.script.parse` returns a `Script`: scenes, each with ordered `Line` records carrying
`line_id`, `kind`, `speaker`, `text`, `direction`, `pause_before_ms`, `performer`, `word_count`, and a
`content_hash` over the fields that affect rendered audio. `line_id` is
`<episode_id>_<scene:02d>_<index:03d>`, stable under edits elsewhere in the episode, which is what
makes incremental re-rendering possible.

## Complete example (grammar only — not Emerald Harbor's person/tense)

The names are Mara/Nora; the narration is third-person past because that is a valid *other* series
configuration. Copy the tags. Do not copy the POV.

```
---
episode_id: S01E04
title: The Weight of Small Favours
---

## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-mara-office
@cast: char-mara
@time: late
@act: cold_open
@beats: opening_image

AMBIENCE: radiator knock, traffic four floors down.

NARRATION: The case that cost her the most began the way the cheap ones
always did, with somebody asking for a favour and calling it a job.

SFX: a knock, three times, unhurried.

INTERIOR: Nobody good knocks at this hour.

MARA: We're closed.
```

## Emerald Harbor example (first person, present)

```
---
episode_id: S01E01
title: Find Midnight
---

## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-jack-office
@cast: char-001-jack-rainer, char-002-mariko
@time: night
@act: cold_open
@beats: opening_image

AMBIENCE: radiator knock, rain on the window, noodle-shop extractor below.

NARRATION: Rain finds every seam in the coat. She sits where clients sit,
and she wants me hunting a woman she will not quite describe.

MARIKO: Find Midnight. Before the people looking for her do.

JACK: Then we start with what you actually know, and we write that down first.
```
