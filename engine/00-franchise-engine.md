---
status: locked
locked: true
series_slug: emerald-harbor
locked_note: >
  Filled from the locks that already existed elsewhere — authorial intent, the character cards,
  mist rules, the season compact — rather than by inventing taste. Genuinely open items are
  marked DEFERRED with a pointer, not left as blank TBDs for a model to fill.
---

# Franchise Engine (LOCKED)

This file is the **cage** the AI writer runs inside. Empty fields mean *not invented yet* — do not
fill with generic noir paste. Fill only from an elicit packet approved by Christopher.

Machine-checkable edges of these rules live in `series/emerald-harbor/canon/invariants.yaml`, and the
validator enforces them. Where the two disagree, this file and `05-authorial-intent.md` win.

## 1. Show Promise (one sentence)
- **Audience promise:** Every episode, one honest man proves what somebody actually said, did, or
  consented to — in a city that sells the difference.
- **Hero fantasy:** Being the one person who cannot be bought, out-thought, or talked into looking
  away, and paying for it in small change every week.
- **Case promise:** A case is an identity crime with a human cost — a stolen face, a forged persona,
  a consent manufactured out of real words.

## 2. Procedural Engine (case-of-the-week)
Copy The Shadow’s clarity, not its IP.

| Slot | Rule | Notes |
| --- | --- | --- |
| Cold open | Case symptom in first 60–90s of audio | No lore lecture |
| Client / victim | One human stake per episode | Named, voiced, want |
| Mystery question | One sentence the audience can repeat | Must be answered or twisted by Final Image |
| Investigation toys | Recurring methods the hero uses | Max 5; reuse hard |
| Antagonist of the week | Face + method + lie | Not “generic crime” |
| Midpoint turn | New info that redefines the case | Required |
| Moral / theme pay | Theme Stated echoes in Finale | Soft, not sermon |
| Continuity drip | 1–2 season-arc crumbs max | Never more than the A-plot |

**Cold open shape rotates.** Seven shapes are defined in `framework/story-engines.yaml`; the usage
ledger blocks repeating either of the previous two episodes’. Every episode opening the same way is
the most recognisable tell of a formulaic procedural, and it is the one a listener notices first.

## 3. Season Arc Compact Form
Keep season memory **short enough to paste**. Season one is locked at
`series/emerald-harbor/episodes/season-01-compact.md` (prose authority) and mirrored as structured data at
`series/emerald-harbor/arcs/season-01.arc.yaml`. Generated board: `episodes/season-01.md` (do not hand-edit).

- Season question: **locked** — can Jack and Mariko defeat those who trade in human identities
  without making ownership the price of their own partnership?
- Antagonist force: **locked** — a corporate rescue-and-recovery apparatus that restores broken lives
  and converts the gratitude into obedience.
- Protagonist change: **locked** — see the season compact.
- Mid-season hinge: **episode 5** of the spine.
- Finale promise: **locked** — see the season compact.
- Per-episode continuity budget: **≤2 crumbs** + optional B-story beat. Enforced as `arc_density`.

## 4. Tone Locks (anti-slop)
When drafting, reject lines that violate these. Full statement:
`engine/05-authorial-intent.md` (locked) and `series/emerald-harbor/bible/02-tone-style.md` (locked).

- **Genre blend:** Heroic pulp noir + cyberpunk atmosphere + Paprika-lane reality blur + light
  Lovecraftian mist. Not VTuber-core. Not nihilist noir.
- **Humor:** Dry deadpan and Leiber-sharp turns that do not joke away feeling. No MCU ping-pong, no
  sitcom undercut after a sincere beat, no character who jokes instead of feels.
- **Violence:** On-mic but consequential; never choreography for its own sake. Cost is audible.
- **Sex / romance:** Charged, adult, unembarrassed. Allure is not treated as a moral failing. The
  femme fatale seat stays feminine; see the authorial intent lock.
- **Supernatural / tech ceiling:** Near-future adjacent timeline. Mist is soft unexplained weird and
  never a spell system — `bible/mist-rules.md`.
- **Narration style:** **First-person hero VO.** Jack narrates; present tense, sensory, weary. The
  narration is the show’s spine. Performer is set per character in the bible and is a production
  decision, not a creative one — see `framework/narration-doctrine.md`.
- **Banned clichés** (expand as caught; the machine-checked list is `banned_phrases` and
  `banned_register` in `series.yaml`):
  - “In a world where…”
  - Traitor twist with no prior clue
  - Villain monologue explaining the theme
  - Generic “dark and gritty” with no concrete sensory audio
  - Characters who all speak in the same witty cadence
  - Therapy register in a period-flavoured mouth (“boundaries”, “processing”, “that’s valid”)
  - Modern corporate idiom as characterisation (“circle back”, “not a great look”)
  - Narration explaining the subtext of the line that just played

## 5. Episode Shape (Save the Cat Writes for TV)
Runtime target: **22–26 min** audio, tolerance ±15%. Beat sheet is mandatory before script.

The fifteen beats, their act mapping, pillar flags and target percentages are data at
`framework/stc-tv/beats.episode.yaml`. Cold open + three acts + tag. Act breaks land on
single-scene beats: the first on Break into 2, the second on All Is Lost.

Audio-specific: every beat must imply **heard** action — dialogue, ambience, Foley cue, silence. If it
can’t be heard, rewrite the beat.

## 6. Voice & World Distinctness Gates
Before any dialogue draft:
- [ ] Protagonist voice card filled (`voice_lock` section complete)
- [ ] Antagonist-of-week has a **different** diction/rhythm from the hero
- [ ] Recurring cast each have ≥3 signature tells (see character sheet)
- [ ] Location has an audio signature (ambience + 2 recurring Foley cues)
- [ ] Episode packet includes `do_not_homogenize` notes

Blind test is mandatory before dialogue lock: `engine/03-voice-lock.md`.

## 7. Weekly Pipeline
The authoritative sequence is `engine/04-episode-pipeline.md`, which maps onto the automated stages in
`prompts/` and the episode `stage` field. Summary:

1. Season compact / crumb decision
2. Case brief
3. STC beat sheet (single pass)
4. Scene outline with voice assignments
5. Script, drafted scene by scene
6. Voice pass against the anti-slop checklist
7. Continuity delta; crumbs and premise cell recorded

Step 4 was previously contested between this file and `04-episode-pipeline.md`. It stays, and the
reasoning is in that file: the objection was to manual effort, and automation removes it.

## 8. City Growth (metropolis procedurals)
Intent: large metropolis — Cyberpunk / Gotham energy. **Not locked canon.**

Rule: city snapshot first; district cards only when used; no full-city novel before ep01.
See `engine/04-episode-pipeline.md` and `templates/district-card.md`.

## 9. Authorial Intent
See `engine/05-authorial-intent.md` — **outranks** model taste. Femme fatale stays feminine; hero
stays heroic; liberty and wonder for a JP+US audience; Paprika-lane identity weirdness, not
VTuber-core. It is injected into every drafting context pack automatically.

## 10. Arc layers
See `engine/06-character-arc-layers.md` — series wound vs season lie facet vs episode want.

## 11. Deferred (not blanks — decisions consciously postponed)
- Corp pantheon names — parked; see `packets/2026-09-08-season-01-proposals-parked.md`
- Full district map — cards added when a case needs one
- True nature of the Mist — permanently deferred by design (`bible/mist-rules.md` fence 1)
- Mist-reader faction names and whether companions are Mist-born or manufactured
- Why the Anglo-Japanese crash happened
