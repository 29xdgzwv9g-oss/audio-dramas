# Packet Architecture

Goal: the AI never needs the whole bible in one context window. Showrunner (or Christopher) assembles the **smallest packet** for the job.

## Layers (always this order of authority)
1. **Franchise engine** (`engine/00-franchise-engine.md`) — locked rules  
2. **Season compact** (`series/<slug>/episodes/season-XX/_season-compact.md`) — season question + crumb ledger  
3. **Episode packet** — meta + beats + active voice cards + case brief  
4. **On-demand lore** — one character / location / faction / prior-case summary pulled only if the beat needs it  

## Packet types
| Packet | Used for | Must include | Must NOT include |
| --- | --- | --- | --- |
| `elicit` | Inventing / refining engine | Questions, options, constraints | Finished fiction as fact |
| `engine` | Any draft | Locked franchise engine | Full character bios |
| `case-brief` | Outline / beats | Mystery question, stakes, toys, AOW | Season bible dump |
| `beats` | Scene outline / script | Filled STC beats + audio notes | Unused lore |
| `voices` | Dialogue | Voice cards for speakers only | Other cast sheets |
| `continuity` | End-of-ep update | What changed; crumbs spent | Speculative future |

## Front matter contract (episodes & indexes)
```yaml
next_file: "path/relative.md"
next_section: "Section Title"
status: idea|outline|beats|script|revision|locked
```
Advance `next_file` / `next_section` only after the named section is filled and revision-gated.

## ChatGPT usage
ChatGPT is a **drafting window**, not storage. Paste a packet in → get a section out → Showrunner / Cursor writes the accepted text into this repo. Do not rely on ChatGPT Projects memory for canon.
