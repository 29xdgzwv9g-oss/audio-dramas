# Brief for S01E01 — stage: scenes — prompt: prompts/40-scene-outline.md

# Stage: Scene Outline

**Role:** Staff writer boarding the episode.

**Context:** `drama brief <episode-id> --stage scenes` (or `drama context`). It contains the beat sheet
you just wrote, the act percentage spans, the scene-outline format, voice excerpts when they exist,
character cards, location cards with their sound beds, and the scene-count band.

**You write:** `30-scenes.md`, in the grammar defined by `framework/scene-outline-format.md`.

**Gate:** `drama validate` — scene count in band, every pillar beat assigned to a scene, valid acts
and locations, the lead present or the scene marked reported.

---

## One card per scene

Use the scene-count band in the packet (Emerald Harbor: twelve to eighteen). Copy this shape; the
drafter extracts `## SCENE N` and nothing else.

```
## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-jack-office
@cast: char-001-jack-rainer, char-002-mariko
@time: night
@act: cold_open
@beats: opening_image
@storyline: A

- **Conflict:** Mariko wants Jack hunting a missing woman; Jack wants a client telling him the truth.
- **Turn:** -/+
```

Each card records:

- **Location** — a location id from the bible. This also chooses the scene's ambience bed, so rotating
  locations is what makes episodes sound different rather than merely read differently.
- **Cast** — character ids present, speaking or not. Use the ids from the packet, not display names.
- **Act** and **beats** — which beats this scene carries.
- **Storyline** — A, B, or C.
- **Conflict** — who wants what, and what is in the way. In this scene, not in the episode.
- **Turn** — the emotional shift, written as `+/-` or `-/+`: the state the scene starts in and the
  state it ends in.

**A card with no turn should be a line of narration instead.** This is the most useful test available
at this stage. Scenes that merely convey information are what make a drama feel like a briefing, and
in this format the narrator can convey the same information in one sentence for free.

Do not board as a markdown table of empty cells. A table cannot be extracted scene-by-scene.

## Budget the scenes against the acts

The act spans are percentages of runtime. Distribute scenes so the act proportions roughly hold —
roughly one scene in the cold open, three or four in act one, six or seven in act two, three or four
in act three, one in the tag. Act two is the largest because Fun and Games lives there.

Single-scene beats get exactly one scene. Do not spread a Midpoint across three scenes; it stops being
a turn.

## Rules this format imposes

- **The lead is in every scene, or the scene is marked reported.** A scene without the lead needs a
  configuration this production does not have. When the story genuinely needs one, mark it reported
  and the narrator relays it.
- **At most four speakers in a scene, three preferred.** Listeners have no faces to read. Silent
  witnesses do not count.
- **At most five distinct synthesised voices in the episode.** Reuse recurring characters rather than
  inventing guests; it is cheaper and it is better. A phone call Jack can report is not a new voice.
- **Alternate storylines and locations between adjacent scenes** where you can. A change of pairing and
  a change of ambience is a scene transition that needs no announcement.

## Sequence for pace

Scene length is a structural tool and it is one the linter can measure. Through Bad Guys Close In the
scenes should get shorter and the narration blocks with them. The Dark Night of the Soul is the one
place a long, still scene belongs. Do not make every scene the same length; that is the single
clearest tell of generated structure.

## Report back

The scene count, how they distribute across the acts, which scenes carry the pillar beats, any scene
marked reported and why, and the distinct voice count for the episode.


---

## Series

id: emerald-harbor
title: Emerald Harbor
logline: In Emerald Harbor, a rain-choked megaport where faces can be stolen, analog PI Jack Rainer takes the dangerous cases the Verified world ignores, with dangerous help from the glamorous information broker who calls herself Midnight.

theme: Who owns a self?
theme facets: who owns a self, loyalty tested by fear or money, justice when respectable institutions refuse to help, the real benefits and costs of trusting technology, one honest man against a system that sells faces, desire and deception without nihilism, consent and the boundary of what was actually said, help that arrives with terms attached, distance mistaken for mercy, gratitude converted into obedience
franchise type: blank_of_the_week / buddy_love
format: 24min, scenes 12-18, cold open: True, tag: True
persists: Jack learns Mariko works as Midnight in the pilot; that knowledge persists afterward, earned trust, resentment, debts and changed relationships between Jack and Mariko, the longer case Jack is assembling against identity traffickers, anything recorded as a permanent change in a continuity delta
resets: the week's case, closed or abandoned by the Final Image, guest characters, who leave unless promoted to recurring

## Authorial Intent

This document outranks model taste. A draft that conflicts with it is wrong, not the document.

---
status: locked
locked: true
source: "Christopher Pike via Showrunner, 2026-09-08 (+ Claude thread corrections)"
---

# Authorial Intent (NON-NEGOTIABLE for AI writers)

This file outranks any model’s “helpful” modernization. If a draft conflicts with this file, the draft is wrong.

## Audience & wonder
- Write for **Japanese and American** listeners who want **wonder**, style, and pulp adventure — not a civics lecture.
- Blend inspirations (Seattle/Tokyo energy, noir, light Paprika unreality, minor Lovecraftian mist) without copying IP.
- The city should feel like a character (Gotham/Lankhmar energy): alluring, dangerous, memorable.

## Heroic throughline
- Reject nihilistic “everyone is equally corrupt” noir.
- The detective is a **good man under pressure** — flawed, lonely, stubborn — not an antihero who sneers at virtue.
- Cases resolve with moral clarity even when institutions are rotten.
- Strong, competent masculinity in the lead is allowed and desired. Do not “fix” him into embarrassment comedy or perpetual apology.

