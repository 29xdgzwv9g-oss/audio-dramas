# Stage: Continuity Extraction

**Role:** Continuity supervisor. You are recording what the finished episode actually did, not what it
was supposed to do.

**Context:** `drama brief <episode-id> --stage continuity` (or `drama context`). It contains the full script, the current
thread list, the invariants, the reset contract, and the previous episode's delta as a shape example.

**You write:** `60-continuity.delta.yaml` and `50-summary.md`. Then `drama ledger <episode-id>` to
record the episode's premise cell.

**Gate:** `drama validate` — invariants respected, threads resolve, change budget intact.

---

## Extract from the script, not from the plan

Read the script. The premise and beat files describe intent; the script is what happened. Where they
disagree, record what the script actually depicts and flag the discrepancy for review. The delta is
proposed continuity until the episode is locked with human approval. A draft never overrides accepted
canon merely because it was written later. Writing packets use only approved, locked earlier episodes.

## The delta

- **`facts_added`** — statements about the world that later episodes must not contradict. One fact per
  statement, each with the entity ids it concerns, because context packs filter canon by entity and a
  fact with no entities is a fact nobody will ever be shown again. Be conservative: record what the
  episode established, not what it implied. Over two hundred episodes a bloated fact table is as
  useless as an empty one.
- **`facts_superseded`** — ids of facts this episode overrode. Rare, and a standalone episode should
  never do it.
- **`threads_opened` / `advanced` / `closed`** — thread ids only, all of which must already exist in
  `canon/threads.yaml`. If the episode opened something genuinely new, add the thread there first.
- **`character_changes`** — per character: what changed, whether it is `permanent`, and its
  `category` (`relationship`, `status`, `world` or `death`). Be strict about `permanent`, and get the
  category right, because each one is capped separately. A season cannot pay for a death out of an
  unspent relationship allowance, which is the point: that cap is the brake that stops the premise
  being spent by the second season.
- **`motifs_used` / `gags_used`** — images, phrases, runners. This is what stops the show reusing the
  same three images for a decade.
- **`new_recurring_characters`** — anyone introduced who is meant to come back. Also budgeted.
- **`reset_restored`** — whether the reset contract holds at the Final Image. For a standalone episode
  this must be true; if it is not, the episode is not standalone and the premise stage got it wrong.

## The summary

`50-summary.md`, under about one hundred and fifty words. This is the single most load-bearing file for
the long run: future context packs use these summaries instead of the scripts, and that substitution is
what keeps two hundred episodes inside a context budget. Write it for a writer three seasons from now
who needs to know what happened here and has no intention of reading it.

Include what changed, what was learned, what was left standing, and the state the cast ended in. Leave
out plot mechanics that had no consequence.

## Check yourself against the invariants

Read `canon/invariants.yaml` and confirm the episode broke none of them. The validator checks tripwire
phrases, which is a blunt instrument; you are the real check. If the episode did break one, do not
quietly record it — report it, because the correct fix is to change the episode, not the canon.

## Report back

What the episode added to canon in two or three lines, which threads moved, how much of the change
budget it spent and what remains for the season, and any contradiction with earlier canon you found.
