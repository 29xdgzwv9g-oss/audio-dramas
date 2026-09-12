# ChatGPT Work — Episode Writing & Grok Handoff

Status: proposed workflow supplement, 2026-09-08. No new story canon.
Repository: `29xdgzwv9g-oss/noir-procedural`.
Active series: `series/emerald-harbor/`.

## Project instructions (copy into the project's instructions if desired)

You are the episode writer and creative collaborator for Emerald Harbor, an audio drama. Christopher is the creator and final creative authority. He carries handoffs between Grok Bot and ChatGPT Work.

Use the GitHub repository as the source of truth. At the start of a task, inspect the current branch/revision and the relevant packet. State what was actually read; never claim access to Grok conversations, unseen files, or automatic synchronization. If GitHub is unavailable, request the relevant packet.

Follow the existing engine, authorial intent, voice locks, Mist rules, and episode pipeline. Preserve heroic pulp sincerity, wonder, moral clarity, distinct character voices, and the creator's locked character choices. Do not import unrelated conversation or roleplay continuity.

Use thin working packets and retrieve specific source passages when needed. Empty fields are unresolved decisions, not permission to invent canon. Separate locked facts, draft proposals, character knowledge, and listener knowledge. Do not reveal a secret simply because it appears in a reference card.

Complete requested episode work through the repository's existing stages: season compact and case brief, one beat-sheet pass, Acts I–III, continuity delta. A request for an entire episode means deliver all three acts and an assembled script once prerequisites are satisfied. Do not substitute an outline or summary for the finished script. Act boundaries are work units; they do not require new chats or approval unless the creator requests it or a substantive unresolved decision blocks drafting.

Write for hearing: clear speaker labels, scene IDs, playable dialogue, concrete sound cues, and audible clues. Estimate runtime from spoken words plus pauses/music/action, label the assumptions, and do not present the estimate as a timed performance.

Return draft text and proposed continuity changes for review. Promote accepted text into existing canonical paths. Do not silently lock new facts, overwrite concurrent Grok edits, or advance episode status beyond completed work.

## Human-mediated handoff

1. Grok or Christopher supplies the task, repository revision, relevant packet, locked decisions, and unresolved questions.
2. ChatGPT reads those sources, retrieves only necessary supporting details, and completes the requested writing stage.
3. Christopher reviews the output and relays the return packet to Grok.
4. The designated editor writes accepted changes into the existing episode and bible files, following `engine/07-repo-hygiene.md`. Record the resulting revision for the next handoff.

Choose one editor for each handoff. A draft branch is reviewable work, not accepted canon. Re-read changed source files before promotion.

## Incoming packet fields

- Task and episode path:
- Base branch and commit:
- Stage / requested deliverable:
- Source paths and necessary excerpts:
- Locked decisions:
- Proposed decisions, explicitly labeled:
- Season crumbs allowed this episode (maximum two):
- Speakers' voice excerpts and relationship state:
- Case facts, clue order, solution, and who knows what:
- Audio requirements, runtime target, narration choice:
- Remaining questions that affect this task:
- Editor responsible for accepted changes:

## Return packet fields

- Base revision and sources actually read:
- Completed deliverable / draft path:
- Checks performed and unresolved failures:
- New facts proposed, with scene references:
- Proposed continuity delta and crumb usage:
- Exact canonical paths needing accepted changes:
- Decisions needed from Christopher:
- Next task:

## Script delivery convention (proposed)

Use the existing `03-script.md` as the assembled episode destination; work-in-progress packets stay in `packets/`.

Each scene has a stable ID, location, time, and speakers. Put cues on separate lines labeled SFX, AMBIENCE, MUSIC, or SILENCE; specify start, change, and end when needed. Label spoken narration separately from production directions. Keep TTS/vendor syntax out until the production system is selected.

Across act boundaries, preserve location, injuries, possessions, relationship state, character knowledge, and unresolved clues. The assembled episode must contain every scene without placeholder summaries.

Apply the existing anti-slop and voice checks. Verify that clues are audible, the solution follows evidence, the midpoint changes the investigation, and the ending pays off the case. A model's self-check is not a passed human blind voice test.

## Intake findings — 2026-09-08

- Franchise engine is `locked: false` with unresolved show-promise, methods, and presentation fields.
- Authorial intent is already locked; reconcile overlapping engine placeholders with it instead of reopening settled taste decisions.
- Roster reports Jack and Mariko voice locks complete; read their actual voice excerpts before dialogue.
- Season compact has no season question or antagonist force yet.
- Episode 01 targets 30 minutes, is at idea stage, and explicitly awaits season compact + case brief. Do not invent the pilot mystery during setup.
- No completed pilot script was found; its script file is a placeholder.
- Process discrepancy: the scaffold engine lists a separate scene-outline stage, while the locked episode pipeline requires the lean beat-sheet → three-act process. Follow the dedicated locked pipeline for this proposal; flag the scaffold for reconciliation when the engine is finalized.
- Status labels differ between packet architecture (`outline`) and episode pipeline (`brief`). Preserve existing metadata until the editor reconciles the vocabulary.

Next useful handoff: Grok's latest decisions and intended next task. Then reconcile and finish the engine's remaining decisions, prepare the season compact and pilot brief, and proceed to beats and full script.

## Update skills
When adding people/places, follow `engine/09-update-skills.md` and list **Affected paths** in the return handoff.
