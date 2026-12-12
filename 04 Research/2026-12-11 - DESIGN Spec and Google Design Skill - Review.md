# DESIGN.md Spec and Google Design Skill: Review

Status: **working**. Research note, advisory only. Nothing in here is canon and nothing was installed, copied, or run.
Date: 2026-12-11.
Requested by: Noa, after the @okapi_fukugyo post about Google's design kit for Muse. Read-only review. Noa's direction on scope: Purrnia first, then the other projects.

## Sources

- DESIGN.md spec: https://github.com/google-labs-code/design.md/blob/main/docs/spec.md
- DESIGN.md repo README: https://github.com/google-labs-code/design.md
- Worked example: https://github.com/google-labs-code/design.md/blob/main/examples/atmospheric-glass/DESIGN.md
- gemini-frontend-design skill: https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design (one file, SKILL.md)
- extract-design-md skill (skim only): https://github.com/google-labs-code/stitch-skills/tree/main/plugins/stitch-design/skills/extract-design-md
- Local comparison material: `taste.md` (repo root), `03 Context/STYLE-NOTES.md`, and the live page styles in `index.html` and `building-purrnia.html` in this repo.

## What each thing is, in plain words

**DESIGN.md** is a file format from Google Labs. One markdown file per project holds two layers. The first layer is machine-readable design tokens: exact values for colors, fonts, sizes, spacing, corner radius, and motion timing, written as YAML inside the file. The second layer is ordinary prose that explains why those values exist and how to use them. The idea is that any AI agent or tool that opens the project reads the same file and builds pages that match. The spec calls the tokens normative, meaning the numbers win when prose and numbers disagree.

**The Atmospheric Glass example** is a finished DESIGN.md for a weather app with a frosted glass look. It shows the format at full size: about fifty color tokens, six typography levels, component tokens for cards, buttons, and inputs, and prose sections under headings like Brand & Style, Colors, and Typography. It reads well, and it shows the cost: a complete file is long, and most of its length is token lists.

**gemini-frontend-design** is a single SKILL.md file from Google's Gemini demo lab. It is not code. It is a set of design instructions an agent reads before building a web page: how to pick a visual direction, how to handle type, heroes, imagery, and motion, what patterns to avoid, and a checklist to run before delivery. It was written for Gemini, but almost all of it is plain design advice that any agent can read.

**extract-design-md** is a skill from Google's Stitch project that works backwards: it reads an existing project's source code (React, Vue, plain HTML and CSS, and others) and writes a DESIGN.md from what it finds. It also has a live-URL mode that renders a page in a headless browser and reads the computed styles. For Purrnia the source mode is the relevant one, because the page source is already in this repo.

## What the DESIGN.md spec requires, section by section

A DESIGN.md file has YAML tokens either in front matter at the top or in fenced yaml blocks inside the matching prose sections. All blocks merge into one token tree, and each top-level key may appear only once in the whole file. Token values can reference other tokens with a curly brace path, such as `{colors.primary}`.

The token schema has seven groups:

- `colors`: any CSS color string. Hex is the recommended default. Groups can nest, for example `light` and `dark` sub-maps for themes.
- `typography`: per level, fontFamily, fontSize, fontWeight, lineHeight, letterSpacing, and optional font feature and variation settings.
- `rounded`: corner radius per scale level (xs, sm, md, lg, xl, full, or any names).
- `spacing`: dimensions or plain numbers per scale level, including things like column counts.
- `motion`: per named motion, a duration and delay in milliseconds and a CSS timing function.
- `components`: per component, a small set of properties (backgroundColor, textColor, typography, rounded, padding, size, height, width), with values that can reference other tokens. States like hover are separate entries with related names, such as `button-primary-hover`.
- Document level keys: `name`, optional `description`, optional `version` (currently the string "alpha"), and an `omitted` list that records which sections were left out on purpose, with reasons, so a linter does not flag them.

The prose body has ten sections, in a fixed order when present: Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Motion & Micro-interaction, Voice & Content Strategy, Components, and Do's and Don'ts. Two of these matter most for the comparison below. Voice & Content Strategy is prose only and covers tone, capitalization, terminology (one word per concept, with synonyms to avoid), button label grammar, empty and error state wording, and number and date formats. Do's and Don'ts is a short guardrail list.

