---
name: dedupe-idea-bank
description: Check new content ideas and vault notes for semantic duplicates, the same topic in different words, before they enter the Idea Bank or the vault. Use at factory Layer 1 intake and when merging research notes.
---

# Dedupe Idea Bank

## Objective

Kill true duplicates at intake: an idea that restates a Registry piece or an existing bank entry in new wording dies at entry, not at production.

## Required context

- The candidate idea or note, in its intended first-line or summary form.
- The factory Registry and Idea Bank (`10 Facebook Page/Content Factory/`), or the vault notes in scope.

## Workflow

1. Run a semantic similarity check (SemHash with local embeddings) of the candidate against the Registry and the open Idea Bank.
2. Read the closest matches yourself. Similarity is a pointer, not a verdict: same topic with a genuinely new angle is a rework candidate, not a duplicate.
3. Rule one of three ways: unique (enters the bank), duplicate (dies at entry, with the match cited), or same topic new angle (enters marked as a rework of the cited piece, and must beat it at the gate).
4. Log the ruling in the Idea Bank entry so the check is not repeated from scratch next time.

## Output standard

A ruling per candidate with the closest existing match cited, recorded in the Idea Bank.

## Guardrails

- Embeddings run locally; do not send bank or vault text to an outside embedding service.
- Never merge or delete vault notes on a similarity score alone. Note dedupe proposals go to the author.
- When in doubt between duplicate and new angle, mark it a rework and let the gate decide.

## References

- Upstream tool: MinishLab/semhash (MIT), https://github.com/MinishLab/semhash.
