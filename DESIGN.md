---
version: alpha
name: Purrnia
description: Visual identity for the Purrnia site pages. Voice and story rules live in taste.md and 03 Context/STYLE-NOTES.md; this file holds the visual values only.
colors:
  cream: "#faf5ec"
  cream-deep: "#f3ead8"
  warm-orange: "#e8944a"
  warm-orange-soft: "#f0b87a"
  warm-orange-deep: "#d4782a"
  moss-green: "#7a9b6d"
  moss-light: "#a8c99b"
  sky-soft: "#9bbcd4"
  sky-light: "#c8dde9"
  rose-soft: "#e4a0a0"
  rose-light: "#f0c8c8"
  earth-brown: "#8b6f4e"
  text-warm: "#5a4332"
  text-muted: "#9a8574"
  card-bg: "rgba(255, 252, 245, 0.78)"
  card-hover: "rgba(248, 235, 210, 0.9)"
  border-soft: "rgba(180, 150, 110, 0.18)"
  wash-accent: "rgba(232, 148, 74, 0.12)"
  white: "#ffffff"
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
    fontFamily: "Playfair Display"
    fontSize: "clamp(3.2rem, 9vw, 5.4rem)"
    fontWeight: 600
    lineHeight: 1.04
  display-hand:
    fontFamily: "Caveat"
    fontSize: "clamp(52px, 8vw, 96px)"
    fontWeight: 700
    lineHeight: 1.05
  heading:
    fontFamily: "Playfair Display"
    fontSize: "clamp(1.8rem, 5vw, 2.5rem)"
    fontWeight: 600
  heading-hand:
    fontFamily: "Caveat"
    fontSize: "clamp(36px, 5vw, 52px)"
    fontWeight: 600
  subtitle-serif:
    fontFamily: "Playfair Display"
    fontSize: "clamp(18px, 2.5vw, 24px)"
    fontWeight: 400
  hand-accent:
    fontFamily: "Caveat"
    fontSize: "1.35rem"
    fontWeight: 600
  body:
    fontFamily: "DM Sans"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.7
  body-light:
    fontFamily: "DM Sans"
    fontSize: "1.08rem"
    fontWeight: 300
    lineHeight: 1.75
  small:
    fontFamily: "DM Sans"
    fontSize: "0.9rem"
    fontWeight: 300
    lineHeight: 1.6
  label:
    fontFamily: "DM Sans"
    fontSize: "12px"
    fontWeight: 500
    letterSpacing: "3px"
rounded:
  xs: "14px"
  sm: "16px"
  md: "20px"
  lg: "22px"
  xl: "24px"
  xxl: "28px"
  pill: "32px"
  full: "9999px"
spacing:
  wrap-max: "1060px"
  content-max: "960px"
  page-gutter: "24px"
  card-gap: "26px"
  grid-gap: "16px"
  section-pad-top: "44px"
motion:
  fade-slide-up:
    duration: 800ms
    timingFunction: ease
  reveal:
    duration: 700ms
    timingFunction: ease
  hover-lift:
    duration: 250ms
    timingFunction: ease
  caption-swap:
    duration: 500ms
    timingFunction: ease
  gentle-bounce:
    duration: 3200ms
    timingFunction: ease-in-out
  sprite-cactus-bob:
    duration: 3200ms
    timingFunction: ease-in-out
  sprite-banana-wiggle:
    duration: 2800ms
    timingFunction: ease-in-out
  sprite-ghost-float:
    duration: 4800ms
    timingFunction: ease-in-out
  sprite-bob-soft:
    duration: "3600ms to 5000ms, set per character"
    timingFunction: ease-in-out
  sprite-bob-tiny:
    duration: "4800ms to 5400ms, set per character"
    timingFunction: ease-in-out
  sprite-sway:
    duration: "3900ms to 4600ms, set per character"
    timingFunction: ease-in-out
  sprite-happy-sway:
    duration: 3600ms
    timingFunction: ease-in-out
  sprite-slow-sway:
    duration: 5500ms
    timingFunction: ease-in-out
components:
  member-card:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.md}"
    padding: "24px 20px 20px"
  caretaker-card:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.lg}"
    padding: "34px 28px 30px"
  door-link:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.md}"
    padding: "28px 26px 24px"
  door-link-hover:
    backgroundColor: "{colors.card-hover}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.md}"
  region-card:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.md}"
    padding: "28px 20px 24px"
  character-card:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.md}"
    padding: "28px 20px 24px"
  framework-pill:
    backgroundColor: "{colors.card-bg}"
    textColor: "{colors.text-warm}"
    rounded: "{rounded.sm}"
    padding: "20px 16px"
  cta-button:
    backgroundColor: "{colors.warm-orange}"
    textColor: "{colors.white}"
    rounded: "{rounded.xxl}"
    padding: "14px 36px"
  group-scene-frame:
    backgroundColor: "{colors.card-bg}"
    rounded: "{rounded.xxl}"
    padding: "14px"
