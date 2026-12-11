# Purrnia Story Engine: Design Draft

Status: proposed. Date: 2026-12-10. Authors: Noa and Brut to rule on.
This is a design document, not a skill and not canon. Nothing here is built
yet. It exists so Noa and Brut can mark it up before January building.

## Where this came from

On 2026-12-10, Noa asked for a system, "kind of like the POV skill, that
does a bunch of different analyses of like story writing skills and and
the environment, and consistently builds really good high quality stories
that we use to build out the world."

The POV skill he means is the POV Campaign Engine, assessed 2026-11-19:
research builds a verified substrate, that becomes a board (locations,
actors, artifacts, ticking clocks), then a scene ladder, and every scene
has to pass a test or it gets cut. Structure cold first, voice hot after.

The same day showed why Purrnia needs its own version. The first two
adventure runs were good in content but the quality depended on Noa
catching things after the fact: confusing writing, lyrical compression,
poster payoff lines, one human-like background figure. The system should
catch those things before Noa ever sees a page.

## What the engine is, in one paragraph

A pipeline that turns the vault into a story, in stages, with each stage
written down before the next one starts. It reads what is true in Purrnia
right now, runs separate analyses on the character, the place, the story
shape, and the continuity, turns those analyses into a board and a scene
ladder, writes the story plain, checks it through fixed gates, and ends by
saying what it added to the world. Every correction Noa or Brut makes goes
back into the Style Notes the same day, so the engine gets better every
time it is used.

## The pipeline

### Stage 0. The substrate

The POV engine reads verified facts. Ours reads the vault.

- `03 Context/CURRENT.md`, `RULES.md`, and `STYLE-NOTES.md` (Style Notes
  wins where it disagrees with older documents).
- `taste.md` at the repo root.
- `02 Story/Cast.md` and the notes for the characters and places the run
  touches.
- Only the world notes the run actually touches, not the whole vault.

Every fact the run uses is labeled the way the vault labels things:
established, working, proposed, unresolved, or rejected. The substrate
note lists what the run is allowed to treat as true, and what is still
open. Nothing invented at this stage. If the run needs a fact that is not
in the vault, that is an open question for the authors, not a gap the
engine fills quietly.

### Stage 1. The analyses

This is the part Noa named, and it is the heart of the machine. Five
separate analyses, each written as its own short note before any story
is drafted. Separate on purpose: a checker that reads the other
analyses first stops being independent. (Blind-first rule, AGENTS.md.)