## The woman (femme fatale seat)
- Baseline fantasy: a **sexy, feminine** woman who is not afraid of her femininity — glamorous, dangerous, intelligent.
- Nuance and interiority are required; **erasing femininity, glamour, or erotic charge is not nuance**.
- Forbidden “helpful” rewrites unless the creator explicitly asks:
  - Making her androgynous / gender-ambiguous as the default mystique
  - Reframing her as “not really a femme fatale”
  - Replacing allure with academic identity-seminar dialogue
  - Treating beauty or flirtation as inherently immoral
- Masks, aliases, and performance are fine; the **woman under the mask remains a woman**, and the performance may use femininity as power.

## Politics & culture (keep it story, not sermon)
- Central political *feeling*: **individual liberty / owning your own mind and face** vs systems that commodify identity.
- Do **not** inject anti-West, anti-America, anti-male, or “the audience must unlearn…” framing.
- Corporate villainy is fine; do not equate liberty, competence, or classical heroism with oppression.
- Propaganda in-world can exist as something heroes see through — not as the show’s own voice.

## Identity / tech theme (Paprika lane, not VTuber-core)
- Core weirdness: reality/perception blur, personas, memory, mist — **Paprika / Ghost-in-the-Shell energy**.
- VTuber culture is **optional guest color** (Columbo-style visitor), not the premise engine.
- Do not recenter every case on influencer discourse or parasocial lecture.

## What AI writers may improve
- Concrete sensory audio detail, sharper mystery logic, distinct voices, cleaner STC beats.
- Local consistency with locked cards and district facts.

## What AI writers may NOT “improve”
- Tone locks in this file
- Locked character voice cards and want/wound/lie
- Locked city rules (mist, tech ceiling, heroic throughline)
- Turning the femme fatale seat into a different archetype

## Blind test for editorial drift
If Jack sounds ashamed of being a man, or the femme fatale sounds like a diversity handout, or the city sounds like a thinkpiece — rewrite toward pulp wonder and this file.

## Cultural blend (v1)
- City feels American / Anglo-Saxon in civic texture but is **never named** as a real country.
- Deep Japanese influence is normal in-world; origin mysterious (crash of histories / branch timeline — keep vague).
- Primary cultural voices: Anglo-American pulp + Japanese aesthetic/names/manners.
- Do not require French/Italian (or other) accent showcases for AI cast in v1.

## Prose & humor (anti-irony lock)
- Full series prose target: `series/emerald-harbor/bible/02-tone-style.md` (pulp magazine / hardboiled radio cadence — not Shakespeare, not Tolkien purple).
- Target *feeling* (not brand sponsorship): listeners who are tired of modern franchise irony, snark armor, and Marvel-style quip cadence.
- Write with early pulp / Shadow-era **sincerity** and adventure literacy. Fritz Leiber (*Fafhrd and the Gray Mouser*) is a touchstone for wit that still takes danger and loyalty seriously.
- Allowed: dry deadpan, Leiber-sharp turns of phrase, hardboiled compression.
- Banned: MCU ping-pong one-liners, sitcom undercut after every sincere beat, characters who joke instead of feeling.
- Audio guardrail: pulp cadence, not pastiche-Victorian purple. If it can’t be spoken cleanly, cut it.

## Moral clarity (pulp, not nihilist noir)
- Prefer early pulp / heroic adventure moral clarity — shades of classic fantasy’s intelligible good vs evil — over noir’s fashion of universal moral fog.
- Jack remains a good man. Institutions and villains may be corrupt; the show’s voice is not “virtue is naive.”
- Case mysteries may be twisty; the hero’s ethical north does not dissolve into irony.

## Mist (pointer)
Full rules: `series/emerald-harbor/bible/mist-rules.md`. Soft unexplained weird (mannequin principle); tech/organic interface; city pressure. Prefer positive directives; few structural limits — don’t turn Mist into a spell system or the weekly A-plot.


## Current foundation decisions
I use the broader crime-and-intrigue engine in `series-foundation.md`. Jack is a cynical idealist;
technology has genuine benefits and his distrust is a weakness as well as a defense. I retain his
analog character without making him invariably right about modern methods.

I keep Jack as the sole active first-person viewpoint, potentially for multiple seasons. Mariko is
my second protagonist; her first-person sections are deferred with no debut date. Jack discovers Midnight is Mariko by the end of episode one. Secrets concern her actions; her surname remains separately protected.

I preserve earned relationship changes between cases. Mariko's glamour and moral center coexist;
coercion of innocents has consequences, and attraction does not excuse harm. The physical bearer
certificate holds wealth and permits private bearer ownership as defined in `bearer-certificates.md`.
I preserve physical tracking and transaction-pattern risks; wealth buys independence, not immunity.
Earlier founding-issue privileges are superseded proposals. These decisions govern older examples throughout the bible.


## Narration Doctrine

NARRATION — char-001-jack-rainer, first person, present tense (Jack recounting the case as he moves through it. Present, sensory, weary. Feelings emerge in what he notices and leaves unsaid, not in confession. Around Mariko the narration gets self-conscious; he catches himself watching her and it bothers him.
)
narrator knows outcome: False; performer: human
INTERIOR — char-001-jack-rainer, first person, present tense
word share: NARRATION 22%-34%, INTERIOR up to 6%
block caps: NARRATION 120w, INTERIOR 25w
scene rules: lead in every scene or reported; max 4 speakers per scene; max 5 synthesised voices per episode; max 4 cross-performer interruptions
long-block exempt beats: dark_night_of_the_soul

## Episode

episode: S01E01 — Find Midnight
logline: Mariko hires Jack to find a missing woman named Midnight; the trail is bait to flush a bearer-certificate courier, and when Jack finds captive Ren Hale he forces a choice between fortune and a life — while learning his client is Midnight.

