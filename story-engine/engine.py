#!/usr/bin/env python3
"""The Rainer & Midnight story engine. Plain Python, nothing to install.
Run it from the top folder:

  python3 story-engine/engine.py status              where every episode stands, and what's next
  python3 story-engine/engine.py packet S01E05       everything a fresh writer needs, as one page
  python3 story-engine/engine.py check S01E05        counts, lengths, repeats, forbidden words
  python3 story-engine/engine.py listen S01E05       the page for the cold reader: the script and nothing else
  python3 story-engine/engine.py voices S01E05       every spoken line as a table, for recording
  python3 story-engine/engine.py season 2            everything needed to plan a season's cases
  python3 story-engine/engine.py fold 1              the job of squeezing a finished season into one short note
  python3 story-engine/engine.py find "Lou Tanaka"   every note that ever mentioned somebody
  python3 story-engine/engine.py open "The Stacks"   one entry from the lore, whole: a player, a person or a part of the city
  python3 story-engine/engine.py stamp               say that the writer's page matches the lore again

Code counts and collects. It never judges whether a story is good.
"""
import csv
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
HOW, NOTES, OUT = HERE / "instructions", HERE / "season-notes", HERE / "out"
EPISODES, LORE = TOP / "episodes", TOP / "lore"

# The writer's page is made from these. When one changes, `check` says so.
SOURCES = ["the-show", "jack-rainer", "mariko", "the-city", "places", "major-players", "the-mist", "the-debt-book"]

# Scenes a new writer reads to learn the sound. Swap in scenes the creator marks "keep".
SAMPLES = ["S01E04/5", "S01E02/6", "S01E04/12"]

MINUTES = (20, 28)
NARRATION = (0.22, 0.34)
NARRATION_PER_THIRD = 0.55
BLOCK_WORDS = 120
VOICES_PER_SCENE, VOICES_PER_EPISODE = 4, 6
ECHO_WORDS = 7                 # shorter runs repeat by chance
WORDS_PER_MINUTE = {"NARRATION": 150, "INTERIOR": 140}   # everyone else: 135
SECONDS_PER_SOUND = 2
LONGEST_SILENCE = 1200          # the creator, December 24. Longer sounds like a broken headphone
BEFORE_THE_LIMIT = {"S01E02", "S01E03", "S01E04"}   # written first. Take each one out when it's rewritten
PACKET_LIMIT = 14000           # rough tokens
RECENT_PEOPLE = 25
SEASONS_KEPT_SHORT = 3         # older ones live in long-ago.md
TIMES = {"dawn", "morning", "day", "dusk", "night", "late"}
SOUNDS = {"SFX", "MUSIC", "AMBIENCE", "SILENCE"}

# (pattern, why, last season it's forbidden in; None means always)
FORBIDDEN = [
    (r"\b(the|a|that) war\b|\bwar wound\b|\bWorld War\b", "the war is never mentioned as an answer or a clue", None),
    (r"\bKatsura\b", "her family name is sealed", 2),
    (r"\bmy page\b", "Mariko never says 'my page' (fine if somebody else means their own)", 1),
    (r"\bmy sister\b", "nobody hears about Mariko's sister yet (fine for somebody else's)", 1),
    (r"\bUnited States\b|\bAmerica(n)?\b|\bJapan(ese)?\b|\bSeattle\b|\bTokyo\b", "the nation is never named", None),
    (r"\bthe mist is\b|\borigin of the mist\b", "nobody explains the Mist", None),
]
WORN_OUT = ["in a world where", "little did", "rain-slick", "dame walked in", "forever dusk", "navigate the complexities", "couldn't help but",
            "a testament to", "in that moment", "the air was thick", "a symphony of", "a stark reminder",
            "it was then that", "the silence stretched", "a breath I didn't know", "sent shivers"]
