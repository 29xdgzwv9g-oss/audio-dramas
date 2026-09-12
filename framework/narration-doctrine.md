# Narration Doctrine

The production facts that shape this format: one human performer plays the lead, every other voice is
synthesised, and the show is meant to run for ten or more seasons with most of the work done by a
generative writer. Nearly every rule below follows from one of those three facts.

## The casting decision

**The narrator is a synthesised voice. The human performer plays the lead and does not narrate.**

Three reasons, in order of weight.

**Recording load.** Narration is the largest single block of words in an audio drama, typically thirty
to forty per cent of the script. In a twenty-five minute episode that is well over a thousand words,
which is eight minutes of finished audio before retakes. A human who narrates *and* plays the lead is
performing the majority of every episode, permanently. That is the commitment that ends long-running
projects, and it directly contradicts the goal of a show that mostly runs itself.

**Comparative advantage.** Sustained, even-paced prose is what speech synthesis does best; it is the
audiobook case these systems are built for. Reactive, emotionally-turning dialogue is what it does
worst, and what a human does without effort. Assigning narration to the human and dialogue to the
machine puts both performers on their weakest ground.

**Consistency across a decade.** A synthesised narrator sounds identical in episode 200 and episode 1.
A human voice, microphone, and room do not. A human narrator who is also in the scenes doubles that
exposure to drift.

## The two channels

Handing narration to a machine would ordinarily cost the format its first-person interiority, which is
where cheap exposition and dramatic irony live. Keeping two separate narration channels avoids that.

| Channel | Performer | Person | Tense | Carries |
| --- | --- | --- | --- | --- |
| `NARRATION` | synthesised narrator | third | past | Place, time, recap, transitions, exposition, retrospective irony |
| `INTERIOR` | human (the lead) | first | present | Private thought, doubt, the thing the lead will not say aloud |

`NARRATION` hauls the freight. `INTERIOR` is a scalpel: short, rationed, and placed only where a
private thought changes how a line lands. The word-share bands in `series.yaml` are enforced by the
linter precisely because a generative writer left alone will drift back toward wall-to-wall narration,
which is the single most common failure of AI-written audio drama.

Default bands, overridable per series:

- `NARRATION` between 25% and 40% of total words.
- `INTERIOR` no more than 15% of total words, and no block longer than 25 words.
- No `NARRATION` block longer than 120 words. The Dark Night of the Soul beat is the one place a long
  block is correct, and it is capped anyway.

## The narrator is a character

The narrator should be a named entity inside the world with an entry in `bible/characters/`, not a
disembodied voice. This is worth more than it first appears.

- It has its own slow arc across ten seasons: what it knows, what it withholds, why it is telling this.
- It explains the retrospective stance. A narrator who is compiling, recounting, or testifying has a
  reason to know how each story ends, which licenses foreshadowing and irony.
- It is the franchise device for the shared setting. The same narrator can front other stories in the
  same world without the human performer recording a line, which is what makes the setting expandable
  rather than a single show.
- It gives the show a recognisable front door. Long-running audio series are identified by their
  narrator's voice more than by anything else.

Workable framings: an archivist working through a case record; a dictation system that outlived its
operator; a city intelligence that observed everything; a colleague assembling an account after the
fact. Choose one and record it in `series.yaml` under `narration`, along with who the narrator is
addressing and how much it knows.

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

`drama export` produces `build/human-record.md`: only the `INTERIOR` and lead `DIALOGUE` lines, in
recording order, grouped by scene, each with a slate ID that matches its line ID in `build/lines.json`.
The synthesised line immediately preceding each one is quoted for context so the performer knows what
they are reacting to, and pronunciation notes for anything in that scene are inlined.

Export is idempotent per line via content hashes. Rewriting one exchange re-renders that exchange
rather than the episode, which over two hundred episodes is the difference between a tolerable
synthesis bill and an absurd one, and between a twenty-minute pickup session and a full re-record.
