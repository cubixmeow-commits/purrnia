---
name: run-story-continuity-engine
description: "Run deterministic continuity checks over story material: characters acting after their death or exit, payoffs landing before their setups, and stale character knowledge. Use for Book One continuity passes alongside the vault's QA log and who-knows-what-when matrix."
---

# Run Story Continuity Engine

## Objective

Catch mechanical continuity breaks that prose reading misses, and log them as QA findings for the author to rule on, never as silent fixes.

## Required context

- The story material in scope (scene cards, dossiers, compiled notes) and its status labels.
- `07 QA/` contradiction log and the Story Development System's who-knows-what-when matrix, when they exist for the material.

## Workflow

0. Pre-flight: enumerate the artifacts the checks need (scene cards, dossiers, thread ledger, who-knows-what-when matrix, integration register). Any artifact that does not exist, or exists only as a blank template, is itself a structural finding. State plainly which checks are therefore not runnable, and run the rest against the closest compiled material, labeled as a proxy run.
1. Use the story-skills continuity approach (and its `story` CLI where practical) to scan for: a character appearing after their established death or exit, a payoff occurring before its setup, and knowledge a character uses before they could have learned it.
2. Cross-check each hit against the vault's own records before reporting it. A hit that the vault already carries as an open item is a confirmation, not a new finding.
3. Write findings into `07 QA/` in the log's existing format when the run is authorized to write; on a read-only run, return the findings as a report instead. Each finding carries the two passages or notes that conflict and their statuses.
4. Leave every resolution to the author. Present findings grouped: new breaks, confirmations of open items, and likely false positives with the reason.

## Output standard

A QA entry per verified finding, citing both sides of the conflict, plus a short summary for the author separating new breaks from known open items.

## Guardrails

- Never resolve a contradiction just to make the scan clean. Unresolved is a valid state.
- Never use the upstream hosted app (Plothold); skills and CLI only, canon stays in this vault.
- This engine checks mechanics, not quality. It does not judge scenes; `check-story-continuity` and the author's sessions do that.

## References

- Upstream method: danjdewhurst/story-skills (MIT), https://github.com/danjdewhurst/story-skills — especially `revision-continuity` and `series-continuity`.
- Pairs with `check-story-continuity` (the vault's own audit) and the Story Development System in `02 Story/Systems/`.