TOO_MODERN = ["okay", "guys", "awesome", "toxic", "boundaries", "trauma", "processing", "problematic",
              "unpack", "gaslighting", "narrative", "optics", "circle back", "reach out", "safe space",
              "self-care", "vibe", "literally", "honestly", "no worries", "my bad", "closure", "valid", "touch base", "for real",
              "traumatized", "not a great look", "we don't do that here", "it's complicated", "energy",
              "I don't owe you an explanation"]


# ---------------------------------------------------------------- reading

def read(path):
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def tokens(text):
    return len(text) // 4      # a rough rule: four letters to a token


def season_of(ep):
    return int(ep[1:3])


def script_path(ep):
    """episodes/season-01/05-the-thief-who-put-it-back.md, whether or not it's been written yet."""
    folder = EPISODES / f"season-{ep[1:3]}"
    if there := sorted(folder.glob(f"{ep[4:6]}-*.md")):
        return there[0]
    title = cases().get(ep, {}).get("title", "untitled")
    return folder / f"{ep[4:6]}-{re.sub(r'[^a-z0-9]+', '-', title.lower().replace(chr(39), '')).strip('-')}.md"


def truth_path(ep):
    return script_path(ep).parent / "what-really-happened" / script_path(ep).name


def lore_mark():
    return hashlib.sha256("".join(read(LORE / f"{s}.md") for s in SOURCES).encode()).hexdigest()[:10]


def entries(page):
    """{'Lou Tanaka': 'the first line about them'}, in the order the lore page lists them."""
    return {m[1].strip(): re.sub(r"\[(.+?)\]\(.+?\)", r"\1", m[2]).replace("\u25c6", "").strip()
            for m in re.finditer(r"^### (.+)\n+(.+)", read(LORE / f"{page}.md"), re.M)}


def as_list(page):
    return "\n".join(f"- **{who}:** {line}" for who, line in entries(page).items())


def writers_page():
    return re.sub(r"\n<!-- lore: .*?-->", "", read(HOW / "writers-page.md"))


def cases():
    """{'S01E05': {'title':…, 'shape':…, 'case':…, 'moves':…, 'ok':bool, 'line':…}}"""
    found = {}
    plans = "\n".join(read(p) for p in sorted(NOTES.glob("season-??-plan.md")))
    for line in plans.splitlines():
        m = re.match(r"- (S\d\dE\d\d) \| (.+)", line)
        if m:
            parts = [p.strip() for p in m[2].split("|")]
            extra = dict(p.split(":", 1) for p in parts[3:] if ":" in p)
            found[m[1]] = {"title": parts[0], "shape": parts[1], "case": parts[2], "line": line[2:],
                           "moves": extra.get("moves", "nothing").strip(),
                           "ok": extra.get("ok", "no").strip().lower().startswith("yes")}
    return found


def cards(season):
    """The short memory of each finished episode, newest last."""
    text = read(NOTES / f"season-{season:02d}-so-far.md")
    return {m[1]: m[0].strip() for m in re.finditer(r"^## (S\d\dE\d\d).*?(?=^## |\Z)", text, re.M | re.S)}


def parse(ep):
    """The script as a list of scenes, and a list of things wrong with its form."""
    text = read(script_path(ep))
    scenes, wrong, line = [], [], None
    if not text:
        return [], [f"there's no script at {script_path(ep).relative_to(TOP)}"]
    head = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not head or f"episode_id: {ep}" not in head[1]:
        wrong.append(f"the top of the script should say episode_id: {ep}")
    for raw in text[head.end() if head else 0:].splitlines():
        s = raw.strip()
        if not s:
            line = None
        elif m := re.match(r"## SCENE (\d+)\s*[—–-]\s*(.+)", s):
            scenes.append({"n": int(m[1]), "name": m[2], "cast": [], "lines": [], "location": "", "time": ""})
            if int(m[1]) != len(scenes):
                wrong.append(f"scene {m[1]} should be scene {len(scenes)}")
        elif not scenes:
            wrong.append(f"text before the first scene: {s[:50]}")
        elif s.startswith("@"):
            key, _, value = s[1:].partition(":")
            scenes[-1][key] = [v.strip() for v in value.split(",")] if key == "cast" else value.strip()
        elif s.startswith("^"):
            if line:
                line["note"] = (line["note"] + " " + s.split(":", 1)[-1].strip()).strip()
        elif m := re.match(r"([A-Z][A-Z .'\-]*?)(?: \((.*?)\))?: (.*)", s):
            line = {"who": m[1], "note": m[2] or "", "text": m[3], "scene": len(scenes)}
            scenes[-1]["lines"].append(line)
        elif line:
            line["text"] += " " + s
        else:
            wrong.append(f"scene {len(scenes)}: I can't read this line: {s[:60]}")
    return scenes, wrong