Prose can point at other files with an external reference: an inline code span like `@components/button.html`, optionally with a `#fragment` naming a heading or element. References always resolve from the folder that holds the DESIGN.md. Tools that do not understand a reference must preserve it and carry on.

The repo also ships a CLI (installable from npm as `@google/design.md`) with three commands: `lint` (structure checks, broken token references, WCAG contrast ratios, reported as JSON), `diff` (token level changes between two versions of a file), and `export` (tokens out to Tailwind theme files or the standard tokens.json format). This review did not run any of it. The spec is labeled alpha, and the README says the format is a living document.

## gemini-frontend-design: technique inventory

The skill is organized as five parts. The transferable technique, grouped:

**Direction.** Commit to one clear visual point of view before building. Derive palette, contrast, and layout rhythm from the subject's real materials, environment, and audience instead of category defaults. It names two defaults models fall into (warm beige with terracotta, and dark slate with neon purple) and tells the agent to explore past them unless the brief asks for them. Keep desktop navigation on one compact line, with the brand wordmark visibly stronger than the menu links.

**Typography.** At most two font families per project. At most three font sizes across the body of a page, with headings, buttons, and labels separated by weight, family, and color rather than by extra sizes. The hero headline and the brand wordmark do not count against the three sizes. No text smaller than 13px above the fold. Body paragraphs and lists all at one consistent scale. Sentence case for labels. Body prose at most 65 characters per line. Tighten tracking on display type.

**The opening screen.** Match the opening to the format. News pages, dashboards, docs, and tools should open directly into live content, with no marketing hero in front. Pages that earn a hero should not use the common split template (headline and paragraph in a left column, media box on the right). Hero copy stays short: at most one or two lines of support text and one primary action, and no strip of stats along the bottom. It gives four sample hero compositions (centered monumental headline, full-bleed image takeover, layered depth behind a subject, wall-to-wall poster type) and says to adapt or invent, not assign by business type.

**Imagery and motion.** Generate one unique custom visual per item when imagery earns its place, matched to its container's aspect ratio, with consistent lighting and palette across a set. Keep interactive transitions brisk, roughly 140 to 240 milliseconds, ease-out, animating transform and opacity rather than layout properties. Honor `prefers-reduced-motion`. On utility pages, keep scrolling native.

**Avoid list.** No eyebrow or kicker labels above headings. No decorative chips, badges, or category tags. No decorative numbering on headings (01, 02) unless the steps are a real sequence. No fake live dots or scroll cues. At most one primary call to action per section, and mode or filter choices made with toggles, tabs, or radios rather than clusters of buttons. No cards nested inside cards. Copy rules: state what the thing does, cut filler words, lead headings with benefits, keep headlines whole, and avoid em dashes in generated copy (user-supplied text stays verbatim).

**Pre-delivery check.** Audit the page against every rule, then look at the rendered page: run a local server, screenshot desktop (opening screen and scrolled sections) and a 390 by 844 mobile view, check for collisions, overflow, and whether the visual direction survives to the footer, and fix problems in one focused pass.

What is Gemini-specific is small. The skill mentions an image tool named `generate_image`, and lists Tailwind `@theme` and `next/font` as options alongside plain CSS variables and `@font-face`. There are no Gemini API calls, no model settings, and nothing that only works inside Google's tooling. Read as text, it is a portable design brief with a few tool names left in.

## gemini-frontend-design: safety inventory

What the skill tells an agent to do, in full:

- Read the brief and design a page or site, writing project files (HTML, CSS, and by implication JS) in the project.
- Define theme tokens as CSS variables or a Tailwind theme.
- Generate images with an image generation tool if one is available, saving them inside the project with project-relative paths. If none is available, make inline SVG or CSS visuals or use assets the user supplied. It explicitly says never to guess external image URLs and never to hardcode machine-local file paths.
- Run a local dev or HTTP server and take desktop and mobile screenshots, when browser or screenshot tools are available, and inspect them.