---

# Purrnia DESIGN.md

Status: **working**. Authors: Noa and Brut. Created 2026-12-11.
Built by hand from the live CSS of `index.html` (the landing page) and
`building-purrnia.html` (Building Purrnia), following the Google DESIGN.md
spec as graded in `04 Research/2026-12-11 - DESIGN Spec and Google Design
Skill - Review.md`. Every value above was pulled from those two files.
Nothing was invented.

This file grows as we go. Values the two pages agree on are recorded plain.
Values only one page has are recorded with their source page named in the
prose below. Values the pages disagree on are **not** settled here; they are
listed in "Open, for the authors" at the end, and tokens touched by a
disagreement are marked open. Open tokens are working values, not settled
ones, until Noa or Brut rules.

Sources for tokens: a token with no source named in the prose is on both
pages with the same value. "Landing page" means `index.html`. "Building
Purrnia" means `building-purrnia.html`.

## Overview

Purrnia's pages sit on a warm cream ground with soft translucent cards,
large rounded corners, brown-tinted shadows, and three typefaces: a serif
for display, a clean sans for reading, and a handwritten face for the
world's own voice. The look is gentle and small-scale. Nothing is sharp,
pure white, or loud. The pages should feel like the world they describe:
warm, tended, and a little bit magical.

## Colors

The core palette is shared by both pages:

- `cream` and `cream-deep`: the page ground and its deeper step, used for
  portrait rings and quiet fills.
- `warm-orange`, `warm-orange-soft`, `warm-orange-deep`: the accent family.
  Warm orange carries links' hover states, role lines, icons, and buttons.
  Warm-orange-deep appears only in Building Purrnia's button gradients.
- `moss-green`, `sky-soft`, `rose-soft`: soft secondary colors for washes,
  glows, and gentle contrast.
- `earth-brown`: the shadow color's base and a quiet text color for links.
- `text-warm`: body text. `text-muted`: captions, descriptions, footer.
- `card-bg`, `border-soft`, `wash-accent`: the card surface, the card edge,
  and the faintest orange wash behind badges and quotes.

Building Purrnia only: `moss-light`, `sky-light`, and `rose-light` (paler
steps of the three secondary colors), and `card-hover` (the warmer card
surface on hover; the landing page uses a near-identical hover value,
`rgba(248, 235, 210, 0.92)`, on its door links only).

The eight region accent colors under `colors.regions` exist only in
Building Purrnia's CSS, where each region card carries one. They are
recorded here because the file should hold every value in force, but they
are working values, not settled ones. See "Open, for the authors."

Two shared tokens carry different values on the two pages: `card-bg`
(alpha 0.78 on the landing page, 0.75 on Building Purrnia) and
`border-soft` (alpha 0.18 on the landing page, 0.15 on Building Purrnia).
The token list above uses the landing page values. The disagreement is
recorded in "Open, for the authors," not resolved here.

## Typography

Three families, loaded from Google Fonts on both pages: Playfair Display
(400 to 600, plus italic), DM Sans (300 to 600, plus italic), and Caveat
(400 to 700).

- DM Sans is the reading face on both pages: body text, descriptions,
  labels. This is settled and shared.
- The display and heading jobs are **swapped** between the pages. On the
  landing page, Playfair Display sets the main title and section headings
  (`display`, `heading`), and Caveat is the accent voice: eyebrows,
  taglines, role lines, captions (`hand-accent`). On Building Purrnia,
  Caveat sets the main title and section titles (`display-hand`,
  `heading-hand`), DM Sans sets the small uppercase section labels
  (`label`), and Playfair appears as an italic subtitle and quote voice
  (`subtitle-serif`). Both hierarchies are recorded in the tokens. Which
  one leads is an open question for the authors, not a decision this file
  makes.
- Body sizes in force: `body` at 16px/1.7, the landing page's lighter
  `body-light` for ledes and card text, and `small` for member card text.

## Layout

- The landing page wraps content at `wrap-max` (1060px) with a 24px
  gutter. Building Purrnia's grids sit at `content-max` (960px) and
  narrower.
- Cards live in auto-fit grids: caretakers and new faces at `card-gap`
  (26px), the cast at 20px, Building Purrnia's region, character, and
  location grids at `grid-gap` (16px).
- Section rhythm differs by page: the landing page uses `section-pad-top`
  (44px) with content following; Building Purrnia pads sections 80px top
  and 100px bottom. Recorded as a difference in "Open, for the authors."

