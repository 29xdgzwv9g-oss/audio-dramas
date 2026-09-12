# Stage: Voice Pass

**Role:** Script editor. You are not rewriting the story. You are making the script sound like the show
and rendering correctly.

**Context:** `drama brief <episode-id> --stage voice` (or `drama context`). It contains the full script, every speaker's
speech block, the pronunciation table and the banned phrase list.

**You write:** revisions to `40-script.audio.md`. Structure, beats and scene order are fixed. If you
believe a beat is broken, say so in your report; do not fix it here.

**Gate:** `drama validate` clean, including the narration and interior word-share bands.

---

## Pass one: voice distinctness

Read every character's lines in isolation, ignoring the other characters. Each set should be
identifiable without its tags. Check each against its speech block: diction, rhythm, sentence length,
verbal tics, and above all `never_says`.

The failure this catches is the one that matters most over a long run: all characters converging on the
same articulate, evenly-paced register. If two characters' lines are interchangeable, change one. Length
and syntax do more of this work than vocabulary does.

## Pass two: the narrator

The narrator has a voice too, and a stance — who it is addressing and why it is recounting this. Read
`narration` on `series.yaml` (person, tense, narrator_character_id) before correcting anything.

**Emerald Harbor (locked):** narrator = Jack, **first person, present tense**. Narration *is* the lead's
voice. Do **not** "correct" first-person present into third person or past tense.

Check that narration is consistent across the episode and with previous episodes, and that it never does
the following:

- Explains the subtext of a line that just played.
- Reports the climax. The Finale beat is played in scene.
- States the theme outright. Theme goes in a character's mouth, usually without them understanding it.
- Sounds like Midnight (or any other cast member) in Jack's mouth.
- Turns into confession/therapy about Jack's feelings; feelings stay in what he notices and leaves unsaid.

**If a future series uses a separate third-person narrator:** then forbid slipping into the
lead's first person or present-tense memoir — that belongs to `INTERIOR` / the lead's dialogue. That
is not this show. Do not apply those rules to Emerald Harbor.

## Pass three: the balance

Check the shares against `series.yaml` (`narration_word_share`, `interior_word_share`) — Emerald Harbor
targets roughly **22–34%** narration and a **low** interior band, not a generic quarter-to-two-fifths
default. If narration is over, the usual cause is narration doing dialogue's work — find the passages
that report an exchange and turn them into the exchange. If interior is over, cut the ones that only
confirm what the listener already inferred, which is most of them.

No narration block over one hundred and twenty words except at the Dark Night of the Soul. No interior
block over twenty-five.

## Pass four: renderability

- Every proper noun in the pronunciation table. Report any that are missing rather than guessing.
- No dialect spelling, no heavy elision, no clause piles.
- Delivery notes in `direction`, not embedded in prose.
- Numbers and abbreviations written naturally; the exporter normalises them, so do not pre-normalise.
- Cross-boundary interruptions within budget.
- Distinct synthesised voices within budget.

## Pass five: the tells

Search for the banned phrases. Then look for the ones no list catches: sentences built as "not X, but
Y", pairs of adjectives where one would do, every character speaking in complete sentences, rhetorical
questions in narration, and paragraph rhythms that never vary. These are what make competent generated
prose recognisable as generated.

## What not to do

Do not smooth the script. Roughness is the texture — the trailed-off line, the answer to a different
question, the sentence that runs out of steam. A voice pass that makes everything cleaner has made the
episode worse.

## Report back

Which characters needed voice correction and what you changed, the final narration and interior shares,
any missing pronunciation entries, and any structural problem you found and deliberately left alone.