def spoken(scenes):
    return [l for sc in scenes for l in sc["lines"] if l["who"] not in SOUNDS]


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower().replace("\u2019", "'"))


def runs(scenes):
    return {" ".join(w[i:i + ECHO_WORDS]) for l in spoken(scenes)
            for w in [words(l["text"])] for i in range(len(w) - ECHO_WORDS + 1)}


def likenesses(scenes):
    """'like a cat', 'as if I owed you money': the pictures a script has used up."""
    found = []
    for l in spoken(scenes):
        found += re.findall(r"\b(?:like (?:a|an|the|it was|he was|she was|somebody|someone|you'd|two|three)|as if) [^.,;:?!]{3,45}",
                            l["text"])
        found += re.findall(r"\b(?:as (?:\w+) as|like (?:trying|being|having) [\w ]{3,20}) (?:a|an|the) [a-z]+", l["text"])
    return found


def written():
    return sorted(f"S{p.parent.name[7:9]}E{p.name[:2]}" for p in EPISODES.glob("season-??/[0-9][0-9]-*.md"))


# ---------------------------------------------------------------- the packet

def nearest_cases(ep, count=4):
    """Old cases that share the most telling words with this one."""
    all_cases = cases()
    dull = set("a an the and or of to in on at is it he she his her him who for has have by from with somebody "
               "jack mariko wants when they are be that this was never be up out one nobody".split())
    mine = set(words(all_cases[ep]["case"] + " " + all_cases[ep]["title"])) - dull
    scored = []
    for other, c in all_cases.items():
        if other < ep:
            shared = mine & (set(words(c["case"] + " " + c["title"])) - dull)
            scored.append((len(shared), other, c))
    return [f"- {o} {c['title']}: {c['case']}" for n, o, c in sorted(scored, key=lambda x: (-x[0], x[1])) if n][:count]


def people_for(case):
    everyone = entries("other-people")
    text = (case["line"] + case["moves"]).lower()
    is_named = lambda who: any(w.lower() in text for w in who.split() if len(w) > 2 and w not in ("The", "Mister", "Mrs."))
    named = [who for who in everyone if is_named(who)]
    recent = [who for who in everyone if who not in named][-RECENT_PEOPLE:]
    return "\n".join(f"- **{who}:** {everyone[who]}" for who in named + recent)


def sample_scenes():
    out = []
    for ref in SAMPLES:
        ep, n = ref.split("/")
        text = read(script_path(ep))
        m = re.search(rf"^## SCENE {n} .*?(?=^## SCENE |\Z)", text, re.M | re.S)
        if m:
            out.append(re.sub(r"^@.*\n", "", m[0], flags=re.M).strip().replace("## SCENE", "### From scene"))
    return "\n\n".join(out)


def memory_sections(ep):
    """Whole notes for this season, short notes for the last few, one page for everything older."""
    season, out = season_of(ep), []
    if old := read(NOTES / "long-ago.md"):
        out.append(("Long ago", old))
    for s in range(max(1, season - SEASONS_KEPT_SHORT), season):
        short = read(NOTES / f"season-{s:02d}-short.md")
        out.append((f"Season {s}, in short", short or "\n\n".join(cards(s).values())))
        if not short:
            print(f"  note: season {s} hasn't been squeezed yet. Run: python3 story-engine/engine.py fold {s}")
    now = "\n\n".join(c for e, c in cards(season).items() if e < ep)
    if now:
        out.append(("This season so far", "The creator hasn't approved the ones marked waiting. Don't contradict them.\n\n" + now))
    return out