## Elevation & Depth

Shadows are soft, brown-tinted, and low. In force today: member cards at
`0 8px 24px rgba(139, 111, 78, 0.07)`, caretaker cards at
`0 10px 30px rgba(139, 111, 78, 0.08)`, the group scene frame at
`0 14px 34px rgba(139, 111, 78, 0.14)`, portraits ringed with a solid
`cream-deep` border (3px on member cards, 4px on caretaker cards) over a
small soft shadow. Hover states lift cards a few pixels and deepen the
shadow slightly. No hard drop shadows, no black shadows, no sharp edges.

## Shapes

Large radii everywhere. In force: `xs` 14px (theme rows), `sm` 16px
(pills, location cards), `md` 20px (most cards), `lg` 22px (caretaker
cards, the map), `xl` 24px (Building Purrnia's art card), `xxl` 28px
(group scene frame, call-to-action card), `pill` 32px (buttons), and
`full` for portraits, which are always circles.

## Motion & Micro-interaction

- Entrances: `fade-slide-up` (800ms ease on the landing page; Building
  Purrnia runs the same keyframes at 1000ms ease-out with staggered
  delays), and Building Purrnia's scroll `reveal` (700ms ease).
- Hovers: `hover-lift` at 250ms ease on the landing page's door links;
  Building Purrnia's cards transition at 300 to 400ms ease.
- Ambient loops: the door icons' `gentle-bounce` (3.2s ease-in-out,
  infinite; 2.5s on Building Purrnia's scroll indicator), and Building
  Purrnia's floating blobs, drifting paws, glow pulse, and shimmer
  keyframes, whose durations are set per element in the page.
- Reduced motion: the landing page declares a `prefers-reduced-motion`
  rule that stills its portrait sprite animations, and Building Purrnia's
  Sprite Test section stills its sprites the same way. The rest of both
  pages' motion is not covered yet; see open item 7.
- Portrait sprites (settled for the landing page, 2026-12-11, working):
  every portrait on the landing page loops a small idle animation,
  transform only, ease-in-out, infinite. Noa approved the Building
  Purrnia test ("That looks very good") and directed it onto the landing
  page for all the characters ("do that for all the plushies on the other
  page, the simpler one, that's the one I want to use to build"), then
  added the Caretakers by name ("Make peanut mow and watermelon mow move
  for sure"). The pattern covers all thirteen portraits on the page, the
  eleven Meori and the two Caretakers alike. Tokens in use, by character:
  Cactus, sprite-cactus-bob, 3.2s, bob to -3px. Banana,
  sprite-banana-wiggle, 2.8s, rotate to 4deg with a 3px lift. Ghost,
  sprite-ghost-float, 4.8s, float from 5px to -11px, the biggest movement
  on the page. Watermelon Mow, sprite-bob-soft, 4.2s, bob to -4px. Peanut
  Mow, sprite-bob-tiny, 4.8s, bob to -2px. Mr. Meow, sprite-bob-soft,
  4.4s. Mrs. Meow, sprite-bob-tiny, 5.2s, the calmest and smallest of the
  cast. Angus, sprite-sway, 4.6s, rotate to 2deg with a 2px lift.
  Templeton, sprite-happy-sway, 3.6s, rotate to 2.5deg with a 3px lift.
  Maya, sprite-bob-soft, 5.0s. Garro, sprite-slow-sway, 5.5s, rotate to
  1.5deg, the slowest. Tony, sprite-bob-tiny, 5.4s. Brappie, sprite-sway,
  3.9s. Durations differ on purpose so the grids do not move in lockstep.
  The Building Purrnia Sprite Test section stays in place as the test
  that proved the pattern.

## Voice & Content Strategy

Voice, names, framing, and writing rules live in `@taste.md`. Read it
before writing any Purrnia copy; this file does not repeat it.

Dated style rulings as they land, including the simple-first storytelling
rules and the plush art rule, live in `@03 Context/STYLE-NOTES.md`. Read
it before writing any Purrnia story, page, or caption.

This file holds visual values only. When copy and this file seem to
conflict, the copy rules in those two files win; when visuals are the
question, this file is the record.

## Components

Tokens for the components in force are in the front matter. Notes:

- **Member card** (landing page cast grid): translucent card, circular
  portrait with a 3px `cream-deep` ring, Playfair name, Caveat role line
  in warm orange, small light body text.
- **Caretaker card** (landing page): the larger card, 4px portrait ring,
  more padding, same voice. The new-faces character cards reuse this card.
- **Door link** (landing page): a card that is a link, with a gently
  bouncing icon, a Playfair title, and a Caveat "go" line. Hover lifts it
  5px and warms the surface to `card-hover`.
- **Region card** (Building Purrnia): card with a soft glow blob in the
  region's accent color, a Caveat name, an uppercase framework label, and
  small muted text.
- **Character card** (Building Purrnia): card with a glow, a large emoji,
  a Caveat name, an uppercase species line, and a role line.
- **Framework pill** (Building Purrnia): the smallest card, `sm` radius.
- **CTA button** (Building Purrnia): warm orange gradient to
  `warm-orange-deep`, white text, pill-shaped. Set in Caveat on the hero
  button and DM Sans on the closing button; that difference is in force,
  not endorsed.
- **Group scene frame** (landing page): a padded `xxl` card, tilted 0.4
  degrees, with a dashed warm-orange inner border.

## Do's and Don'ts

Do:

- Build every new or changed Purrnia page against the tokens in this
  file, and add any new value here first, with its source.
- Keep one consistent body text scale on a page. (Adopted 2026-12-11
  from the Google design kit review.)
- Animate transitions on transform and opacity, with the transition
  named, not on layout properties. (Adopted 2026-12-11 from the Google
  design kit review.)
- Honor `prefers-reduced-motion`: when a reader asks their device for
  reduced motion, entrances and loops settle. (Adopted 2026-12-11 from
  the Google design kit review; the landing page's portrait sprites and
  Building Purrnia's Sprite Test section honor it now, the rest is still
  open, see "Open, for the authors.")
- Draw every character in the plush art style, background figures
  included. One design per character, kept.

Don't:

- Do not call a character a plushie in world-facing copy. They are
  Meori, the people of Purrnia. Plush is the art style and the real toys
  at home, never what a character is.
- Do not use em dashes in public copy. Use commas, colons, or periods.
- Do not put a page on a pure white or cold gray ground. The ground is
  `cream`.
- Do not add a fourth typeface, a sharp corner, or a new accent color
  without adding it to this file first.

## How this file is used

- New or changed Purrnia pages are built against this file. Before
  building, read this file, `@taste.md`, and `@03 Context/STYLE-NOTES.md`.
- Proposed rule, status working, the authors can overrule it: when a page
  and this file disagree, the disagreement gets flagged to the authors,
  not silently resolved in either direction. The file does not quietly
  rewrite the pages, and a page does not quietly rewrite the file. Either
  side changes only on an author's say-so, and the change is recorded.
- Pre-delivery check for any page build: render the page and look at it,
  desktop and a phone-sized view, opening screen and scrolled sections,
  checking for collisions, overflow, and whether the look in this file
  survives to the footer. Fix what the check finds in one focused pass
  before calling the page done.

## Open, for the authors

Nothing in this section is settled. Each item is a real disagreement or
gap in the live CSS, recorded so it can be ruled on, not smoothed over.

1. **Heading font jobs are swapped.** Playfair Display leads on the
   landing page; Caveat leads on Building Purrnia, with Playfair as its
   italic subtitle voice. One hierarchy for both pages, or a deliberate
   difference between a story page and a work page?
2. **The eight region accent colors** (`colors.regions`) exist only in
   Building Purrnia. Are they settled enough to be normative? And how do
   they sit with the Glow colors, which are still unassigned in the
   vault? This file does not merge the two lists.
3. **Twelve Building Purrnia tokens have no landing page counterpart:**
   the eight region colors, plus `moss-light`, `sky-light`, `rose-light`,
   and `card-hover`. They are in force on one page only. (The review note
   said nine; the CSS itself carries twelve. The CSS wins.)
4. **Two shared tokens carry two values each.** `card-bg` is alpha 0.78
   on the landing page and 0.75 on Building Purrnia. `border-soft` is
   alpha 0.18 on the landing page and 0.15 on Building Purrnia. The token
   list uses the landing page values until the authors rule.
5. **An undefined variable.** The landing page's group scene caption
   references `--ink-soft`, which is defined on neither page. The caption
   currently falls back to inherited color. What color was intended?
6. **Section padding differs.** 44px top on the landing page; 80px top
   and 100px bottom on Building Purrnia.
7. **Reduced motion is partly honored.** The landing page now stills
   its thirteen portrait sprite animations under
   `prefers-reduced-motion`, and Building Purrnia's Sprite Test section
   stills its three sprites. The rest is still open: Building Purrnia
   moves a lot (floating blobs, drifting paws, pulsing glows, a bouncing
   scroll indicator), and both pages run entrance animations that do not
   settle. Which of those loops settle next is still the authors' call.
8. **Which side wins, long term.** The Google spec says tokens win over
   pages. This file proposes the flag-it rule in "How this file is used"
   instead. The authors can overrule either way.
