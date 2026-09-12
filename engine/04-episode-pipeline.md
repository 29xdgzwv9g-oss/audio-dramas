# Episode Pipeline (locked process)

This is the **only** writing order. Resist extra stages.

## Why not one-shot
A full episode script in one paste collapses voice, case logic, and season crumbs. Break the job — but
stop at the minimum breaks that still catch slop.

## Why not 15 separate beat chats
Save the Cat has many beat *labels*. Treating each as its own session burns time, fragments voice, and
invites filler. One beat-sheet pass is the story break.

## What changed when this became automated
The original version of this file used **act-sized** draft breaks — three pastes per episode — and
skipped the scene outline. Both choices were correct for a manual workflow, where every break costs the
Showrunner an assembly-and-paste cycle and the scene outline is a page nobody wanted to hand-write.

`drama brief` assembles the prompt and packet, so the agent can handle each break without manual
assembly by the creator. Each writing pass still consumes session usage. That changes two things:

- **The scene outline comes back** (step 3). It is where the turn-per-scene test gets applied, and a
  scene card with no emotional turn is the cheapest slop to catch — it should have been a line of
  narration instead.
- **Drafting moves from acts to scenes** (step 4). Each scene call carries the previous scene's full
  text, which is what actually holds voice steady; an act-sized paste drifts by its own end. The
  objection to over-splitting stands for *beats*, not for scenes.

Neither change adds a stage a human has to run. The status ladder is unchanged in shape.

## Per-episode sequence

| Step | Artifact | Command | Stage reached | Done when |
| --- | --- | --- | --- | --- |
| 0 | Engine locked | — | — | `locked: true` |
| 1 | Season compact / crumb decision | `drama brief <id> --stage premise` | `premised` | Crumb decision recorded (0–2); premise cell chosen against the ledger |
| 2 | Case brief | (same packet) | `premised` | Mystery question + stakes + AOW + toys |
| 3 | STC beat sheet (single pass) | `drama brief <id> --stage beats` | `beated` | Every required beat filled with **heard** action |
| 4 | Scene outline | `drama brief <id> --stage scenes` | `outlined` | Cards within the configured scene-count band, each with a conflict and an emotional turn |
| 5 | Script, scene by scene | `drama brief <id> --stage draft --scene N` | `drafted` | Every scene drafted; validator clean |
| 6 | Voice pass | `drama brief <id> --stage voice` | `voiced` | Blind test passes; anti-slop checklist passes |
| 7 | Continuity delta | `drama brief <id> --stage continuity` | `logged` | Crumbs spent recorded; premise cell in the ledger; indexes regenerated |

Run `drama validate <id>` between every step. It is the anti-slop checklist's mechanical half, and it
fails the episode rather than politely warning.

Optional only if a gate fails: **one** targeted rewrite (voice blind-test fail, mystery unpaid, midpoint
soft). Do not add outline-of-the-outline stages.

## Series regulars vs guests
- Regulars: full `templates/character-sheet.md` with `voice_lock_complete: true` before any dialogue draft.
- Guests / AOW: short card (name, want, lie, 3 voice tells, audio ID). Promote to full sheet only if they recur.

## City growth rule
- Before ep01: city snapshot only (`templates/city-snapshot.md` → bible).
- New district: create `district-card` when the case needs it, never “because the map looks empty.”
- Deep lore pulls: on demand into the episode packet — never dump the city folder into ChatGPT.

## Status ladder
The prose ladder was `idea → brief → beats → script → revision → locked`. The machine-readable stage
field on each episode is finer, and carries the production tail the prose ladder stopped short of:

```
slotted → premised → beated → outlined → drafted → voiced → logged → locked → recorded → mixed
```

Mapping: `idea`→`slotted`, `brief`→`premised`, `beats`→`beated` (plus the new `outlined`),
`script`→`drafted`, `revision`→`voiced`, and `locked` gains `logged` before it. `stage` in
`episode.yaml` is the only truth; every index and the board are generated from it. The old
`next_file` / `next_section` front matter is retired — it lived in four files at once and had already
drifted.