def packet(ep):
    all_cases = cases()
    if ep not in all_cases:
        sys.exit(f"{ep} isn't in a season plan. A case goes there first, in story-engine/season-notes.")
    case = all_cases[ep]
    earlier = [e for e in written() if e < ep]
    used = [x for e in earlier[-6:] for x in likenesses(parse(e)[0])]
    order = sorted(all_cases)
    after = order[order.index(ep) + 1:][:1]
    job = f"**{ep}: {case['title']}**\n\nThe kind of case: {case['shape']}\n\nThe case: {case['case']}\n\nWhat moves in the slow stories: {case['moves']}"
    if not case["ok"]:
        job += "\n\n**The creator hasn't said yes to this case. Write it only if they asked for a draft or a test.**"
    if after:
        job += f"\n\nNext week, so don't use it now: {all_cases[after[0]]['title']}. {all_cases[after[0]]['case']}"
    if near := nearest_cases(ep):
        job += "\n\nThe nearest cases we've done. Be different from them:\n" + "\n".join(near)
    how = re.sub(r"^# .*\n+\*.*\*\n", "", read(HOW / "how-to-write.md")).replace("S01E09", ep)
    how = how.replace("{TRUTH}", str(truth_path(ep).relative_to(TOP))).replace("{SCRIPT}", str(script_path(ep).relative_to(TOP)))
    sections = [("Your job", how),
                ("Your episode", job),
                ("The show", re.sub(r"^# .*\n+.*\n", "", writers_page())),
                ("Parts of the city", "Pick two or three places, and one room we've never heard. `open` gives you a part's sounds and rooms.\n\n" + as_list("places")),
                ("The major players", "One at most, or two who can't stand each other. Most weeks, none: the trouble's just a person.\n\n" + as_list("major-players")),
                ("The slow stories", re.sub(r"^# .*\n", "", read(NOTES / "slow-stories.md")))]
    sections += memory_sections(ep)
    sections += [("People who could come back", "Use one or two at most, or none.\n" + people_for(case))]
    if used:
        sections.append(("Pictures already used", "Don't use these again: " + "; ".join(dict.fromkeys(used)) + "."))
    sections.append(("How it sounds", "Three scenes from earlier episodes. Learn the rhythm. Don't borrow the lines.\n\n" + sample_scenes()))
    page = f"# Writer's packet: {ep}\n\n" + "\n\n---\n\n".join(f"# {n}\n\n{b.strip()}" for n, b in sections)
    path = save(ep, "packet.md", page)
    for name, body in sections:
        print(f"  {tokens(body):>6}  {name}")
    total = tokens(page)
    print(f"  {total:>6}  tokens in all, roughly{'  TOO BIG: fold a season or shorten a note' if total > PACKET_LIMIT else ''}\nSaved to {path}")


def save(ep, name, text):
    folder = OUT / ep
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text + "\n", encoding="utf-8")
    return (folder / name).relative_to(TOP)


# ---------------------------------------------------------------- the check