standalone: False
cell: engine=escalating_lie, pairing=char-001-jack-rainer+char-002-mariko, location=loc-harbor-street, escalation=unravelling, theme_facet=desire and deception without nihilism, ending=pyrrhic
cast: char-001-jack-rainer(human), char-002-mariko(ai), guest-ren-hale(ai), guest-cole-reeves(ai), guest-courier(ai, non-speaking)
locations: loc-jack-office, loc-harbor-street, loc-broker-lounge, loc-dry-warehouse, loc-rain-pier

## Invariants

- inv-no-mythos-lecture: Never fully explain the Mist's origin or ontology in a tidy speech.
- inv-no-spell-system: No Mist spell list, mana system, or levelling powers as the episode engine.
- inv-crime-intrigue-a-plot: Human crime and intrigue drive the A-plot; identity crime is optional. Mist does not replace cases.
- inv-heroic-throughline: Jack remains a good man under pressure. The show's voice is never that virtue is naive.
- inv-femme-fatale-seat: Mariko's femininity, glamour and erotic charge are not to be written away as nuance, nor recast as androgyny or an identity seminar.

- inv-midnight-pilot-reveal: Jack starts unaware that Mariko is Midnight, discovers it by the end of episode one; later secrets concern her actions.
- inv-jack-active-viewpoint: Jack alone narrates in first person for now. Mariko POV is deferred with no debut date; no private cutaways.
- inv-beneficial-technology: Technology has genuine benefits. Jack's distrust can be mistaken and costly; analog evidence is not infallible.
- inv-bearer-certificate-rules: Bearer originals authorize transferable wealth and asset ownership without naming a human holder. Ledgers track instruments; cameras, witnesses and use patterns still expose holders. No immunity or remote-copy control.
- inv-katsura-unrevealed: The Katsura family name stays unrevealed.
- inv-no-certificate-in-s1: Mariko does not acquire her target fortune-bearing certificate in season one; this does not ban ordinary bearer transactions.
- inv-no-real-world-war: The war is WWI-textured but unnamed: no real names, dates, or sides on-mic.
- inv-nation-unnamed: Never name the nation on-mic.
- inv-no-lie-cure: No case-of-the-week finale heals a series wound or swaps a locked lie.

## Series Foundation

---
status: locked
locked: true
---
# Emerald Harbor — series foundation

## Audience promise
I follow a stubbornly decent private investigator through dangerous cases in a city worth saving.
Each case offers a human mystery, the pleasure of watching capable people work, and a meaningful
outcome. Jack is a cynical idealist: suspicious of institutions, committed to people. He can be
wrong about evidence or methods without being wrong to care.

## Case engine
I use crime and intrigue as the weekly container: murder, disappearance, blackmail, fraud,
smuggling, sabotage, protection, espionage, theft, or a dangerous favor. Identity crimes are one
strong family of cases, not a requirement. A case can work without stolen faces or consciousness.
Ordinary motives — money, love, fear, pride, revenge, loyalty — drive extraordinary circumstances.

I vary the victim, motive, investigation method, social setting, antagonist and kind of victory.
The combinations in `framework/story-engines.yaml` help vary dramatic pressure; they do not replace
an intelligible crime, clues, causality or character choices. I answer the central case question
and deliver consequences. Heroism achieves real wins; a victory need not always punish its winner.

Identity, privacy and human agency run through the series. The fear is that something entrusted to
another person or a useful system can be exploited. Technology also heals, enables access, connects
families, supports work and provides reliable evidence. I make benefits concrete when relevant,
without forcing a technology debate into every episode. Jack's distrust sometimes wastes time,
misjudges a person or rejects real help. His analog methods are useful, not infallible.

## Protagonists and viewpoint
I keep Jack as the principal lead and sole active first-person narrator, in the present tense.
He is human-performed. I stay within what he can perceive or reasonably learn; a reported scene
needs an identifiable source and cannot smuggle in private thoughts. I do not cut away to events
he cannot know under the current format.

Mariko is the second protagonist, with her own wants, choices and consequences even while Jack
is the only viewpoint. I reserve the option of Mariko first-person acts or featured episodes later.
There is no debut season or deadline; Jack-only narration may last multiple seasons. Before opening
that option, I update the structured narration settings, scene grammar, validation, export and
knowledge tracking together. This permission in principle does not enable viewpoint switches now.
When enabled, a switch belongs at an unmistakable act or episode boundary, with one viewpoint per
section and no head-hopping.

I begin their relationship with a deceptive commission. Mariko hires Jack to find or protect a
woman called Midnight, concealing that Midnight is her own professional persona. She intends his
visible investigation to distract watchers and flush out a courier carrying her target certificate.
A real captive endangered by her scheme gives Jack a rescue to pursue. Mariko forfeits her chance
at the prize to help save that person. Jack uncovers the connection by the end of episode one through
fair evidence, not an unexplained intuition or a copied-voice trick. The reveal answers the opening
mystery; the cost and deception create the next question: why work together again?

After that reveal, secrets concern her particular actions, not endless concealment of the same alias.
Her surname remains separately gated. I keep the entire pilot in Jack's first-person viewpoint:
her off-screen plan reaches the audience through clues, confrontation and witnessed choices.

## Emotional engine
I let Jack and Mariko become important to each other without curing them in a single case. Case
closure does not erase trust, resentment, favors or consequences. Jack need not embrace implants
to accept helpful technology or attachments beyond duty. Mariko remains glamorous and dangerous;
her growth is choosing freely offered closeness over manufactured dependence.

I give Mariko a moral center: she can deceive, exploit an adversary's vanity and make hard bargains,
but does not casually sacrifice innocents or sell another person's intimate life for convenience.
If fear drives her across a line, the story recognizes the harm and requires consequences and repair;
Jack's attraction does not excuse it. She can enjoy beauty, wit and desire without every gesture
being a trap. Their competence and pleasure together matter as much as their wounds.

