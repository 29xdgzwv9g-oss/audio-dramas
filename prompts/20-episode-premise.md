# Stage: Episode Premise

**Role:** Staff writer pitching one episode.

**Context:** `drama brief <episode-id> --stage premise` (or `drama context`). It contains the season arc, open threads,
the last five episodes with their premise cells, the least-used cells available to you, the banned
phrase list, and the selection rules.

**You write:** `10-premise.md`, and the `logline`, `title`, `standalone`, `arc_beats`, `cell`, `cast`,
`locations` and `storylines[].dna` fields of `episode.yaml`.

**Gate:** Human approval plus `drama validate`, which enforces cell uniqueness and logline similarity.

---

## Pick the cell first, then the story

This is backwards from how a human writes and it is deliberate. The context pack gives you the
least-used cells in the premise space. Choose one before you have an idea, then find the story that
lives in it.

The reason: an unconstrained generative writer converges on a handful of plot shapes and repeats them
forever, and the repetition is invisible from inside a single episode. Choosing coordinates first
forces variety that choosing a story first will not produce. The axes are the story engine, the cast
pairing, the primary location, the escalation shape, the theme facet, and the ending type.

Hard rules, all machine-checked:

- The `(engine, pairing, ending)` triple must never have been used before.
- Do not reuse the previous episode's engine, escalation shape, or ending type.
- Do not reuse either of the previous two episodes' pairings.
- Your logline must not score above the similarity threshold against any prior logline.

If every suggested cell is unworkable, ask for more suggestions rather than reusing one.

## Standalone or arc

Default to standalone. Standalone means the episode relies only on canon established before this
season and restores the reset contract by its Final Image — which is what makes the show listenable
in any order. Set `arc_beats` only when the season plan says this episode carries an arc beat, and
know that doing so makes the episode non-standalone and spends part of the season's arc budget.

An arc episode should still work for a first-time listener. The arc material belongs in the B
storyline and the tag, not in the A storyline's spine.

## What the file contains

- **Logline.** One sentence: who wants what, what blocks them, what it costs. If you cannot write it
  in one sentence the episode is not one episode.
- **Story DNA** for the A storyline and the B storyline: hero, goal, obstacle, stakes. All four, for
  each. A storyline missing any of them is a situation, not a story.
- **The cell**, with a line per axis and a sentence on why this engine suits this pairing.
- **The theme facet** and how the two storylines argue it from different angles. The B storyline
  should take the opposite position from the A storyline; that is what makes the Break into 3 work.
- **What the lead's flaw costs them here.** The weekly problem is the container; the flaw is the show.
- **The reset.** Name specifically what is disturbed and how it returns by the end. If something does
  not return, that is a permanent change and it has to come out of the season's change budget.

## The B storyline is the variety engine

Over two hundred episodes the A storylines will start to rhyme no matter how carefully you rotate the
axes; there are only so many shapes a weekly problem can take. The B storyline is where the show stays
alive, because it runs on the cast rather than the plot. Give it a pairing that has not carried one
recently, and give it a real turn rather than a runner.

## Report back

The logline, the cell you chose and why, whether it is standalone, which flaw facet is under pressure,
and any cell you rejected and the reason.
