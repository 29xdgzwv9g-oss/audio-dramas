# Packet Architecture

Goal: the AI never needs the whole bible in one context window. Showrunner (or Christopher) assembles the **smallest packet** for the job.

## Layers (always this order of authority)
1. **Franchise engine** (`engine/00-franchise-engine.md`) — locked rules  
2. **Season compact** (`series/<slug>/episodes/season-XX-compact.md`, or `…/season-XX/_season-compact.md` in older layouts) — season question + crumb ledger. Prose compact is authority; `arcs/season-XX.arc.yaml` is the tooling mirror; generated season boards are not hand-edited.  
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

## Packets are assembled by the tooling
Hand-assembly was the original method and it worked, but it does not survive two hundred episodes: the
Showrunner becomes the bottleneck and the packet quietly drifts from what the stage actually needs.

`drama context <episode-id> --stage <stage>` builds the packet deterministically — engine locks and
authorial intent first, then the season compact, then the case brief and beats, then voice excerpts and
only the on-demand lore the entities in play require. `drama brief` prepends the stage prompt so the
whole thing is one paste. Both report the assembled size against a token budget.

This is the same layering as above, enforced instead of remembered. Canon is filtered by entity, never
dumped: that is what keeps the packet the same size in season nine as in season one.

## Episode state
`stage` in `episode.yaml` is the only record of where an episode stands. Every index and the production
board are generated from it by `drama index`.

The old `next_file` / `next_section` front-matter contract is **retired**. It lived in four files at
once — episode meta, season index, episodes index, and the character roster — and had already drifted:
the roster's pointer aimed at `mist-rules.md`, a world document that is not a writing target.

## ChatGPT usage
ChatGPT is a **drafting window**, not storage. `drama brief` produces the paste; accepted text is
written into the repo. Do not rely on ChatGPT Projects memory for canon.
