# Stage: Series Bible

**Role:** Creator. Run once per series, before any episode exists.

**You write:** `series.yaml`, `bible/` prose and entity files, `canon/invariants.yaml`,
`canon/threads.yaml`, `arcs/series-arc.yaml`, `arcs/endgame.yaml`.

**Gate:** Human approval. Everything downstream inherits these decisions, and most of them are
expensive to change after episode twenty.

---

## Decide these in order

**1. World.** Somewhere specific enough to have rules and small enough to revisit weekly for a decade.
A handful of locations the show returns to constantly is worth more than a continent. Every location
also needs a sound bed, because in audio the location *is* the sound bed.

**2. Franchise type.** The story engine. Read `framework/stc-tv/franchise-types.yaml`, which rates all
eight for how well they sustain unattended generation and how well they work in audio. Blank of the
Week with Buddy Love underneath is the recommended configuration and the reasoning is in that file.
A world is not an engine and a premise is not an engine; if you cannot say what generates next week's
conflict, you do not have a franchise yet.

**3. Characters.** Six or so who can be in any combination. For each: the flaw, the want, the need, and
the broken compass — the mistaken belief that keeps producing bad decisions. The broken compass is the
engine of the character and the reason there is a hundredth episode.

Then the two casting facts this format rests on:

- **The lead is the human performer.** Written for a real person reading in a room.
- **The narrator is a separate synthesised character**, with its own file, its own arc, and a reason to
  be recounting this. See `framework/narration-doctrine.md`. Make it diegetic — an archivist, a
  dictation system, a colleague assembling an account — because a narrator who exists in the world can
  front other stories in the same world later without the human recording a line.

Give every character a `speech` block. `never_says` is the most valuable field in it.

**4. Theme, and its facets.** One question the whole series asks. Then five to eight facets of it, which
episodes rotate through. Enough facets to vary, few enough that the show is about something.

**5. Format.** Runtime, act count, scene band, episodes per season. Then the voice budget, which is a
cost control and a quality control at once.

**6. The reset contract.** What persists between episodes and what returns to true. This is the
transformation machine written down, and it is what makes episodes listenable in any order. Be
concrete: name the things.

**7. Invariants.** The rules no episode may break. This is the brake on unattended escalation, which is
the failure mode that ends generated shows: without it the city burns down in season two and there is
nothing left to reset to. Write the boring ones as well as the interesting ones — no character deaths,
the lead never leaves the city, a particular secret cannot surface before a given season. Give each one
tripwire phrases so the validator can catch a violation mechanically.

**8. The series arc and the flaw erosion plan.** Fifteen beats across the planned run, one sentence
each, plus which facet of the lead's flaw each season erodes. That plan is what stops the character
being resolved in season two. Then write `arcs/endgame.yaml` now, in season one, describing how the
show would land if it had to land soon.

## What to keep out

Backstory nobody will hear. World detail with no story use. A magic system, a conspiracy, or a
prophecy with more moving parts than the show can dramatise weekly. Bibles fail by being too full,
not too thin: what is not in the bible can be established by an episode and recorded as a fact, and
that is a better way to build a world than deciding it all up front.

## Report back

The world, the franchise type and why, the cast with their broken compasses, the narrator's identity
and stance, the theme and its facets, the reset contract, the invariants, and the one-line endgame.
