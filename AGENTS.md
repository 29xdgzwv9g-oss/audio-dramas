# For AI agents

This is *Rainer & Midnight*, an audio drama. Three folders: `episodes/` has the scripts, `lore/` has the people and the city, and `story-engine/` has the job.

**To write or mend an episode,** read `story-engine/README.md` and do the next step that `python3 story-engine/engine.py status` shows. Work from the one page it gives you. Never read the old scripts to catch up.

**To change the lore,** each fact lives on one page. `lore/README.md` says which. After a change, bring `story-engine/instructions/writers-page.md` into line and run `python3 story-engine/engine.py stamp`.

**Always**
- The creator decides. Write only a case that has their yes, and record a yes only when they gave it. (Episodes 1 to 3 were written before that rule, and still wait for theirs.) Only they move a slow story, change what the show is, or approve a new rule about the city.
- If two pages disagree, `lore/the-show.md` wins.
- Never explain Jack's limp, the war or the Mist, and never hint at what the seeds are for.
- Don't add folders, index files, status boards or a second copy of any fact. If something needs a home, put it on the page where a newcomer would look.
- Before you finish, run `python3 story-engine/engine.py check`. It needs nothing installed.
