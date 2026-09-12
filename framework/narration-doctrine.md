# Narration Doctrine

The production facts that shape this format: one human performer plays the lead, every other voice is
synthesised, and the show is meant to run for ten or more seasons with most of the work done by a
generative writer. Nearly every rule below follows from one of those three facts.

## The casting decision

Who narrates is the creator's call, not the framework's, because it is a decision about what the show
*is*. Both configurations are supported. What follows is the trade, stated honestly, so the choice is
made with its cost visible rather than by default.

### Option A — the lead narrates, in first person

The human performer plays the lead and narrates. First person, and the narration is the spine: the
listener rides inside one consciousness for the whole run.

This is the pulp radio and hardboiled inheritance, and when a show's identity is that voice, nothing
else substitutes for it. The narrator is not describing the scene, he is *in* it, and the gap between
what he notices and what he admits is where the character lives. That is not a production detail; it
is the reason to make the show.

What it costs: narration is the largest single block of words in an audio drama, typically thirty to
forty per cent of the script. Add the lead's dialogue and one human is performing well over half of
every episode, permanently. This is the configuration that most often stalls a long-running project,
and it is in direct tension with wanting the show to mostly run itself. It also carries drift risk —
a human voice, microphone and room do not sound the same in episode 200 as in episode 1.

The mitigation is not to reassign narration but to **spend less of it**. Tighten
`narration_word_share` toward the low end, let sound and dialogue carry what narration was covering,
and the human's load falls substantially without touching the spine. The linter measures this, which
is what makes the discipline hold across two hundred episodes instead of one.

### Option B — a synthesised narrator, with the human as lead only

The narrator is a separate synthesised character; the human performs the lead's dialogue and a
rationed first-person `INTERIOR` channel.

This roughly halves the human's recording load, and it puts each performer where they are strongest:
sustained even-paced prose is the case speech synthesis is built for, while reactive, emotionally
turning dialogue is what it does worst and what a human does effortlessly. A synthesised narrator also
sounds identical in episode 200 and episode 1.

It works best when the narrator is a *diegetic* entity with its own bible entry — an archivist working
a case record, a dictation system that outlived its operator, a colleague assembling an account. That
buys a narrator with its own slow arc, a retrospective stance that licenses foreshadowing, and a voice
that can front other stories in the same setting without the human recording a line.

What it costs: the show is no longer inside one head. Third-person narration can carry information and
irony but not intimacy, and if intimacy is the point, this is the wrong trade.

### Choosing

If the show's identity is a voice in the listener's ear, take Option A and control the share. If the
show's identity is the world and the cases, take Option B and make the narrator a character.

Record the choice in `series.yaml` under `narration`, along with who the narrator is addressing and how
much they know. `Series.narrator_is_lead` reports which configuration is active, and the validator
adapts: under Option A the narrator legitimately speaks in scene, so that check stands down.

## The two channels

| Channel | Person | Tense | Carries |
| --- | --- | --- | --- |
| `NARRATION` | first under Option A, third under Option B | past or present | Place, time, recap, transitions, exposition, irony |
| `INTERIOR` | first | present | Private thought, doubt, the thing the lead will not say aloud |

Under Option B, `NARRATION` hauls the freight and `INTERIOR` is a scalpel — short, rationed, placed
only where a private thought changes how a line lands. Under Option A the two collapse, since
first-person narration already carries interiority; a show may still keep `INTERIOR` to separate
unspoken thought from narrated recollection, but most do not need to.

The word-share bands in `series.yaml` are enforced because a generative writer left alone drifts toward
wall-to-wall narration, which produces an audiobook rather than a drama. That is the most common
failure of AI-written audio drama and it is worth a hard limit under either option.

Defaults, overridable per series:

- `NARRATION` between 25% and 40% of total words. Under Option A, consider 20–30% instead: the human
  records every word of it.
- `INTERIOR` no more than 15% of total words, and no block longer than 25 words.
- No `NARRATION` block longer than 120 words. The Dark Night of the Soul beat is the one place a long
  block is correct, and it is capped anyway.

## Scene construction rules

These exist so the human's recording load stays bounded and the synthesised voices stay inside the
range where they are convincing.

**The lead is in every scene, or the scene is reported.** A scene without the lead needs a second
performer configuration and breaks the memoir logic. When the story genuinely needs one, mark the
scene `reported: true` and let the narrator relay it.

**Cap simultaneous speakers.** Three voices in a scene is comfortable, four is the limit, five is
noise. Listeners have no faces to read.

**Cap distinct synthesised voices per episode.** The default is five. This is a cost control and a
quality control: reusing recurring characters is both cheaper and better than inventing a guest.

**Avoid interruptions across the performer boundary.** A synthesised line that cuts off a human line,
or vice versa, has to be edited by hand against audio that was rendered without knowledge of the
other take. A few per episode are fine and add life; the linter caps them because a generative writer
will happily write twenty.

**Establish place in the first three lines of every scene.** Through ambience or a narration line, not
through a character announcing where they are.

**Never narrate the climax.** The Finale beat has to be played in scene. A narrator reporting the
resolution turns the episode's best moment into a summary. This is the most common structural mistake
in generated audio drama and it is worth a dedicated lint rule.

## Writing for synthesis

Practical constraints that improve the rendered audio, all of them checkable.

- Every proper noun in the script must appear in `bible/pronunciation.yaml`. Over ten seasons a name
  pronounced two ways is a continuity error the listener notices more than a plot hole.
- Numbers, dates, and abbreviations are expanded at export. Write them naturally; the exporter
  normalises them.
- One idea per line. Synthesis handles a clean declarative sentence better than a clause pile.
- Emotional direction belongs in the line's `direction` field, not embedded in the prose. Directions
  map to the provider's parameters at export time.
- Avoid dialect spelling and heavy elision. It rarely survives synthesis and rarely reads as intended.
- Distinguish characters by diction, rhythm, and sentence length rather than accent. Those survive
  synthesis; accents mostly do not. Each character's `speech` block exists for this and includes a
  `never_says` list, which is the most effective single tool for keeping voices distinct across a
  long run.

## What the human actually records

`drama export` produces `build/human-record.md`: every line whose performer is the human, in recording
order, grouped by scene, each with a slate ID matching its line ID in `build/lines.json`. Which lines
those are follows from the casting choice — under Option A narration is included, under Option B it is
not — because the exporter reads each character's `performer` rather than assuming. The synthesised line
immediately preceding each one is quoted for context so the performer knows what they are reacting to,
and pronunciation notes for anything in that scene are inlined.

Export is idempotent per line via content hashes. Rewriting one exchange re-renders that exchange
rather than the episode, which over two hundred episodes is the difference between a tolerable
synthesis bill and an absurd one, and between a twenty-minute pickup session and a full re-record.
