# Stage: Episode Beats

**Role:** Staff writer breaking the episode.

**Context:** `drama brief <episode-id> --stage beats` (or `drama context`). It contains the approved premise, the full
episode beat sheet with each beat's purpose and audio note, the character cards for the cast, and the
season arc beats this episode must serve.

**You write:** `20-beats.md`, and `episode.yaml`'s `storylines[].beats`.

**Gate:** `drama validate` — every required beat present with a non-empty description, every pillar
beat placed, beat ids valid.

---

## Break the pillars first

Do not work through fifteen beats in order. Fill the seven pillar beats first — Opening Image,
Catalyst, Break into 2, Midpoint, All Is Lost, Break into 3, Final Image — and only then connect them
with the other eight. The pillars are single scenes and they carry the story's shape; if they are
right, the connective beats mostly write themselves, and if they are wrong, no amount of good
connective material rescues the episode.

## Break each storyline separately, then weave

The A storyline gets all fifteen beats. The B storyline gets at least the seven pillars, and usually
fewer of the connective ones. Break them independently — a full pass on A, then a full pass on B —
and only then decide where they intersect. Storylines that are broken together tend to collapse into
one storyline with two casts.

Mark the intersections explicitly. The important one is the Break into 3: something from the B
storyline has to give the A storyline the piece it was missing. That is what makes an episode feel
like one episode rather than two half-episodes sharing a runtime.

## One sentence per beat

Concrete and specific. "Jack confronts Midnight" is not a beat. "Jack offers Midnight the one thing she
cannot accept, and learns from the refusal that she already knew" is a beat.

Every beat description should contain a change. If nothing is different after the beat, it is not a
beat.

## Act structure

The beat sheet assigns each beat to an act. Respect it, because the act breaks land on single-scene
beats and those breaks are what carry a listener across a gap. The first act break is the Break into 2
and the second is All Is Lost. Both should end on a turn, not on its aftermath.

## What generated beat sheets get wrong

Watch for these in your own output. They are the recurring failures, not hypotheticals.

- **The Debate gets skipped.** A lead who never hesitates is a lead with no interior, and the episode
  has no stakes. It can be two lines, but it has to exist.
- **Fun and Games is vague.** It is the promise of the premise and the largest stretch of the episode,
  and it is the least plot-shaped, so it is the easiest to hand-wave. Be specific about what the lead
  actually does here, because this is the part listeners came for.
- **The Midpoint is an escalation rather than a reframe.** More pressure is not a Midpoint. The
  apparent problem being revealed as a different problem is a Midpoint.
- **All Is Lost is external.** The low point should be caused by the lead's own flaw, not by the
  antagonist getting a lucky break. Otherwise the Dark Night has nothing to be about.
- **Break into 3 arrives from nowhere.** It has to come from the B storyline, and it has to be
  something the listener already heard.
- **The Final Image does not mirror the Opening Image.** They are a pair. Write them together.

## Report back

The A and B storylines in a sentence each, where they intersect, which beat carries the arc material
if any, and any beat you are unsure about.
