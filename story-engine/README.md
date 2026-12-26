# How to make an episode

Any AI agent can do it. There's nothing to install, and nothing to pay for beyond the AI you already use.

## For the person in charge

1. **Pick a case** from the [season one plan](season-notes/season-01-plan.md). There's one line for each.
2. **Start a new chat to write it,** with an AI agent that can open this repository. Paste this:

   > Read AGENTS.md. I say yes to the case for S01E05, so record that in the season plan. Then do steps 1 and 2, and stop.

3. **Start another new chat for the cold read.** Use one with memory switched off, or a different AI, so that it doesn't know the show. Paste this:

   > Run `python3 story-engine/engine.py listen S01E05`, and read only the page it makes. Do step 3 in story-engine/README.md, and stop.

4. **Start a third to mend it.** Paste this:

   > Read AGENTS.md. Do step 4 for S01E05, and stop.

5. **Read the script,** and say one word: keep, fine or drop. About one in ten should be a keep. Tell that last chat your word, and ask it to do step 6.

A new chat for each part is what keeps it cheap.

## For the AI

Each step has one page to work from. Do one step in one session.

| Step | Run this from the top folder | Work from | Save it in |
| --- | --- | --- | --- |
| 1. Write | `python3 story-engine/engine.py packet S01E05` | the page it makes | the two files the page names: the truth page (what really happened), then the script |
| 2. Check | `python3 story-engine/engine.py check S01E05` | what it prints | the same script, mended |
| 3. Cold read, in a session that knows nothing | `python3 story-engine/engine.py listen S01E05` | the page it makes | the end of the truth page, under the heading `## Cold read` |
| 4. Mend | step 2 again, afterward | the script and the truth page | small changes to the script |
| 5. The creator reads it | | | their word |
| 6. Remember | | [remember](instructions/remember.md) | a few lines in the season's `so-far` page, `lore/other-people.md`, and the list in `episodes/README.md` |

- **A yes** is written as `ok: yes` on the case's line in the season plan.
- **In step 4,** compare the cold read with the truth page. If the reader missed who did it, or knew before the middle, mend the clues. Mend holes in the logic before anything else, cut the lines the reader quoted, and leave alone what worked.
- **An episode is finished** when the creator has read it. Then its note says `status: approved, keep` (or fine, or drop). Until then it says `status: waiting for the creator`.
- **At the end of a season,** run `python3 story-engine/engine.py fold 1` and do what it says. Then swap the scenes in `SAMPLES`, at the top of `engine.py`, for some from episodes marked keep.
- **To look somebody up,** or a part of the city, run `python3 story-engine/engine.py open "Officer Daniel Price"`. It prints that one entry whole.
- **To plan a season,** run `python3 story-engine/engine.py season 2`. It's the only job that sees every old case.

## What's in here

- **[instructions](instructions):** the pages an AI works from. [The show in short](instructions/writers-page.md), [how to write](instructions/how-to-write.md), [the cold read](instructions/cold-read.md), [remember](instructions/remember.md), [plan a season](instructions/plan-a-season.md), and [the beats](instructions/the-beats.md)
- **[season-notes](season-notes)** *(spoilers):* the show's memory. [The plan](season-notes/season-01-plan.md), [what's happened so far](season-notes/season-01-so-far.md), [the slow stories](season-notes/slow-stories.md), and [the long plan](season-notes/long-plan.md)
- **[engine.py](engine.py):** one small program. It collects, counts and checks, and it never judges a story
- **[why it works this way](why-it-works.md)**
