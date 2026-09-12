# Update Skills (what to touch when X changes)

Checklist for ChatGPT proposals and Showrunner promotion. Same-commit hygiene still applies (`engine/07-repo-hygiene.md`).

## New series regular (full sheet)
Update / create:
1. `series/emerald-harbor/bible/characters/character-00N-<slug>.md` (from `templates/character-sheet.md`)
2. `series/emerald-harbor/bible/characters/00-character-roster.md` (row + link)
3. `series/emerald-harbor/bible/districts/00-residents-index.md` (home / frequent haunts if known)
4. If they have a home base place: district card and/or location card (create district card only if missing)
5. Root `README.md` only if a primary lead link should appear
6. Dated `packets/YYYY-MM-DD-*.md` note

## New guest (thin)
1. Guest card under `characters/guests/` or episode packet (prefer episode packet until they recur twice)
2. Roster: optional “Guests this season” footnote — not a full row until recurring
3. Residents index only if they are geographically sticky

## Character moves home / changes haunt
1. Character card Continuity + Relationships
2. `districts/00-residents-index.md`
3. Relevant district card “Cases/people” notes
4. Continuity delta if mid-season

## New district
1. `templates/district-card.md` → `bible/districts/district-<slug>.md`
2. `bible/districts/00-district-index.md`
3. Stub row on residents index
4. One-line hook on `worldbuilding-worksheet.md` district list (optional)

## New location (bar, pier, office…)
1. Location card from template
2. `bible/locations/00-location-index.md`
3. Parent district card “places inside” table
4. Residents index if someone lives/works there permanently

## New faction
1. Faction stub/sheet
2. `bible/factions/00-faction-index.md`
3. World worksheet faction list one-liner
4. Residents/district links if they own turf

## New case / episode advance
1. Case file (if briefing)
2. Episode folder files per pipeline
3. `episodes/_episodes-index.md` + season index `next_file` / status
4. Case index row
5. Continuity delta at lock
6. Residents/district/location only if the case **locks** geography

## Wound / need / lie / agenda lock
1. Character card Core fields + frontmatter flags
2. Roster W/N/L column
3. Packet lock note
4. Do **not** invent matching fields for other leads “for symmetry”

## Map (v1 — markdown, not cartography)
We do **not** need a drawn city map yet.
`districts/00-residents-index.md` is the v1 “map”: who lives where, who frequents where.
A visual map is a later production asset fed from that index.

## ChatGPT deliverable rule
When proposing new people/places, end the handoff with an **Affected paths** list matching this file. Missing roster/residents updates = incomplete deliverable.
