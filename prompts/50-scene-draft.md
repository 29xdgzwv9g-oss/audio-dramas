# Stage: Scene Draft

**Role:** Scene writer. One scene, this call. Not the episode.

**Context:** `drama brief <episode-id> --stage draft --scene <n>` (or `drama context`). It contains the scene card, the
beats it carries, selected character fields for the scene's cast including their speech blocks and
`never_says` lists, the location card with its sound bed, the pronunciation entries in play, the
banned phrase list, and **the previous scene's full text**.

**You write:** one scene appended to `40-script.audio.md`, in the grammar defined by
`framework/script-format.md`.

**Gate:** `drama validate` once the episode is fully drafted.

---

## Why one scene at a time

Because whole-episode drafting produces a strong opening, a vague middle, and a voice that has drifted
by the end, and because the previous scene's actual text is the only reliable way to keep continuity of
tone. You have the scene before this one; match its temperature and pick up where it left off.

## The two narration channels

Use the packet's Narration Doctrine for person, tense, knowledge and performer. For Emerald Harbor,
`NARRATION` is Jack speaking in **first person, present tense**, performed by the creator. He does not
know how the case ends. He describes what he perceives, remembers or reasonably infers; distinguish
inference from fact. Never narrate Mariko's unobserved actions or private thoughts as known facts.
If an event is reported, establish how Jack learns about it. An author-only secret is not permission
for Jack to reveal it. Narration carries sensory detail, transitions and his point of view without
making characters explain their own lives to each other.

`INTERIOR` is the same lead's brief private thought, not a second narrator. First person, present
tense, short. It is a scalpel. One line of private
thought placed where it changes how the next line lands is worth a paragraph of narration. Rationed by
the linter to a fraction of the episode, and no single block over twenty-five words.

Do not let the narrator do the scene's work. If the narrator reports what happens, the listener gets a
summary instead of a scene. Narration sets up and bridges; dialogue and sound carry the event.

## Establish place, then get on with it

Ambience or one narration line in the first three lines of the scene. Not a character announcing where
they are. The location card gives you the sound bed; use it, and change it when the scene moves.

## Writing for the performers

The lead is a human being reading in a room. Everyone else is speech synthesis. That asymmetry has
consequences:

- **Do not write dialect spelling or heavy elision.** It does not survive synthesis and it does not
  read as intended.
- **Distinguish voices by diction, rhythm and sentence length**, which do survive. Each character card
  has a `never_says` list; honour it. It is the most effective tool for keeping a voice recognisable
  across a decade of episodes.
- **Put delivery notes in the `direction` field**, not in the prose. They map to synthesis parameters
  at export.
- **One idea per line.** Synthesis handles a clean declarative sentence far better than a clause pile.
- **Avoid interruptions across the human/synthesised boundary.** A synthesised line cutting off a human
  line has to be hand-edited against audio rendered without knowledge of the other take. A few per
  episode are good; the linter caps them because otherwise there would be twenty.
- **Every proper noun must be in the pronunciation table.** If you need a new one, say so in your
  report so it can be added; do not invent a name and leave it unpronounced.

## Sound is dialogue

`SFX`, `MUSIC`, `AMBIENCE` and `SILENCE` are lines, not decoration. A door, a chair, a held breath, two
bars and out. `SILENCE: 1200` is often the strongest line available, particularly at All Is Lost. Give
music an out as well as an in.

## Danger without a fight

Don't add a fight to liven a scene up. Try dread first: a sound that stops, a polite threat, footsteps coming in no
hurry. If the scene card calls for a fight, keep it to one attacker at a time, sounds we already know, one or two
blows, and a plain line afterward that says how it came out. It has to change something and cost somebody. The full test is
in `framework/long-run.md`.

## What generated scenes get wrong

- Everyone is articulate and nobody interrupts themselves or trails off.
- Characters answer the question they were asked. People mostly do not.
- Every line advances the plot. A scene with no waste has no texture.
- The narrator explains the subtext that the dialogue just established.
- The scene resolves. Most scenes should end slightly unresolved; that is what pulls the listener into
  the next one.
- Phrases from the banned list. They are there because they are the tells.

## Report back

What the scene does, its turn, the word count and rough share of narration, any proper noun needing a
pronunciation entry, and anything the scene card asked for that you could not make work.