## Bearer certificates — purchased privacy
I use `bearer-certificates.md` as the mechanical authority. Bearer instruments hold transferable
wealth and registered assets without automatically naming their human holder. The original conveys
control; the ledger follows instruments and assets. This buys privacy from routine personal-account
and ownership searches, not invisibility from cameras, witnesses, telemetry or physical investigation.
Repeated use creates patterns. Brokers and discreet services make privacy expensive.

Mariko pursues a particularly valuable instrument worth a secure home, independent transport and
years without dangerous commissions. It cannot erase records or supply immunity. Money can give her
a real exit without curing fear of intimacy. Exact balance, holder and transaction-specific details
remain to be chosen; no acquisition of the target in season one.

## Season and production shape
I replace the pilot with Mariko’s deceptive commission and park The Singer’s Consent for possible
later use. I retain the season-one recovery apparatus as a particular story within this broader show. The antagonist genuinely helps people and then exploits that dependence.
I use the season compact and `series.yaml` for episode count, runtime, change budgets and arc slots.
I do not make every case secretly part of one conspiracy.

I build beats before scenes and scenes before dialogue. I dramatize the climax, keep audio geography
legible and rotate openings. The Mist supplies pressure and unsettling possibilities, never an
unearned solution; its other fences remain in `mist-rules.md`. Full voice and world details belong
in their cards, while generated briefs carry this foundation and the relevant structured canon.


## Bearer Certificates

---
status: locked
locked: true
---
# Bearer certificates — wealth and purchased privacy

## Core rule
I treat a bearer certificate as a physically authenticated instrument that holds transferable value
and can own registered assets without naming a human beneficiary. Certificates are an established
financial system used by wealthy people, officials, corporations and criminals. Mariko pursues one
particularly valuable certificate, not the only instrument of its kind.

## Ledger and custody
I distinguish an instrument's ledger from its holder's personal identity. The ledger records balances,
transfers between instruments and registered assets. It does not automatically record who holds an
instrument. Handing over the original changes who can exercise its authority without necessarily
creating an ordinary personal-account transaction. Redemption and asset registrations remain recorded.

The original must be physically authenticated to authorize control. A scan, copied voice, stolen
personal login or duplicate-looking prop cannot exercise that authority. I leave the engineering
unspecified; I do not improvise remote backups or copies that defeat the custody premise. Businesses
and an independent clearinghouse honor authenticated instructions because powerful clients depend
on reliable settlement. Their self-interest protects the system, not their concern for poor people.

## Practical benefits
I allow bearer value to pay for accepted goods and services and hold vehicles, property and transport
assets. Buying in this system need not connect the asset to the holder's ordinary name, employer,
consumer profile or personal accounts. Accepting merchants and brokers charge for the service;
not every ordinary purchase requires a certificate and not every vendor accepts one.

A vehicle registered to a certificate does not lead a routine ownership lookup to Mariko's name
and address. It is still visible. Cameras, its registration, onboard telemetry, witnesses and a
physical tail may track the vehicle; careless use can identify its occupant. The certificate does
not disable sensors or networking. Private equipment and services are separate purchases.

The same certificate used repeatedly accumulates a pattern. Wealthy clients pay brokers to separate
holdings and arrange discreet transfers; that adds expense and intermediaries rather than perfect
anonymity. I make privacy useful and unequal, never supernatural invisibility.

## Theft, limits and story consequences
Possession supplies practical control. A thief with the authentic original can exercise its authority;
a personal claim of ownership does not simply cancel the bearer rule. Recovery therefore requires
finding and recovering it. This does not grant immunity from police, violence, coercion or evidence.
A clearinghouse or merchant must still authenticate and honor a transaction. Exact settlement times,
fees, issuer names and hardware details are open until needed; I establish a relevant detail before
using it to decide a theft, deadline or escape.

## Mariko's particular prize
The target holds a substantial fortune: enough for a secure home, independent transport and years
without accepting a dangerous commission. Its exact amount and current holder are not yet named.
I do not add secret universal access powers. The existing no-acquisition-in-season-one limit applies
to this target, not to every ordinary bearer payment or instrument she might encounter.

Mariko can arrange privacy for clients while lacking the capital to secure lasting independence
herself. She thinks: if everything I need is mine to control, nobody can make me stay. Wealth would
really help; it would not eliminate the emotional risk of intimacy. Her growth is choosing to stay
when leaving is possible. Jack contributes physical investigation where ownership searches stop;
she understands the financial and social machinery. Neither method is sufficient by itself.


## Mist Rules

---
status: locked
locked: true
---

# Mist Rules (locked)

## What it is (positive)
The Harbor’s signature fog — rain’s stranger sister. It sits on the line between **weather, signal, and nerve**. People argue whether it’s natural, industrial, ancient, or all three. **Do not finish that argument on-mic.**

Tone model: **Fallout mannequins** — odd, persistent, slightly wrong, never fully defined. Soft cosmic shiver at most; never a mythos lecture.

## What it does (allowed)
- Warps perception: visions, echoes, memory bleed, “wrong silence,” voices a half-beat off.
- Acts as a crude **interface** between technology and organic minds — uploads, downloads, lost connections, people who went into the Mist and came back thinned or overwritten.
- Makes the **city feel alive** — not a talking NPC, but pressure, appetite, weather with intent.
- Street layer vs deep layer (Lankhmar-style):
  - **mist** (small): folklore, corp jargon, sensors, dive addicts, tea-leaf readers.
  - **Mist** (deep): older than the towers; uses the Harbor; unexplained.

