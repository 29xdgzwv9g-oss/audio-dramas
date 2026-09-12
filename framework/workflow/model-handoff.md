# Model handoff (durable)

**Problem this solves:** writers (ChatGPT, Cursor, Gemini) must not browse the whole repo, and Showrunner must not re-summarize the bible for every job.

**Source of truth:** GitHub `audio-dramas` markdown/YAML. Chats are not storage.

## The rule

1. **Never** “read the repo” as a browsing task.
2. **Always** feed a **stage brief** assembled by tooling:
   ```bash
   drama brief S01E01 --stage scenes --out series/emerald-harbor/episodes/S01E01/packets/brief-scenes.md
   ```
   Stages: `premise` | `beats` | `scenes` | `draft` (needs `--scene N`) | `voice` | `continuity`
3. Paste **that one file** (or attach only that file) into the drafting chat.
4. Accepted output is saved back into the episode folder. The chat dies; the repo lives.

`drama context` is the same pack without the stage prompt. Prefer `drama brief`.

## What the brief already includes (by design)

| Stage | Episode artifacts | Cast | World |
| --- | --- | --- | --- |
| premise / beats | prior stage text | YAML cards (compressed) | foundation, intent, key bible docs |
| scenes | beats + voice excerpts | YAML cards | locations for the episode |
| draft (per scene) | scene card + prior scene | **full YAML** speech blocks | that scene’s location + script grammar |
| voice / continuity | script + checks | as coded | as coded |

A file’s existence in the bible does **not** mean the model saw it. If a prose-only rule must reach writers, it belongs in structured YAML notes **or** an explicit `context.py` include — not in another manual paste from Showrunner.

## Full character sheets vs packets

- **Prose sheets** (`bible/characters/character-00N-*.md`) are the rich SoT for humans and for Voice Lock examples.
- **YAML cards** (`char-00N-*.yaml`) are what the pack builder injects today.
- **Episode voice excerpts** (`episodes/.../15-voice-excerpts.md`) are the thin weekly voice feed.

If a drafting model keeps homogenizing Jack/Mariko, fix the **pack** (enrich draft-stage voice pull from prose Voice Lock) — do not attach the entire bible to ChatGPT.

## ChatGPT Project setup (standing pins — small)

Pin **once** in the Project (standing memory), not the whole repo:

1. This file: `framework/workflow/model-handoff.md`
2. `series/emerald-harbor/AI-ROUTING.md` (where things live)
3. Optional standing voice: `bible/characters/character-001-jack-rainer.md` + `character-002-mariko.md` **only if** dialogue quality needs them every chat (~13k each; costly)
4. Optional tone: `bible/02-tone-style.md`

**Per job:** attach/paste **only** the generated `packets/brief-<stage>.md` for that job. Rotate briefs; do not accumulate every episode into the Project.

## Cursor / Claude with repo access

Same rule: run `drama brief`, then write. Do not wander `bible/` unless fixing the pack builder. Validate with `drama validate`, advance with `drama stage`.

## Bake-off / experiment packets

Lean files under `episodes/S01E01/packets/chatgpt-*.md` are **fair-comparison experiments**, not the production handoff path. Production path is always `drama brief`.

## When Showrunner may still hand-hold

Only when: a new stage type has no prompt yet; the pack is missing a locked rule (then fix tooling); or the creator asks for a one-shot experiment packet. Default answer to “summarize the world for ChatGPT” is: **generate the brief**.
