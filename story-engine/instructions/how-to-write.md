# Your job

*The engine puts the right file names in where you see `{TRUTH}` and `{SCRIPT}`.*

You're writing one episode. Everything you need is on these pages, with one exception. When you know which part of the city you're using and who's behind the trouble, read those entries whole: `python3 story-engine/engine.py open "Neon Harbor"`, and the same with a player's name. Two or three entries at most. Don't go looking through other files.

## 1. What really happened: the truth page, first
Save it as `{TRUTH}`. Under 700 words. Listeners never see it.
- **In one sentence:** why somebody would press play.
- **What really happened,** in the order it happened, with times. Work this out before anything else. The best idea in the episode should be in here.
- **Who knows what:** a line for each person, with what they know and what they've got wrong.
- **Clues:** three to five. Each one is heard twice, and the first time it sounds like nothing. Name both scenes.
- **What it costs Jack,** and what's different at the end.
- **New rules I made up:** anything new about the debt book, the Mist or how the city works. One at most, that fits in one spoken sentence. The creator has to say yes to it.
- **The scenes:** 13 to 16 lines. Each line says where, who, who wants what, and what has turned by the end of it.

Then check the plan. Does the middle change what the case is about, or only make it harder? Is Jack ahead of the listener at least once? When it goes wrong, is it a choice he'd make again, and never carelessness? Does he keep the proof and the witness safe, or have a good reason why not? Do we hear one piece of clever work from start to finish? Could this story happen in 1948? If it could, it isn't finished. Does he win by listening, or by not leaving? Is the villain as clever in the last scene as in the first? If he wins a round, what did he notice, and could we have noticed it too? Does the time add up, on the clock and in the listener's ear? Could you follow it if you missed a line? If not, fix the plan now.

## 2. The script
Write it whole, in one go, and save it as `{SCRIPT}`.
- Start with a case, not a description. End a little early.
- One idea a line. A voice actor has to breathe. Don't spell out an accent; give people different words and rhythm.
- Give each guest a way of talking you could tell with the names covered up.
- Jack's lines are short and Mariko's roll. If you could swap them, write them again.
- One new idea at a time. Never explain two rules in one scene. When something ticks or burns, nobody makes a speech.
- What moves in the slow stories gets one plain sentence, so that a first-time listener can follow it.
- Let sounds carry the story. If we hear it, nobody describes it.
- **No silence longer than 1200,** and only a few of those. Any longer and people think their headphones have failed. For a long wait, keep something running underneath, and write it as sounds: a drip, a breath, a clock, a hum that changes.
- Show the city's machines through everyone but Jack, in passing. Three touches at the least.
- In the ending, people act and speak. Jack doesn't tell us about it.
- Cut any line where somebody says out loud what we've already understood.

**The numbers a computer will check:**
- 20 to 28 minutes, which is about 2,500 to 3,300 spoken words with 60 to 100 sound lines, not counting silences.
- Jack's narration is 22 to 34 percent of the spoken words, and under 55 percent in every third of the show.
- No block of narration over 120 words. Aim for under 70.
- Four voices at most in a scene, and six or seven speaking parts in the episode, Jack and Mariko included.
- No silence over 1200.

**The form.** Copy it exactly.

```
---
episode_id: S01E09
title: The Title
---

## SCENE 1 — A SHORT NAME
@location: Jack's office
@cast: Jack, Mariko, Lou Tanaka
@time: night

AMBIENCE: what the place sounds like, all through the scene.

SFX: one sound that happens.

NARRATION: Jack, telling us.

MARIKO (close): A line, with a note on how it's said.

SILENCE: 900
```

- `@cast` lists everyone in the scene, even if they say nothing. Only four may speak. `@time` is dawn, morning, day, dusk, night or late.
- Every scene has one AMBIENCE line, and it comes first. SILENCE is in thousandths of a second, and 1200 is the most.
- Before the colon goes the short name, in capitals: JACK, LOU, MRS. AOKI becomes AOKI.
- One blank line between lines. No bold, no notes to the reader.

## 3. Check it
Run `python3 story-engine/engine.py check S01E09` with your episode's number. Fix the script, never the rule. If you can't run programs, go through the numbers above by hand and say that you did.

## 4. Stop
Hand over the truth page and the script. Don't judge your own work: somebody who hasn't seen the plan reads it next.
