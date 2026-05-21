# Audio Dramas

Classic pulp radio-style audio dramas inspired by *The Shadow*, structured with Save the Cat Writes for TV for strong case-of-the-week storytelling.

## Getting Started
1. Use `series/neo-noir-anime/` as the starter series folder (or copy it to a new series name).
2. Fill in the series bible first (`bible/00-bible-index.md`).
3. Use `episodes/_episodes-index.md` to find the `next_file` and `next_section` to write.

## AI-Friendly Workflow
Episode and index files include front matter fields:
- `next_file`: the file the AI should write next.
- `next_section`: the section title to continue.

Update both the episode meta file and the index whenever you advance.

## Folder Structure

- `series/` - Main series folders
  - `neo-noir-anime/` - Starter series (rename or copy)
    - `bible/` - Series bible, worldbuilding, character sheets
    - `episodes/` - Seasons and episodes with AI pointers
      - `season-01/episode-01/`
        - `00-episode-meta.md`
        - `01-outline.md`
        - `02-beat-sheet.md`
        - `03-script.md`
        - `04-notes.md`
- `templates/` - Reusable templates and format guides

Start creating your first series!