What it does not contain: no shell commands, no install steps, no package downloads, no network calls, no deploy steps, no credentials, no instruction to contact any external service. It is one markdown file with no scripts and no referenced companion files. The folder contains only SKILL.md.

Conflicts with Noa's setup, if it were ever used as written:

- It assumes the agent builds and visually verifies pages in a working environment with a local server and screenshots. That fits the artifact and page workflow. It does not fit the key-gated PHP deploy flow on its own: the skill says nothing about deploying, and nothing in it interferes with the deployers. It would sit upstream of deployment, as build guidance only.
- Several of its hard bans fight Purrnia's current pages directly. The landing page opens sections with a Caveat eyebrow line, which the skill forbids. The Building Purrnia page uses uppercase micro-labels (`.section-label`, region framework labels), a hero badge, and many font sizes, all of which the skill forbids. Applying the skill literally to Purrnia would mean redesigning pages the authors already like. Its value here is selective, not wholesale.
- Its hero advice (monumental type, full-bleed takeovers) is written for marketing pages. Purrnia's register is gentle and small-scale. The direction and typography discipline transfer; the hero compositions mostly do not.
- One point of agreement worth noting: the skill bans em dashes in generated copy, which matches the house rule already in taste.md.

For extract-design-md, one safety note from the skim: its live-URL mode tells the agent to run a bundled script and, if puppeteer is missing, to install puppeteer with npm into a temporary directory (never into the user's project). Its source mode needs neither. If extraction is ever wanted for Purrnia, source mode on this repo is the clean path, and this review did the same job by hand for two files.

## Comparison: the spec against Purrnia's own stack

Purrnia already runs this pattern in three places, each holding a different third of what a DESIGN.md holds.

**taste.md** holds framing, names, people, and writing rules. It says how Purrnia is presented (a real place, told by its storytellers), the exact names (Meori, the Purr, the eight activity framework names), how characters are described (what they are, not what they are like, no role titles), and the Plain Account writing standard with worked examples of copy that passes and copy that fails. It also holds open questions that drafts must not quietly answer. In spec terms, taste.md is the Overview and Voice & Content Strategy sections, plus part of Do's and Don'ts, written better for this world than the spec's generic versions, because it carries rulings and examples instead of categories.

**STYLE-NOTES.md** holds dated rulings as they land: the simple-first storytelling rules, the plush art rule, the Neopets vibe anchor, the ban on payoff one-liners, and the Dec 11 correction that the characters are Meori, not plushies. The spec has no equivalent. A DESIGN.md is a snapshot of settled values; Style Notes is the record of how the values got settled, with dates and authorship. That record is worth more than the snapshot for a two-author world.

**The live CSS** holds the actual visual values, and this is where the gap shows. The values exist, but they live inside two page files, they are duplicated between them, and they have drifted:

- Both pages share the same core `:root` palette (cream `#faf5ec`, cream-deep `#f3ead8`, warm-orange `#e8944a`, moss-green `#7a9b6d`, sky-soft `#9bbcd4`, rose-soft `#e4a0a0`, earth-brown `#8b6f4e`, text-warm `#5a4332`, text-muted `#9a8574`). Building Purrnia adds nine more tokens the landing page does not have, including eight region accent colors (ember-amber `#d4883a`, lullaby-indigo `#7b8fb8`, terrace-gold `#c9a832`, canyon-rose `#c48a8a`, tundra-lilac `#a68ab8`, archive-emerald `#6a8a6a`, canopy-pink `#c49ab0`, bazaar-berry `#9a5a6a`).
- The three fonts are the same on both pages (Playfair Display, DM Sans, Caveat), but their jobs are swapped. On the landing page, Playfair sets the headings and Caveat is the accent voice. On Building Purrnia, Caveat sets the main headings and section titles, and Playfair appears as an italic subtitle and quote voice. A reader moving between the pages feels the same family and a different hierarchy.
- Motion is heavier on Building Purrnia (seven keyframe animations, a scroll reveal system, floating blobs, a fixed nav) than on the landing page (two keyframes, one entrance animation). Neither page declares a `prefers-reduced-motion` rule.
- The landing page CSS references a variable, `--ink-soft`, in the group scene caption, that is defined in neither page. The caption falls back to inherited color, so nothing looks broken, but the value the author intended is not the value in force. This is the kind of drift a token list exists to catch.

So, where they overlap: the spec's Voice & Content Strategy and Do's and Don'ts sections cover ground taste.md already covers, in less world-specific language. Where the spec adds something real: one normative, machine-readable list of the visual values (colors, type scale, spacing, radius, motion timing, component styles) that today can only be found by reading two stylesheets side by side; component tokens with named states; a linter that checks contrast ratios and broken references; and a diff command that shows what changed between two versions of the file. Where Noa's files do better: canon-adjacent rules (names, pronouns, framing), dated rulings with authorship, pass and fail examples, open questions held open on purpose, and the art rules (plush style, one design per character), which the spec has no section for beyond general Overview prose.

## Proposal sketch: a Purrnia DESIGN.md, if adopted

A sketch only, inside this note, as Noa asked. Not a new file. Tokens below are pulled from the live CSS named above.

Front matter tokens (abridged):

```yaml
---
version: alpha
name: Purrnia
description: Visual identity for the Purrnia site pages. Voice and story rules live in taste.md and 03 Context/STYLE-NOTES.md; this file holds visual values only.
colors:
  cream: "#faf5ec"
  cream-deep: "#f3ead8"
  warm-orange: "#e8944a"
  warm-orange-soft: "#f0b87a"
  moss-green: "#7a9b6d"
  sky-soft: "#9bbcd4"
  rose-soft: "#e4a0a0"
  earth-brown: "#8b6f4e"
  text-warm: "#5a4332"
  text-muted: "#9a8574"
  card-bg: "rgba(255, 252, 245, 0.78)"
  border-soft: "rgba(180, 150, 110, 0.18)"
  regions:
    ember-amber: "#d4883a"
    lullaby-indigo: "#7b8fb8"
    terrace-gold: "#c9a832"
    canyon-rose: "#c48a8a"
    tundra-lilac: "#a68ab8"
    archive-emerald: "#6a8a6a"
    canopy-pink: "#c49ab0"
    bazaar-berry: "#9a5a6a"
typography:
  display:
    fontFamily: Playfair Display
    fontWeight: 600
  body:
    fontFamily: DM Sans
    fontSize: 16px
    lineHeight: 1.7
  hand:
    fontFamily: Caveat
    fontWeight: 600
rounded:
  sm: 16px
  md: 20px
  lg: 22px
  xl: 28px
  full: 9999px
spacing:
  wrap-max: 1060px
  card-gap: 26px
  section-pad: 44px
motion:
  fade-slide-up:
    duration: 800ms
    timingFunction: ease
  hover-lift:
    duration: 250ms
    timingFunction: ease
  reveal:
    duration: 700ms
    timingFunction: ease
components:
  member-card:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.md}"
    padding: 24px
---
```

Prose sections, kept short and mostly pointing outward:

- **Overview**: two or three sentences on the look (warm cream ground, soft cards, one handwritten accent voice), sourced from the landing page as it stands.
- **Colors**: the palette with plain names and jobs, and a note that the region accent colors come from Building Purrnia and are working values, not settled canon (see open questions).
- **Typography**: the three families and their jobs, with the landing page hierarchy as the reference and the Building Purrnia swap recorded as a known difference to settle, not silently normalized.
- **Layout**: the 1060px wrap, card grids, generous padding.
- **Elevation & Depth**: soft brown-tinted shadows, low alpha, no hard drop shadows.
- **Shapes**: large radii everywhere, circles for portraits.
- **Motion & Micro-interaction**: entrance fade and slide, small hover lifts, nothing looping except the gentle bounce on door icons; plus a `prefers-reduced-motion` line the pages do not yet honor, flagged as a decision for the authors.
- **Voice & Content Strategy**: one short paragraph, then an external reference to `@taste.md` and the Style Notes, instead of copying their rules into a second home. The spec's reference syntax exists for exactly this.
- **Components**: member card, caretaker card, door link, region card, with the token values above.
- **Do's and Don'ts**: a short list drawn from what the pages already do and avoid (no pure white backgrounds, no sharp corners, no fourth font, no new accent color without adding it here first).

Sequence, per Noa's direction: Purrnia first, as a January build item alongside the Story Engine work. Origins Unknown second, since it has its own established look and the same drift risk across its report pages. The dashboards last, since they are single pages that change often and would benefit once the pattern is proven on two sites.

## Recommendation

**Adopt as-is**

- The spec's two-layer pattern for the Purrnia file: tokens as the normative values, prose as context. This is the one structural idea the current stack is missing, and it needs no modification to work for hand-built HTML and PHP pages.
- The external reference habit: a Purrnia DESIGN.md should point at taste.md and the Style Notes for voice, never duplicate them. Two files saying the same rule in different words is how drift starts.
- The gemini skill's pre-delivery visual check as a working practice (render the page, look at desktop and mobile screenshots, fix in one pass) for future page builds. As a habit, not as an installed skill.

**Adapt**

- Write the Purrnia DESIGN.md by hand from the live CSS, using the sketch above, in January. Skip the extract-design-md tool for this: two stylesheets are an afternoon of reading, the tool's live-URL mode involves running scripts and a temporary puppeteer install, and a hand-written file forces the drift questions (font hierarchy swap, region colors, the undefined variable) into the open where the authors can rule on them.
- Borrow three rules from gemini-frontend-design into the file's Do's and Don'ts, in Purrnia's own words: one consistent body text scale per page, transitions on transform and opacity with named properties, and a reduced motion rule once the authors decide it. Leave its hero compositions, eyebrow ban, and label rules behind; they fight the established Purrnia look, and the established look wins.
- Treat the design.md CLI as a later, optional step. If a second site adopts the format, the lint command's contrast checks and the diff command start paying for the install. For one hand-maintained file, reading is enough.

**Skip**

- Installing gemini-frontend-design as a skill. It is a demo repo file written for another agent's tooling, and its strongest rules conflict with pages the authors already like. Its useful content fits in the three borrowed rules above.
- The Atmospheric Glass example as any kind of visual direction. It is a format sample only. Its glass look has nothing to do with Purrnia.
- DESIGN.md files for Origins Unknown and the dashboards now. Noa's sequence is Purrnia first; the others follow only if the Purrnia file proves its worth in January building.

## Open questions for Noa

1. When the DESIGN.md tokens and a page's CSS disagree, the spec says the tokens win. Does that hold here, with the CSS changing only through the file, or is the file a record that follows the pages? The first is stricter and catches more drift; the second is less work.
2. The eight region accent colors in Building Purrnia's CSS: are they settled enough to write into a normative token list, and how do they sit with the vault's open question about Glow colors, which are still unassigned? This note does not merge the two; they may be different things, and only the authors can say.
3. Is the heading font swap between the two pages (Playfair leads on the landing page, Caveat leads on Building Purrnia) a deliberate difference between a story page and a work page, or drift to settle on one hierarchy?
4. Should the pages gain a `prefers-reduced-motion` rule? Building Purrnia moves a lot. The gemini skill and the spec's motion section both treat honoring it as standard practice.
5. Does the file live at the repo root next to taste.md, where both Muses already look first?
6. The landing page still carries an og:title that frames Purrnia as a world being built, which taste.md section 1 rules out. Separate from this review, but a Voice section in a DESIGN.md is the kind of check that would have caught it. Worth a fix on its own whenever the authors next touch the page.

## Addendum, 2026-12-11 (later the same day)

Noa directed the build the same evening: "Let's build this now as we go, just focusing on purrnia." DESIGN.md v1 is built and lives at the repo root, `DESIGN.md`, status working. It follows the sketch above, with two corrections from the live CSS itself: the Building Purrnia token surplus is twelve tokens, not nine as this note said (the three light variants and `card-hover` were undercounted here), and `card-bg` and `border-soft` carry different alpha values on the two pages (0.78/0.75 and 0.18/0.15), a disagreement this note missed. Both are recorded in the file's "Open, for the authors" section. Origins Unknown and the dashboards remain later, per Noa's sequence.
