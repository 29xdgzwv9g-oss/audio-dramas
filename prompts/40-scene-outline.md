# Stage: Scene Outline

**Role:** Staff writer boarding the episode.

**Context:** `drama brief <episode-id> --stage scenes` (or `drama context`). It contains the beat sheet
you just wrote, the act percentage spans, the scene-outline format, voice excerpts when they exist,
character cards, location cards with their sound beds, and the scene-count band.

**You write:** `30-scenes.md`, in the grammar defined by `framework/scene-outline-format.md`.

**Gate:** `drama validate` — scene count in band, every pillar beat assigned to a scene, valid acts
and locations, the lead present or the scene marked reported.

---

## One card per scene

Use the scene-count band in the packet (Emerald Harbor: twelve to eighteen). Copy this shape; the
drafter extracts `## SCENE N` and nothing else.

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

Each card records:

- **Location** — a location id from the bible. This also chooses the scene's ambience bed, so rotating
  locations is what makes episodes sound different rather than merely read differently.
- **Cast** — character ids present, speaking or not. Use the ids from the packet, not display names.
- **Act** and **beats** — which beats this scene carries.
- **Storyline** — A, B, or C.
- **Conflict** — who wants what, and what is in the way. In this scene, not in the episode.
- **Turn** — the emotional shift, written as `+/-` or `-/+`: the state the scene starts in and the
  state it ends in.

**A card with no turn should be a line of narration instead.** This is the most useful test available
at this stage. Scenes that merely convey information are what make a drama feel like a briefing, and
in this format the narrator can convey the same information in one sentence for free.

Do not board as a markdown table of empty cells. A table cannot be extracted scene-by-scene.

## Budget the scenes against the acts

The act spans are percentages of runtime. Distribute scenes so the act proportions roughly hold —
roughly one scene in the cold open, three or four in act one, six or seven in act two, three or four
in act three, one in the tag. Act two is the largest because Fun and Games lives there.

Single-scene beats get exactly one scene. Do not spread a Midpoint across three scenes; it stops being
a turn.

## Rules this format imposes

- **The lead is in every scene, or the scene is marked reported.** A scene without the lead needs a
  configuration this production does not have. When the story genuinely needs one, mark it reported
  and the narrator relays it.
- **At most four speakers in a scene, three preferred.** Listeners have no faces to read. Silent
  witnesses do not count.
- **At most five distinct synthesised voices in the episode.** Reuse recurring characters rather than
  inventing guests; it is cheaper and it is better. A phone call Jack can report is not a new voice.
- **Alternate storylines and locations between adjacent scenes** where you can. A change of pairing and
  a change of ambience is a scene transition that needs no announcement.

## Sequence for pace

Scene length is a structural tool and it is one the linter can measure. Through Bad Guys Close In the
scenes should get shorter and the narration blocks with them. The Dark Night of the Soul is the one
place a long, still scene belongs. Do not make every scene the same length; that is the single
clearest tell of generated structure.

## Report back

The scene count, how they distribute across the acts, which scenes carry the pillar beats, any scene
marked reported and why, and the distinct voice count for the episode.
