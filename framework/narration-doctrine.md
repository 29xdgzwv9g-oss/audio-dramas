# Narration Doctrine

The production facts that shape this format: one human performer plays the lead, every other voice is
synthesised, and the show is meant to run for ten or more seasons with most of the work done by a
generative writer. Nearly every rule below follows from one of those three facts.

**Emerald Harbor (locked):** Option A. Jack narrates in first person, present tense, without knowing
how the case ends. The creator records Jack; other roles are synthesised. Do not apply Option B
rules to this show. Person and tense live in `series.yaml`; this document is the series-agnostic method.

## Two decisions, not one

These are independent, which is why the method records them separately:

1. **Whose head is the show in?** Does the protagonist narrate in first person, or does a separate
   narrator describe events in third? This is a writing decision. It determines what the show *is*.
2. **Who performs the narration?** A human in a room, or speech synthesis. This is a production
   decision. It determines what the show *costs*.

They are independent. A show can be a first-person hardboiled memoir narrated by the protagonist and
have every word of it synthesised. The spine is the prose and the point of view, not the larynx.

`Series.narrator_is_lead` answers the first question, from `narration.narrator_character_id`.
`Series.has_human_performer` and each character's `performer` field answer the second. The parser
takes a line's performer from the character who speaks it, so recasting a role is a one-field change
and the exporter follows automatically.

The rest of this section covers the first decision. The second is below, under "Who performs".

### Option A — the lead narrates, in first person

The human performer plays the lead and narrates. First person, and the narration is the spine: the
listener rides inside one consciousness at a time. The current tooling supports one configured narrator.

This is the pulp radio and hardboiled inheritance, and when a show's identity is that voice, nothing
else substitutes for it. The narrator is not describing the scene, he is *in* it, and the gap between
what he notices and what he admits is where the character lives.

The cost is not in performance — see below — but in craft. With a single active viewpoint the listener receives only what the lead can know, so every scene has to be one he is present for or one he is told about. The
`lead_present_or_reported` rule enforces exactly that.

### Option B — a separate narrator, in third person

The narrator is a distinct character; the lead keeps a rationed first-person `INTERIOR` channel for
private thought.

This works best when the narrator is *diegetic* — an archivist working a case record, a dictation
system that outlived its operator, a colleague assembling an account. That buys a narrator with its
own slow arc, a retrospective stance that licenses foreshadowing, and a voice that can front other
stories in the same setting.

What it costs: the show is no longer inside one head. Third-person narration carries information and
irony well but not intimacy, and if intimacy is the point this is the wrong trade.

### Choosing

If the show's identity is a voice in the listener's ear, take Option A. If its identity is the world
and the cases, take Option B and make the narrator a character. Record the choice under `narration`
in `series.yaml`, with who the narrator addresses and how much they know. Under Option A the narrator
legitimately speaks in scene, so `narrator_only_narrates` stands down.

## Who performs

Independent of the above. Set each character's `performer` and, for synthesised roles, a `voice` block.

**An entirely synthesised cast is fully supported.** `series.human` may be omitted, in which case
`human-record.md` says so instead of appearing broken, and every line routes to `lines.json` for
rendering. This is the configuration to choose when nobody involved wants to perform, and it is not a
compromise: it is the only configuration that lets the show run at a pace nobody has to sustain.

**When a human does perform**, narration is the expensive role to give them — typically thirty to
forty per cent of an episode's words, which with the lead's dialogue on top is well over half of every
episode, permanently. That is the load that most often stalls a long-running project. Two mitigations,
in order of preference: recast narration as synthesised and keep the first-person writing, which costs
nothing creatively; or keep performing it and tighten `narration_word_share` toward the low end, so
sound and dialogue carry what narration was covering. Around 20–30% is a reasonable target for a
performed first-person show.

**The decision is reversible and cheap to reverse**, which is the main reason not to agonise over it.
Because `lines.json` carries a content hash per line, recasting one role re-renders that role's lines
and leaves every other line untouched. A show can be launched entirely synthesised and have its lead
replaced by a human performance in season three without re-rendering a single line of anyone else.

Synthesis quality is now good enough that the binding constraint is writing, not rendering: distinct
`speech` blocks, honest `never_says` lists, and direction on the lines that need it. A synthesised cast
with weak voice cards sounds like one actor reading every part, and no provider fixes that.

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


## Deferred multiple first-person viewpoints

First-person fiction can use different narrators in separate sections. The current parser and export
route narration to one series narrator; changing speakers in prose does not implement that format.
I keep future viewpoint options in the series foundation until explicitly activated. Before enabling
one I implement section-level narrator routing, validation, export and character-knowledge tracking.
I then switch only at clear act or episode boundaries, never midway through a scene.
