# Rainer & Midnight: AI routing map

Where to go. Do not invent a second knowledge base.

## Open first
| Need | Path |
| --- | --- |
| What stage is live | `WORKING-STATE.md` |
| How the show runs for decades | `framework/long-run.md` |
| Which rung each slow story is on | `bible/long-clocks.md` |
| Where it's all going | `arcs/long-arcs.md` |
| How to feed any model | `framework/workflow/model-handoff.md` |
| Pipeline stages / prompts | `prompts/README.md` |
| Bible vs packets | `framework/workflow/bible-and-packets.md` |

## World / canon
| Need | Path |
| --- | --- |
| Series foundation | `bible/series-foundation.md` |
| Tone (house voice) | `bible/02-tone-style.md` |
| Authorial intent | `bible/authorial-intent.md` |
| City snapshot | `bible/city-snapshot.md` |
| Mist rules | `bible/mist-rules.md` |
| The debt book | `bible/debt-book.md` |
| Locations (YAML sound beds) | `bible/locations/` |
| Season arc | `arcs/` (season compact / arc yaml) |

## Characters
| Need | Path |
| --- | --- |
| Jack — full prose sheet | `bible/characters/character-001-jack-rainer.md` |
| Mariko — full prose sheet | `bible/characters/character-002-mariko.md` |
| Tooling cards (YAML) | `bible/characters/char-001-jack-rainer.yaml`, `char-002-mariko.yaml` |
| Episode guests (thin) | `bible/characters/guests/` |
| Roster index | `bible/characters/00-character-roster.md` |

Full prose sheets = human SoT + deep voice. Weekly drafting models should get **`drama brief`** (YAML + `15-voice-excerpts.md`), not a dump of every sheet, unless the Project pins Jack/Mariko standing.

## Current episode (S01E01 Find Midnight)
| Need | Path |
| --- | --- |
| Premise (revised, awaiting approval) | `episodes/S01E01/10-premise.md` |
| Beats (revised, awaiting approval) | `episodes/S01E01/20-beats.md` |
| Voice excerpts | `episodes/S01E01/15-voice-excerpts.md` |
| Episode mirror | `episodes/S01E01/episode.yaml` |
| Generated briefs / bake-offs | `episodes/S01E01/packets/` |

Generate a job brief:
```bash
drama brief S01E01 --stage scenes --out series/emerald-harbor/episodes/S01E01/packets/brief-scenes.md
```

## Out of bounds for writers
- `development/parked/` (Singer’s Consent) — do not restore into live draft
- Dual-editing `noir-procedural` archive
- Inventing Katsura, Mariko getting her page in S1, explaining the seeds or the sister in ep01, Mist-as-solver, recurring police captain in this pilot