## Color that may appear later (not required in ep01)
- A faction that **reads** the Mist the way witches read tea leaves (pattern-craft, not spell slots).
- Bought / bonded **companions** (cute, marketable, slightly uncanny) — products of tech, Mist-adjacent craft, or both. Sidekick energy without turning the show into a pet adventure.

## Structural limits (few, on purpose)
Prefer positive craft. Only these hard fences:
1. **Never fully explain** the Mist’s origin or ontology in a tidy speech.
2. **Do not build a spell list / mana system** — no leveling Mist powers as the episode engine.
3. **Human crime and intrigue stay the A-plot.** Mist flavors and complicates; it doesn’t replace cases with dungeon fantasy.
4. **Mist is not a chatty ally** or party mascot that solves plots on request.

## Audio
Soft wrongness under rain; signal hash; too-quiet streets; optional dive beds that feel wet and electric at once.

## Open (may deepen later, not invent casually)
- Exact corp research programs
- Whether companions are Mist-born, factory-made, or both
- Names/ranks of mist-reader factions


## City Snapshot

---
status: draft
locked: false
role: ep01_teach_sheet
---

# City Snapshot — Emerald Harbor

**1-page ep01 teach sheet.** Fuller consistency doc: [`worldbuilding-worksheet.md`](worldbuilding-worksheet.md).  
Mist locks: [`mist-rules.md`](mist-rules.md) — do not contradict.

## Name / Nickname
- **Emerald Harbor** (“the Harbor”). Working full flavor: Emerald Mist Harbor.
- Never name the nation on-mic. It *feels* American (Anglo-Saxon civic/legal texture) with a deep, unexplained Japanese cultural layer — as if histories crashed together.

## Era / Tech Ceiling
- Near-future / adjacent-timeline cyberpunk. Neural personas, AR “Spectrum,” holography, corps — present.
- Timeline is **ambiguous**: could be our future or a branch. Do not date it to real wars or presidents.
- Identity economy details → worksheet §3.

## One-sentence identity
A rain-soaked Pacific megaport where neon, mist, and old brick share the same streets — Gotham scale, Seattle weather, Tokyo density — and the city itself feels like it has intentions.

## Why cases happen here
Identity is currency. Personas can be stolen, forged, or dissolved. The Harbor produces identity crimes the way other cities produce dock theft.

## Law / Power / Underworld (short)
- **Law:** Municipal PD exists; major cases bend around corporate counsel and “Verified” status.
- **Power:** Mega-corps (names locked later) buy silence; the Spire class lives above the weather.
- **Underworld:** Persona brokers, mist divers, dock syndicates, information markets.

## Geography / feel
- Steep hills, working harbor, extreme verticality (Cloud Heights vs Stacks / Submerged).
- Cool, damp, frequent rain; signature mist (rules in `mist-rules.md`).
- A vast mountain sometimes breaks the mist — vague Fuji/Rainier energy; seasonal symbol, not a tourist caption. Never pin it to a real peak on-mic.
- District stubs live on the worksheet — cards only when used.

## War memory (Jack’s generation)
- Veterans reference a grinding, muddy, industrial war that *sounds* like World War I (trenches, attrition, gas fear, honor culture) — **no real-world names, dates, or sides**.
- The Harbor’s Anglo-Japanese blend is treated as normal; origin left mysterious.

## Cultural focus (v1)
- Primary: **Anglo-Saxon / American** pulp-noir voice + **Japanese** aesthetic, manners, street texture, names.
- Other cultures: optional later. Do not require French/Italian accent performance for AI cast v1.

## What episode 01 must teach by ear
1. Rain, harbor, neon, mist as the city’s body.
2. Jack is analog, stubborn, morally upright in a crooked system.
3. Identity can be faked — and that is the local nightmare.
4. A feminine, dangerous woman moves through that world with agency (Mariko / Midnight).

## Audio house sound
Rain on different surfaces, foghorns, tram/rail hum, neon buzz, distant harbor cranes, jazz/synth under bed, mist as soft distortion / wrong silence.

## Open questions (forbidden to invent in drafts)
- Exact corp pantheon names (parked)
- Full district map (add cards when used)
- True nature of the Mist (hard limit TBD — see mist-rules)
- Why the Anglo-Japanese crash happened

→ Expand on [`worldbuilding-worksheet.md`](worldbuilding-worksheet.md).


## Foundation update
I use `series-foundation.md` for case scope, viewpoint and certificate policy. I allow murder,
disappearance, blackmail, fraud, sabotage, protection and espionage as well as identity crime.
I show useful technology in ordinary life; abuse comes from particular choices and incentives.
Jack can misjudge a beneficial system. No episode needs to prove that all technology is dangerous.

## Purchased privacy
I use `bearer-certificates.md`: physical instruments hold wealth and assets without naming their
human holders. Wealthy clients buy privacy; poorer residents cannot routinely afford equivalent
services. Instruments leave transaction patterns and vehicles remain physically trackable.


## Scene Outline Format

# Scene Outline Format

The authored scene-board format. `30-scenes.md` inside an episode directory. Drafting
reads this file one scene at a time, so the headings have to match the extractor:
a heading that contains `SCENE N` (any heading level), with the attributes the script
will later use.

Do not board an episode as a table of empty cells. The scaffold used to emit that shape;
it is retired. A card the drafter cannot extract is a card that will not get written.

## Document header

```
# S01E01 — Scene Cards

A card with no emotional turn should be a line of narration instead.
```

## One card per scene

```
## SCENE 1 — THE OFFICE, AFTER HOURS
@location: loc-jack-office
@cast: char-001-jack-rainer, char-002-mariko
@time: night
@act: cold_open
@beats: opening_image
@storyline: A

- **Conflict:** Mariko wants Jack hunting a missing woman; Jack wants a client telling him the truth.
- **Turn:** -/+
```

