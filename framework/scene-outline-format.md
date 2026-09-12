# Scene Outline Format

The authored scene-board format. `30-scenes.md` inside an episode directory. Drafting
reads this file one scene at a time, so the headings have to match the extractor:
a heading that contains `SCENE N` (any heading level), with the attributes the script
will later use.

Do not board an episode as a table of empty cells. The scaffold used to emit that shape;
it is retired. A card the drafter cannot extract is a card that will not get written.

## Document header

```
# S01E01 — Scene Cards

A card with no emotional turn should be a line of narration instead.
```

## One card per scene

```
## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-jack-office
@cast: char-001-jack-rainer, char-002-mariko
@time: night
@act: cold_open
@beats: opening_image
@storyline: A

- **Conflict:** Mariko wants Jack hunting a missing woman; Jack wants a client telling him the truth.
- **Turn:** -/+
```

| Attribute | Required | Meaning |
| --- | --- | --- |
| `@location` | yes | A location id from `bible/locations/` |
| `@cast` | yes | Character ids present, speaking or not. Use the ids, not display names. |
| `@time` | yes | `dawn`, `morning`, `day`, `dusk`, `night`, `late` |
| `@act` | yes | `cold_open`, `act_one`, `act_two`, `act_three`, `tag` |
| `@beats` | yes when the scene carries one | Beat ids, comma-separated |
| `@storyline` | no | `A`, `B`, or `C`; defaults to `A` |
| `@reported` | no | `true` when the narrator relays a scene the lead is absent from |

Scene numbers must be sequential from 1. The text after the em dash is a slug for humans
and is not parsed.

**Conflict** is who wants what *in this scene*, and what is in the way.
**Turn** is `+/-` or `-/+` (or a short `start → end` gloss). A card with no turn should
be a line of narration instead.

## Constraints the outline must already satisfy

These are checked on the script; catching them here is cheaper than rewriting dialogue.

- Twelve to eighteen scenes for Emerald Harbor.
- The lead is in every `@cast`, or the scene is `@reported: true`.
- At most four speakers in a scene (three preferred). Silent presence does not count.
- At most five distinct synthesised voices in the episode. Reuse guests; do not invent a
  sixth AI voice for a phone call that Jack can report.
- Single-scene beats (Opening Image, Catalyst, Break into 2, Midpoint, All Is Lost,
  Break into 3, Final Image) get exactly one scene.
- Adjacent scenes should change location or pairing when they can.

## What the drafter will see

`drama brief <id> --stage draft --scene N` extracts only the `SCENE N` card, plus the
previous scene's finished text. If the heading is missing or the number is wrong, the
drafter gets an empty card and invents.
