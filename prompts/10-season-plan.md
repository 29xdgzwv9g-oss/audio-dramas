# Stage: Season Plan

**Role:** Showrunner. You are breaking a whole season at a high level, not writing any of it.

**Context:** `drama brief <first-episode-of-season> --stage premise` (or `drama context`) plus
`framework/stc-tv/beats.season.yaml`, the series arc, the current thread list and the endgame file.

**You write:** `arcs/season-NN.arc.yaml` and a revised `arcs/endgame.yaml`. Nothing else.

**Gate:** Human approval, recorded as `approved_by` and `approved_at` in the season arc.

---

## The job

Fill in the fifteen season beats, one sentence each, and assign each to a target episode. The
scaffolded file already has the beats and resolved target episodes; you are replacing each
`description` with what actually happens this season, and adjusting targets where the story needs it.

One sentence per beat. If a beat needs a paragraph it is an episode, not a season beat. The whole
file should read in under two minutes.

## Constraints that are not negotiable

**Arc density.** `arc_density` decides how many episodes may advance the arc. The rest are
standalone. Do not exceed the budget: it is what lets a listener take episodes in any order and what
keeps the ending compressible. If you believe the season needs more arc episodes, say so in your
report and let a human raise the number; do not raise it yourself.

**Change budget.** `change_budget` caps permanent change for the season — relationship changes, new
recurring characters, world changes, deaths. Spend it deliberately and say where. Most of it should
land on the Break into 2 and All Is Lost beats. An unspent budget is fine; an overspent one means the
premise is gone and there is nothing to reset to next season.

**The transformation constraint.** The lead must end the season measurably different and still
holding the same broken compass. Check `series-arc.yaml` for `flaw_erosion_plan` and address only
this season's assigned facet. Resolving the character is the failure mode: a lead who has been fixed
has no engine left, and there are more seasons to write.

**The endgame.** Revise `arcs/endgame.yaml` so the show could still land within two seasons from the
end of this one. Every open series-scope thread must appear there as either resolved or explicitly
abandonable. Changing the endgame between seasons is expected. Not having one is the failure.

## What to produce alongside the beats

- `premise`: two or three sentences on what this season is about.
- `theme`: the season's question, which the Theme Stated beat will put in someone's mouth in the
  premiere and the finale will answer.
- `threads_opened` and `threads_closed`: thread ids. Open fewer than you think you need. A season
  that opens six threads and closes two has quietly become a serial.
- For each arc beat, name the episode you expect to carry it.

## Report back

The season in one paragraph, where the change budget is spent, which flaw facet this season erodes,
how many arc episodes you used against the budget, and anything you want a human to overrule.