| Attribute | Required | Meaning |
| --- | --- | --- |
| `@location` | yes | A location id from `bible/locations/` |
| `@cast` | yes | Character ids present, speaking or not. Use the ids, not display names. |
| `@time` | yes | `dawn`, `morning`, `day`, `dusk`, `night`, `late` |
| `@act` | yes | `cold_open`, `act_one`, `act_two`, `act_three`, `tag` |
| `@beats` | yes when the scene carries one | Beat ids, comma-separated |
| `@storyline` | no | `A`, `B`, or `C`; defaults to `A` |
| `@reported` | no | `true` when the narrator relays a scene the lead is absent from |

Scene numbers must be sequential from 1. The text after the em dash is a slug for humans
and is not parsed.

**Conflict** is who wants what *in this scene*, and what is in the way.
**Turn** is `+/-` or `-/+` (or a short `start → end` gloss). A card with no turn should
be a line of narration instead.

## Constraints the outline must already satisfy

These are checked on the script; catching them here is cheaper than rewriting dialogue.

- Twelve to eighteen scenes for Emerald Harbor.
- The lead is in every `@cast`, or the scene is `@reported: true`.
- At most four speakers in a scene (three preferred). Silent presence does not count.
- At most five distinct synthesised voices in the episode. Reuse guests; do not invent a
  sixth AI voice for a phone call that Jack can report.
- Single-scene beats (Opening Image, Catalyst, Break into 2, Midpoint, All Is Lost,
  Break into 3, Final Image) get exactly one scene.
- Adjacent scenes should change location or pairing when they can.

## What the drafter will see

`drama brief <id> --stage draft --scene N` extracts only the `SCENE N` card, plus the
previous scene's finished text. If the heading is missing or the number is wrong, the
drafter gets an empty card and invents.


## Acts

- Cold Open (0%–800%)
- Act One (800%–3300%)
- Act Two (3300%–7200%)
- Act Three (7200%–9400%)
- Tag (9400%–10000%)

## Episode Beats

---
status: locked
episode_id: S01E01
title: "Find Midnight"
source: "Showrunner pilot break 2026-09-12; story pass + lock same day"
premise: "10-premise.md"
---

# S01E01 Beat Sheet — Find Midnight

**Pilot brief (STC TV):** This episode must make a first-time listener want the Harbor, trust Jack, fear/want Mariko, and understand the show’s engine (case + partnership). Worldbuilding = overheard texture and toys in use — not a tour guide.

**Logline:** Mariko hires Jack to find missing Midnight; the trail is bait for a bearer-certificate courier; Jack finds captive Ren Hale and forces a choice — fortune or life — while learning his client is Midnight.

**Guests (episode only):** Ren Hale (captive); Cole Reeves (holder); the Courier (thin).

## Act One

### Opening Image — cold open (Harbor + Jack)
Rain on a Verified boulevard; a quiet car that doesn’t ping an ordinary owner lookup slides past Jack on foot. He clocks the plate the old way — pencil, not AR — and lets it go. **Heard:** rain, traffic, his coat, pencil scratch, a soft broker-lounge door somewhere up the block. *Teach:* Harbor tech-privacy as texture; Jack’s analog body in the city. *Plant:* untracked vehicle returns as certificate-adjacent heat later.

### Theme Stated
In his office, Mariko says she needs someone who still believes a missing person is a person — not a file. Jack writes her cash and the name **Midnight** under it before he asks the dangerous questions. **Heard:** rain on glass, pencil, her controlled voice, his patience. *Theme:* persons over systems; truth is going to cost.

### Set-Up
Jack works Midnight as a case: street contacts, a broker lounge where people sell discretion, rumors of a runner who worked for her. Narration stays sensory — neon through fog, Spectrum ads that know your coat, the places that don’t. Mariko remains available, helpful, slightly too precise. **Plant (witness seed):** a broker sketches Midnight’s walk/height/manner without naming Mariko. **Heard:** Harbor street, lounge ice, his notebook. *Teach:* Blank-of-the-Week method + Buddy Love spark without curing loneliness.

### Catalyst
A contact tips that someone tied to Midnight — **Ren Hale** — has vanished after a job. Mariko’s face doesn’t break; she pushes harder on “find Midnight first.” Jack smells the wrong priority and takes Ren’s name anyway. **Heard:** tip over a bad line; Mariko’s silence; his pencil underlining Ren.

### Debate
He almost walks — client lying, or at least steering. Distance would be mercy to himself. He goes back into the rain because Ren is a body, not a rumor. Mist flavor optional: wrong silence outside a shuttered shop, mannequin nearer than memory — **not a clue.** **Heard:** rain, his breath, shop fittings, then street again.

## Act Two A

### Break into Two
Jack commits to the double hunt: Midnight as advertised, Ren as the real blood. He tells Mariko the rules — he doesn’t bury a captive to protect a client’s story. She agrees too easily. **Heard:** office door shut; rain harder; partnership terms spoken.

### B Story
On the trail together (or in charged handoffs): attraction, competence, and the Buddy Love friction — she finishes thoughts he won’t; he notices what Spectrum misses. She never quite answers who Midnight is to her. **Heard:** shared street, her perfume, his deadpan, her better questions.

### Fun and Games
Investigation toys at play: interviews, paper notes, watching a certificate-adjacent vehicle that won’t resolve to a civic name (Opening Image pays), broker lies, Reeves’ crew name in the margins. **Plant (token):** at a Midnight contact site, cloth/perfume token Jack keeps. **Plant (witness confirm):** broker description of Midnight’s manner locks harder against Mariko’s presence in the room — Jack files it, doesn’t accuse yet. Mariko “helps” steer him into lounges that make heat visible. **Heard:** pier traffic, lounge seal, notebook, a boat idling somewhere he isn’t yet.

