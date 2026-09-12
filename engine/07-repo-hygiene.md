# Repo Hygiene (procedures)

Goal: Christopher can always find the live card in one click from the root README.

## Single source of truth
- Active series path is **only** `series/emerald-harbor/`.
- Never create a second series folder “for drafting.” Draft in `packets/`, then promote.

## When locking a character fact
Update **all** of these in the same commit:
1. The character card (`character-00N-*.md`)
2. The roster (`bible/characters/00-character-roster.md`) — name, voice_lock, status, gaps
3. Root `README.md` link text if the filename/display name changed
4. A dated note under `packets/YYYY-MM-DD-*.md` (one screen of what locked)

## When locking world/tone
Same commit:
1. The owning file (`city-snapshot`, `mist-rules`, `engine/05-authorial-intent`, etc.)
2. `bible/00-bible-index.md` checkboxes if a section moved from empty → draft/locked
3. Packet note

## Naming
- Cards: `character-001-jack-rainer.md`, `character-002-mariko.md`
- Do not leave `TBD` rows on the roster for locked leads

## ChatGPT
- Paste prompts live in `packets/chatgpt-*.md`
- Never point ChatGPT at retired paths or old VTuber bibles

## Multiple series (future)
- Folder shape allows `series/<other-slug>/` later.
- **Do not** build a generic multi-world CMS now.
- Emerald Harbor gets the customization. A second series only after this one has locked engine + working episode pipeline in practice.
- In-world streaming personas / “normal guy from the Harbor” appearances are **performance skins**, not new series folders — park until radio canon is stable.

Detailed “when X changes, touch Y” lists: `engine/09-update-skills.md`.
