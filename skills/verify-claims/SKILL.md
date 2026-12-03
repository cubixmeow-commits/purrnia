---
name: verify-claims
description: Verify factual claims in a draft, card, or report against primary and official sources, and label each claim with the factory's scorecard. Use before any public piece ships and for Report research on the public site.
---

# Verify Claims

## Objective

Every load-bearing claim in a piece carries a verdict backed by a source the reader could check: accurate, overstated, misleading, hype, or their words (a claim reported as someone's claim, not endorsed).

## Required context

- The draft or card under review, with its claims identified.
- The sources already attached to its Research Card, if one exists.

## Workflow

1. List the claims that carry the piece: dates, names, numbers, quotations, and any "first" or "only" assertion.
2. Check each against the strongest available source, preferring primary and official sources over summaries. Cross-check key claims across two sources where they exist.
3. Check artifacts as claims too: a date, label, or detail visible in a generated image or graphic is a claim and gets the same verdict.
4. Assign each claim its scorecard label. Anything overstated or worse gets rewritten to what the source supports, or cut.
5. Record the verdicts and sources on the piece's Research Card or in its bank file.

## Output standard

A claim list with a label and a source per claim, and a draft whose surviving claims all read accurate or their words.

## Guardrails

- A claim that cannot be verified is labeled unverified and either softened to what is known or removed; it never ships as fact.
- Do not quote copyrighted text beyond short attributed excerpts.
- Verification judges the claim, not the topic. A true claim about a weak topic still fails the content gate on interest, not accuracy.

## References

- Upstream method: daymade/claude-code-skills (MIT), https://github.com/daymade/claude-code-skills — its `fact-checker` and `deep-research` skills only; the rest of that pack is not adopted.
- The scorecard labels come from the vault's Content Factory (`10 Facebook Page/Content Factory/`), which governs their use.