1. **Seed analysis.** What is this story growing from? Either a real
   day translated the way the adventure exercise does it (feeling first,
   then mechanism, then Purrnia form), or a seed grown from the world
   itself (a place, a custom, a character's open question). The analysis
   names the feeling in one plain sentence, the mechanism that makes it
   run, and what Purrnia form it will take. If the seed is a real event,
   the conversion map stays in the private note only, never on the page.
2. **Character analysis.** Who is this character in daily life? What
   they do every morning, what they want, what they are bad at, what
   they carry in their pocket, who they know. What this run is testing
   about them, in one or two lines, answered by action, not adjectives.
   Cactus got good because the run found his Dawn Round and his old
   notebook. That should not be luck. Descriptions say what a character
   is, not forced traits.
3. **Environment analysis.** The land as a working place. Weather,
   shops, food, customs, dailies, what things cost, what breaks, what
   everyone complains about. Saltwhistle worked because the waterline
   rule made the whole market run on one clear mechanism. Every run
   should find its place's one clear mechanism and name it.
4. **Story craft analysis.** Which simple story shapes fit this
   character in this place? An errand, a mistake, a visitor, a lost
   thing, a small celebration. What the reader knows and when. Which
   scene does what, and what would make a scene filler. This is the POV
   engine's discipline in cozy clothes: the reader may only know what
   the story has shown them so far.
5. **Continuity analysis.** What would this story add to the world?
   What might it contradict? What does it touch that is still open for
   Noa and Brut to rule on (a home region, a Glow color, the Purr's
   limits, death and the afterlife)? Anything the run proposes is
   flagged as a candidate, never quietly settled.

Each analysis is short, plain, and written before the story. If an
analysis is thin, that is information: the run is not ready, or the
seed is wrong.

### Stage 2. The board

The analyses become a board, one page, before any scene is written:

- The place, with its look, weather, and regulars.
- The neighbors in the story, each with one line about what they want.
- The named items: the tin, the lamp, the stamp card, the thing to be
  kept, given, traded, or saved.
- The daily ritual the story hangs on.
- The small clock: frost in nine days, tea at noon, a stall that closes
  at dusk. Something with a real edge, at Purrnia's scale.
- The thing wanted, in plain words. An errand, a fix, a goodbye.

If a board item has no name, it gets one, or it gets cut. Everything
has a name is a vibe rule and a board rule at once.

### Stage 3. The scene ladder

Six scenes is the default shape, one emotional beat each, inherited
from the adventure exercise:

1. Opening image. Time and place first, the character in an ordinary
   ritual.
2. Disturbance. The spine event arrives in its Purrnia form.
3. Far seeing or journey. The character goes or looks. Their gift gets
   them there; it does not solve it.
4. The complication with a face. A person, creature, or object that
   makes the mechanism personal.
5. Choice. The character could take the easy, loud, or magical way out,
   and does the truer, smaller thing instead.
6. Tending, and then stop. The problem may not be all the way fixed.
   People do the next small useful thing, eat something, go home, or go
   to sleep. End on a small clear action or a plain fact. No payoff
   line.

Each scene is specified before prose: where, who, what happens, what
changes, what the reader learns. Then the cut test, cozy version: a
scene earns its place if someone does something, learns something, or
the reader sees a new part of the world. Otherwise it is filler and
gets cut. This is the POV engine's escalation test, translated: collapse
an illusion, increase uncertainty, narrow the geography, or introduce
an information bottleneck becomes, at Purrnia's scale, do something,
learn something, show something new.

### Stage 4. The writing

Plain style from the Style Notes, which is required reading before any
run. Short sentences, one thing per sentence, everything introduced
plainly the first time, cause and effect said out loud, feelings named
simply. If a sentence needs a second read, rewrite it. If a beat is
confusing even when plain, simplify the beat. Style grows later, on
purpose, run by run. It never creeps in by accident.

### Stage 5. The gates

Every story passes the same checks, every time, before it ships:

- **One-read test.** A first-time reader who knows nothing about
  Purrnia understands every beat on one read, on a phone, on a work
  break. Any beat where you stop and work out who, where, when, or
  why gets rewritten or simplified.
- **Aphorism scrub.** No poster lines, no parallel contrast one-liners,
  no sentence whose job is to sound wise. The 2026-12-10 scrub caught
  81 lines across two pages, which says this gate pays for itself.
  If a line feels quotable, that is the warning sign.
- **Plushie check.** Everyone in the art is a plushie, always,
  background included. One consistent plush design per character,
  held across scenes. Visually checked before shipping.
- **Continuity check.** The draft is read against the substrate note
  and the continuity analysis. Nothing new is quietly settled. New
  candidates are listed, not smuggled in.
- **Blind reader pass.** A reader who has never seen Purrnia and has
  not read the analyses flags anything confusing. This is the POV
  engine's information-gating discipline: the check works because the
  reader only knows what the story showed them.

A story that fails a gate goes back to the stage that failed, not
forward with a patch. The gate that caught it is recorded in the
session note.

### Stage 6. The loop

Every run ends with three things:

1. **What it added to the world.** Places, customs, creatures, items,
   sayings, flagged as candidates for Noa and Brut to keep, change, or
   drop.
2. **What worked and what did not.** An honest review, in the session
   note. A run that only praises itself taught nothing.
3. **What changed in the machine.** Corrections from Noa and Brut go
   into Style Notes the same day. A gate that caught something real
   stays. A stage that produced nothing useful gets cut or rewritten.
   The evals design (`04 Research/2026-12-09 - Skill Evals Design.md`)
   is how this gets proved in January: pass/fail evals per stage,
   blind ablation of the engine against the bare adventure exercise,
   and the papercut loop for every snag.

## How it relates to what already exists

- **The character adventure exercise** (`skills/character-adventure-exercise/`)
  is the engine's first working version. It already has the workflow,
  the style rules, the plushie rule, the PHP shipping rule, and two
  live runs. The engine does not replace it; it grows out of it. The
  exercise becomes the engine's run format, with the analyses, board,
  ladder, and gates added in front of and behind the writing.
- **The POV Campaign Engine** is the model for structure: substrate,
  board, ladder, cut test, structure cold first, voice hot after. The
  Purrnia engine keeps the shape and changes the content: verified
  real events become vault canon, information gating becomes the
  one-read test, escalation becomes do/learn/show.
- **The skill evals design** is the proof rig. The engine is built to
  be tested, not just to read well.
- **The learning loop** keeps feeding it: new craft and research finds
  get graded first, and only grafted on Noa's pick.

## Open questions for Noa and Brut

These are the decisions the design needs before building. They are
questions, not assumptions.

1. **What does "high quality" mean, in your words?** Today we heard:
   makes sense, simple, plush, Neopets feel, no AI tells. What else is
   in there? Is it warmth? Is it a story Brut would want to re-read?
   Is it that a child could follow it and an adult still enjoys it?
   The gates can only check what we can name.
2. **Invent from the world, or keep translating real days?** The
   exercise's trick is translating a real day. The engine can also grow
   seeds from the world itself: a place, a custom, a character's open
   question. Both, in some mix, or one as the default? This decides
   what the seed analysis looks like.
3. **How much structure before prose?** Five analyses, a board, and a
   ladder is a lot of paper before a single story sentence. Is that
   the point (quality comes from the paper), or should a small run
   skip stages? A short run might use three analyses and a four-scene
   ladder. Where is the line?
4. **Who runs the blind reader pass?** A real fresh reader is best.
   Brut is close to the work now. Is there someone else, or does the
   pass run as a separate agent that has never seen the vault?
5. **What does the engine owe the world per run?** Every run adds
   candidates. How many is too many? Should a run aim to add two or
   three small things, or is whatever the story needs fine?
6. **Cadence.** Runs happen when an author asks, as the exercise says.
   Does the engine change that, or does it stay on demand?

## Build plan

December is preparation, per Noa's 2026-12-07 call. So: design now,
build in January.

1. **Now:** this design draft, marked up by Noa and Brut. Open
   questions answered in chat or in the margins.
2. **January, first:** one prototype run through the full pipeline,
   on a character and place the authors pick, compared against a run
   of the bare adventure exercise. Blind read of both.
3. **January, second:** fold what the prototype teaches into a skill
   in `skills/`, with the evals design as its test rig. The adventure
   exercise skill becomes the run format inside it, not a separate
   thing.
4. **After that:** runs use the engine. Every correction still goes
   into Style Notes the same day. The engine is never finished; it is
   maintained, run by run.

## What this design deliberately does not do

- It does not settle canon. Everything a run produces is proposed.
  Open questions stay open until the authors rule.
- It does not promise a cadence. Runs happen when the authors ask.
- It does not copy Neopets. The vibe is the anchor; names, species,
  lands, items, art, and text are Purrnia's own.
- It does not let style get ahead of clarity. Simple first, always.
  Style grows later, on purpose.
- It does not hide its work. Every stage writes its note down, so the
  authors can see where a story came from and where it went wrong.

## Decisions, 2026-12-10 evening (Noa)

- **A mix of both seed sources.** Real life events keep translating
  into Purrnia, and the world also grows stories from itself. The mix
  gets worked out as we go. Noa's words: "we will use the real life
  events to build out Purrnia as we go."
- **The cast comes from a picture.** Noa is sending a picture of about
  fifteen plushies. Those plushies will be the characters we build.
  Each one gets built out one at a time through the engine: character
  analysis first, then stories, with real days supplying the events.
  Character descriptions say what each one is; no forced traits, no
  role titles. The authors name and rule on every character.