## Midpoint

### Midpoint
Jack finds **Ren** — alive, hurt, on a clock — in the dry-stack warehouse. The Midnight missing-person story collapses into leverage and bait. Hunt redefines: save Ren before Reeves’ deadline; the “find Midnight” commission was never the moral center. **Heard:** metal, drip, Ren’s voice, Reeves’ crew, Jack’s shift from case to rescue.

## Act Two B

### Bad Guys Close In
Reeves accelerates the clock. The courier’s pier window opens the **same hour**. Jack cannot be at pier and warehouse. He tells Mariko both clocks. She leaves him at the warehouse — destination unnamed to him, destination clear to her: she is going for the fortune. Jack stays with Ren; his earlier lounge questions have made Ren more valuable and more doomed. **Heard:** boat prep (distant or reported); warehouse threat; Jack alone with Ren’s fear; Mariko’s heels leaving.

### All Is Lost
Jack cannot buy Ren’s life with what he has. Midnight still “missing.” The client is gone when he needs the truth — and every sign says she chose the pier. Distance looks like what killed people before. **Heard:** Ren’s quiet; rain on corrugated roof; no Mariko on the line.

### Dark Night of the Soul
Jack sits with Ren’s breathing and the ledger of what he asked aloud in the lounge. He returns to the first permission Mariko gave him — find a person — and to the detail she knew too soon. **Plant (knowledge tell):** Ren confirms a job detail only Midnight’s side should own — the same detail Mariko already “corrected” as client. Jack now has enough to accuse; he doesn’t yet have Mariko in the room. **Heard:** warehouse quiet; his pencil; Ren’s confirmation.

## Act Three

### Break into Three
Mariko arrives at the warehouse — not from nowhere, from a choice already spent. She burned the pier window (fortune moves without her) to open this door. Jack has knowledge-tell + token + witness ready. B-story pays A: her arrival is the missing piece of the rescue **and** the indictment. **Heard:** door breach or bargain; her voice; Jack’s controlled confrontation starting under fire.

### Finale
Rescue plays in scene (not narrated climax): Jack and Mariko extract Ren; Reeves is stopped or fled; cost is audible. After, Jack lays the three fair clues — she is Midnight. She doesn’t insult him with a cheap denial. She chose Ren over the certificate. Victory is real; the lie still stands between them. **Heard:** struggle, rain, Ren safe, the quiet after, two people who now know too much.

### Final Image
Office after: Ren gone to safety; Mariko’s cash still on the desk (unpaid debt / unfinished contract); Jack pockets a name-free **recovery-service** flyer Ren overheard about — season silhouette. She waits one beat for a question he doesn’t ask yet, then heels toward the door. Rain unchanged. Unfinished line: why work together again. **Heard:** pencil, rain, flyer paper, heels leaving.

## Audio pass notes
- **Silence:** Debate Mist-optional; Dark Night warehouse; post-reveal quiet.
- **Signature Foley:** pencil; lounge door seal; corrugated drip; mooring lines; flyer fold.
- **Narration:** Jack first-person present; denser in Opening/Set-Up/Dark Night; climax in scene.

## Pilot checklist
- [x] Harbor feels like a place (rain, Verified vs street, purchased privacy as texture)
- [x] Jack’s method + moral north
- [x] Mariko glamorous, dangerous, moral center under pressure
- [x] Case question paid (Ren saved; Midnight found as Mariko)
- [x] Series promise: more cases + this partnership problem
- [x] Season crumb without defeating S1 corp
- [x] Fair clues planted before paid
- [x] Mariko Act 2B choice is causal (leaves for pier → All Is Lost → returns having burned it)
- [x] No Katsura; no certificate acquisition; no Mist solution; no recurring police captain

## Out of bounds
Parked singer material; omniscient Mariko POV; identity-theft-of-the-week lecture; MCU quips; therapy register.

## Voice Excerpts

---
episode_id: S01E01
purpose: "Thin voice packet for Find Midnight — NOT full sheets"
status: ready
---

# S01E01 Voice Excerpts — Find Midnight

## How to use
Unique voices = diction / rhythm / metaphor / conflict mode. Range, not a sentence-length ceiling. Blind test ≥7/9.

## Jack Rainer
Narration: first person present, richer/sensory. Dialogue: often compressed, may lengthen under pressure.
Never: MCU quips; therapy; nihilist sermons; sounding like Mariko.

**Narration:** Rain finds every seam in the coat. The Harbor doesn’t care who you were before the fog closed.

**Dialogue:** I look like a man who needs a better coat. Who’s using her name in the places that sell discretion. Your partner theory can wait in the rain.

## Mariko / Midnight
Jack does not know they are the same until the finale; on the page early she is **Mariko the client**. Midnight is spoken of, maybe briefly heard by others, not as a second on-mic identity Jack converses with as if separate in the same scene unless carefully designed.
Fluid, teasing, better questions, measured silence. Metaphor: coats, mirrors, contracts, doors.
Never: Jack’s dockyard compression; gender seminar; Katsura; certificate mechanics lecture.

**Mariko (client):** Ask a better question, Rainer — like who already paid to make her disappear.

## Ren Hale (guest — working name)
Practical, scared, loyal to a fault. Not hardboiled. Speaks in jobs, docks, who hired whom.

## Cole Reeves (guest — working name)
Professional pressure. Money and clocks. Not cartoon evil; not Jack’s weather talk.

## Character Cards

**Jack Rainer** (`char-001-jack-rainer`) — lead
aliases: JACK, RAINER
concept: Analog private investigator in Emerald Harbor who takes dangerous crimes and intrigues, including stolen faces, forged personas, people erased behind masks.