def check(ep, quiet=False):
    """FIX has to change before the episode can go on. LOOK is for a person or an AI to weigh."""
    scenes, fix = parse(ep)
    look = []
    talk = spoken(scenes)
    if not talk:
        print("\n".join("FIX   " + f for f in fix))
        return False
    count = lambda ls: sum(len(words(l["text"])) for l in ls)
    narration = [l for l in talk if l["who"] in ("NARRATION", "INTERIOR")]

    seconds = sum(len(words(l["text"])) / WORDS_PER_MINUTE.get(l["who"], 135) * 60 for l in talk)
    for sc in scenes:
        for l in sc["lines"]:
            if l["who"] == "SILENCE":
                length = int(re.sub(r"\D", "", l["text"]) or 0)
                seconds += length / 1000
                if length > LONGEST_SILENCE:
                    (look if ep in BEFORE_THE_LIMIT else fix).append(
                        f"scene {sc['n']} has a silence of {length}; {LONGEST_SILENCE} is the most, so keep a sound running instead")
            elif l["who"] in SOUNDS:
                seconds += SECONDS_PER_SOUND
    minutes = seconds / 60
    if not MINUTES[0] <= minutes <= MINUTES[1]:
        fix.append(f"it runs about {minutes:.1f} minutes; aim for {MINUTES[0]} to {MINUTES[1]}")

    share = count(narration) / count(talk)
    if not NARRATION[0] <= share <= NARRATION[1]:
        fix.append(f"narration is {share:.0%} of the words; keep it between {NARRATION[0]:.0%} and {NARRATION[1]:.0%}")
    thirds, total, so_far = [[0, 0], [0, 0], [0, 0]], count(talk), 0
    for l in talk:
        n = len(words(l["text"]))
        t = thirds[min(2, so_far * 3 // total)]
        t[0] += n
        t[1] += n if l in narration else 0
        so_far += n
    for i, (n, nar) in enumerate(thirds):
        if n and nar / n > NARRATION_PER_THIRD:
            fix.append(f"the {('first', 'second', 'last')[i]} third is {nar / n:.0%} narration; play more of it as a scene")

    # The new form uses plain names; the first four scripts use ids like guest-mrs-aoki.
    in_cast = lambda who, cast: any(set(words(who)) <= set(words(c.replace("-", " "))) for c in cast)
    if not 12 <= len(scenes) <= 18:
        fix.append(f"it has {len(scenes)} scenes; 12 to 18 works")
    for sc in scenes:
        where = f"scene {sc['n']}"
        who = {l["who"] for l in sc["lines"] if l["who"] not in SOUNDS}
        voices = {"JACK" if w in ("NARRATION", "INTERIOR") else w for w in who}
        if len(voices) > VOICES_PER_SCENE:
            fix.append(f"{where} has {len(voices)} voices; {VOICES_PER_SCENE} is the most an ear can follow")
        if not sc["lines"] or sc["lines"][0]["who"] != "AMBIENCE":
            fix.append(f"{where} should start with an AMBIENCE line")
        if sc["time"] not in TIMES:
            fix.append(f"{where} needs a @time from: {', '.join(sorted(TIMES))}")
        if not sc["location"]:
            fix.append(f"{where} needs a @location")
        if not in_cast("JACK", sc["cast"]):
            fix.append(f"{where} doesn't have Jack in its @cast; we never leave him")
        for w in voices:
            if not in_cast(w, sc["cast"]):
                fix.append(f"{where}: {w} speaks but isn't in @cast")
        for l in sc["lines"]:
            if l["who"] in ("NARRATION", "INTERIOR") and len(words(l["text"])) > BLOCK_WORDS and sc["n"] != 11:
                fix.append(f"{where} has a block of narration {len(words(l['text']))} words long; {BLOCK_WORDS} is the most")
    parts = {"JACK" if l["who"] in ("NARRATION", "INTERIOR") else l["who"] for l in talk}
    if len(parts) > VOICES_PER_EPISODE:
        look.append(f"{len(parts)} speaking parts ({', '.join(sorted(parts))}); {VOICES_PER_EPISODE} is the plan")

    for l in talk:
        where, text = f"scene {l['scene']}", l["text"]
        for pattern, why, until in FORBIDDEN:
            if (until is None or season_of(ep) <= until) and (m := re.search(pattern, text, re.I)):
                look.append(f"{where}: \"{m[0]}\": {why}")
        for phrase in WORN_OUT:
            if phrase in text.lower():
                fix.append(f"{where}: \"{phrase}\" is worn out")
        for phrase in TOO_MODERN:
            if re.search(rf"\b{re.escape(phrase)}\b", text, re.I):
                look.append(f"{where}: \"{phrase}\" sounds too modern")

    mine, my_pictures = runs(scenes), {tuple(words(x)[:4]): x for x in likenesses(scenes)}
    for other in written():
        if other < ep:
            theirs = parse(other)[0]
            hits = sorted(mine & runs(theirs))
            if hits:
                look.append(f"says something {other} already said: \"{hits[0]}\"" + (f" and {len(hits) - 1} more" if len(hits) > 1 else ""))
            for x in likenesses(theirs):
                if tuple(words(x)[:4]) in my_pictures:
                    look.append(f"\"{x}\" is a picture {other} already used")

    thousand = count(talk) / 1000
    pictures = len(likenesses(scenes)) / thousand
    turns = sum(len(re.findall(r"\b(?:isn't|wasn't|not|aren't) [^.?!]{2,40}[.,;] (?:it's|it was|he's|she's|they're|that's|just)\b", l["text"], re.I)) for l in talk) / thousand
    if pictures > 5:
        look.append(f"{pictures:.0f} comparisons for every thousand words; that's a lot. Cut the weaker half")
    if turns > 3:
        look.append(f"'it isn't this, it's that' turns up {turns:.0f} times in a thousand words. It's a machine's habit")
    if not truth_path(ep).exists():
        fix.append("there's no truth page; what really happened gets written first")
    known = read(LORE / "other-people.md").lower() + read(LORE / "major-players.md").lower() + read(HOW / "writers-page.md").lower()
    new = sorted({c for sc in scenes for c in sc["cast"] if words(c.replace("-", " "))[-1] not in known})
    if new:
        look.append("new people, to add to lore/other-people.md when the episode's finished: " + ", ".join(new))

    if not quiet:
        print(f"{ep}: {minutes:.1f} minutes, {count(talk)} spoken words, {len(scenes)} scenes, "
              f"{share:.0%} narration, {len(parts)} speaking parts, {pictures:.1f} comparisons per thousand words")
        for f in fix:
            print("FIX  ", f)
        for l in look:
            print("LOOK ", l)
        print("Nothing to fix." if not fix else f"{len(fix)} to fix.", "This says nothing about whether it's good.")
    return not fix


# ---------------------------------------------------------------- the rest

def listen(ep):
    """Strip out everything a listener couldn't know."""
    scenes, _ = parse(ep)
    out = [read(HOW / "cold-read.md"), "---", f"# The script: {cases().get(ep, {}).get('title', ep)}"]
    for sc in scenes:
        out.append(f"## Scene {sc['n']}")
        out += [f"{l['who']}{' (' + l['note'] + ')' if l['note'] else ''}: {l['text']}" for l in sc["lines"]]
    print("Saved to", save(ep, "for-the-cold-reader.md", "\n\n".join(out)))


def voices(ep):
    scenes, _ = parse(ep)
    folder = OUT / ep
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "voices.csv", "w", newline="", encoding="utf-8") as f:
        table = csv.writer(f)
        table.writerow(["line", "scene", "who", "how", "text"])
        i = 0
        for l in spoken(scenes):
            i += 1
            table.writerow([f"{ep}-{i:03d}", l["scene"], "JACK" if l["who"] in ("NARRATION", "INTERIOR") else l["who"], l["note"], l["text"]])
    print(f"{i} lines saved to {(folder / 'voices.csv').relative_to(TOP)}")


def plan(season):
    """The only job that sees every old case, because it's the one that could repeat them."""
    old = "\n".join(f"- {e} {c['title']} ({c['shape']}): {c['case']}" for e, c in cases().items() if season_of(e) < season)
    page = "\n\n---\n\n".join([read(HOW / "plan-a-season.md"), writers_page(), "# Parts of the city\n\n" + as_list("places"),
                              "# The major players\n\n" + as_list("major-players"), read(NOTES / "slow-stories.md"),
                              read(NOTES / "long-plan.md")] + [f"# {n}\n\n{b}" for n, b in memory_sections(f"S{season:02d}E01")]
                             + ["# Every case so far\n\n" + old])
    print(f"{tokens(page)} tokens, roughly. Saved to {save(f'season-{season:02d}', 'packet.md', page)}")


def fold(season):
    notes = "\n\n".join(cards(season).values())
    if not notes:
        sys.exit(f"There are no notes for season {season} yet.")
    print(f"""# Squeeze season {season} into one short note

Write `story-engine/season-notes/season-{season:02d}-short.md`, in under 250 words. Keep only what a writer years from now must not contradict: who's alive, who knows what, what changed hands, promises not kept yet, and where each slow story stopped. Leave out how each case was solved. Then, if there's a short note for season {season - SEASONS_KEPT_SHORT}, work its most lasting facts into `story-engine/season-notes/long-ago.md`, and keep that page under 500 words by dropping what no longer matters. Never delete the full notes. `find` still searches them.

{notes}""")


def find(name):
    for path in sorted(NOTES.glob("*.md")) + sorted(LORE.glob("*.md")):
        for block in re.split(r"\n(?=##+ |- |\*\*)", read(path)):
            if name.lower() in block.lower():
                print(f"[{path.name}] {block.strip()}\n")


def open_entry(name):
    """The whole of any lore entry whose heading has this name in it."""
    found = [b.strip() for page in ("major-players", "other-people", "places")
             for b in re.split(r"\n(?=##+ |---)", read(LORE / f"{page}.md")) if b.startswith("### ")]
    named = [b for b in found if name.lower() in b.splitlines()[0].lower()]
    found = named or [b for b in found if any(name.lower() in bold.lower() for bold in re.findall(r"\*\*(.+?)\*\*", b))]
    print("\n\n".join(found) or f"There's no entry called {name}. Try: engine.py find \"{name}\"")


def stamp():
    page = HOW / "writers-page.md"
    page.write_text(re.sub(r"<!-- lore: .*?-->", f"<!-- lore: {lore_mark()} -->", page.read_text(encoding="utf-8")), encoding="utf-8")
    print("The writer's page is marked as matching the lore.")


def status():
    done = {e: c for s in range(1, 100) for e, c in cards(s).items()}
    for ep, c in cases().items():
        if "status: approved" in done.get(ep, ""):
            step = "finished"
        elif ep in done:
            step = "written, and waiting for the creator to read it"
        elif script_path(ep).exists():
            read_cold = "## Cold read" in read(truth_path(ep))
            step = "written. Next: " + ("the creator reads it" if read_cold else "check it, then a cold read")
        elif truth_path(ep).exists():
            step = "truth page written. Next: the script"
        else:
            step = "Next: write it" if c["ok"] else "Next: the creator says yes or no to the case"
        print(f"{ep}  {c['title']:<36} {step}")


def main():
    args = sys.argv[1:]
    commands = {"packet": packet, "check": check, "listen": listen, "voices": voices, "find": find, "open": open_entry,
                "fold": lambda s: fold(int(s)), "season": lambda s: plan(int(s)), "status": status, "stamp": stamp}
    if not args or args[0] not in commands or (args[0] not in ("status", "check", "stamp") and len(args) < 2):
        sys.exit(__doc__)
    if args[0] in ("status", "stamp"):
        return commands[args[0]]()
    if args[0] == "check":
        ok = [check(e.upper()) for e in (args[1:] or written())]
        if lore_mark() not in read(HOW / "writers-page.md"):
            print("NOTE  the lore has changed since the writer's page was matched to it. Update that page if it needs it, then run stamp.")
        sys.exit(0 if all(ok) else 1)
    target = args[1] if args[0] in ("find", "open") else args[1].upper()
    commands[args[0]](target)


if __name__ == "__main__":
    main()