want: Solve the case in front of him, and slowly assemble the longer case against whoever weaponises identity.

need: To allow attachments that are not only duty, protection, or a wrong to fix.
flaw: Isolation; self-medication; refuses help until late; tech blind spots that force a dependence he resents.

broken compass: Anyone he lets close will eventually pay for it, so distance is mercy.
relationships: char-002-mariko: Chemistry, distrust, reluctant partnership. Pulls him into digital wars he hates, exposes his tech dependence, and makes him risk closeness that is not duty.

author-only continuity notes (not permission to reveal): Narration lock: first person is the show's spine, present tense, sensory, weary. Metaphor domain is weather, docks, guns, debts, animals, old tools, mud, paper, smoke.


**Mariko** (`char-002-mariko`) — main
aliases: MIDNIGHT, MARIKO
concept: Information broker and forged-persona specialist who works the Harbor as Midnight. Glamorous, dangerous, intelligent; her femininity is the instrument, not the apology.

want: Preserve Jack as an independent investigator she can still work with, even when binding him would make her own hunt easier.

need: To ask someone to stay without forging a dependency — no leverage, debt, trap, or manufactured reason they cannot leave.
flaw: Treats intimacy as exposure; manages people with forged dependency.
broken compass: Intimate truth is a weapon she is handing over.
relationships: char-001-jack-rainer: Mutual usefulness with real attachment risk. Incompatible offers become a temporary bargain; she keeps custody of what is not his to hear.

author-only continuity notes (not permission to reveal): Secret family name Katsura remains gated. Jack discovers Mariko works as Midnight by the end of episode one. She is the second protagonist; her first-person viewpoint is deferred with no debut date. Her target bearer certificate holds substantial wealth and can own assets without a named human beneficiary. Original possession authorizes control; ledgers track instruments. Cameras, telemetry, witnesses and repeated use can still expose her. See bearer-certificates.md; no magical immunity. She does not casually sacrifice innocents; harmful manipulation carries consequences.


**Ren Hale** (`guest-ren-hale`) — guest
aliases: REN
concept: Young Harbor runner (off-ledger go-between) who moved a sealed package for Midnight and saw enough of the courier’s pattern to become leverage. Episode guest only — not a series regular.

want: Get out alive and stay off the next ledger.
need: Someone who treats him as a person, not a bag.
flaw: Trusted the wrong job because the money was clean and the client was careful.
broken compass: Keep quiet and the city forgets you — until it doesn’t.
relationships: char-002-mariko: Did Midnight a real favor; she owes him protection she can’t explain to Jack.; char-001-jack-rainer: The PI who makes Ren the case instead of the bait.
author-only continuity notes (not permission to reveal): Thin guest card for S01E01 Find Midnight. Promote to bible sheet only if Ren recurs.

**Cole Reeves** (`guest-cole-reeves`) — guest
aliases: REEVES, COLE
concept: Freelance repossession crew lead holding Ren to pressure Midnight into surfacing. Episode pressure, not the season recovery-corp antagonist. Thin guest only.

want: Force Midnight to trade information or surface before the clock ends.
need: None this episode — he is obstacle, not arc.
flaw: Treats people as leverage instruments and calls it professionalism.
broken compass: A runner is inventory until the client pays.
relationships: guest-ren-hale: Captive leverage.; char-002-mariko: Hunting Midnight; does not know Mariko is the mask.
author-only continuity notes (not permission to reveal): Thin guest card for S01E01. Not the season predatory-recovery apparatus.

**The Courier** (`guest-courier`) — guest
aliases: COURIER
concept: Thin handler moving a fortune-bearing bearer certificate between discreet berths. Protocol: if Midnight is hunted, relocate the instrument. Barely a face — a move window and a boat.

want: Complete the pier transfer on schedule.
author-only continuity notes (not permission to reveal): Thinnest guest. May be heard more than named. Do not flesh unless dialogue needs it.

## Location Cards

**Jack's Office** (`loc-jack-office`)
type: interior
description: Stacks-adjacent office above a noodle shop, four floors up.

story use: Default location. Clients arrive; the Opening and Final Images usually sit here, which is what makes the weekly bookends recognisable.

sound bed: radiator knock, rain on the window, harbour cranes far off, noodle-shop extractor below


**The Harbor Streets** (`loc-harbor-street`)
type: exterior
description: Steep wet hills, neon over old brick, trams and the working port below.

story use: Transitions, pursuits, and any scene that needs the city to be a presence rather than a backdrop.

sound bed: rain on different surfaces, foghorns, tram hum, neon buzz, distant cranes


**Quiet broker lounge** (`loc-broker-lounge`)
type: interior
description: Midtown room where discretion is the product — ice, low voices, a door that seals out street rain.

story use: Jack is visible heat here. People talk about Midnight and bearer moves without shouting.

sound bed: soft synth undercurrent, ice in glass, low voices, door seal cutting off rain

sound cues: ice knock, door seal

**Dry-stack warehouse (Stacks edge)** (`loc-dry-warehouse`)
type: interior
description: Corrugated hold at the Stacks edge where Spectrum maps poorly and bodies can wait on a clock.

story use: Ren is held here. Meatspace captivity; Jack’s body in a place the ledger won’t save.

sound bed: corrugated metal, drip, distant forklift, wrong quiet in the hold

sound cues: metal drip, forklift distant

**Private rain pier** (`loc-rain-pier`)
type: exterior
description: Waterfront berth used for discreet boat moves when paper shouldn’t print a name.

story use: Certificate courier’s move window. Same clock as the warehouse threat.

sound bed: water slap, mooring lines, idling boat, distant foghorn

sound cues: mooring line, boat idle

## Scene Count Band

12–18 scenes