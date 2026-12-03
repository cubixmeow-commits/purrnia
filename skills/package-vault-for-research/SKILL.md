---
name: package-vault-for-research
description: Pack vault material into a single AI-readable file for a research run, structure-analysis pass, or outside review. Use when an analysis needs a defined slice of the vault in one document.
---

# Package Vault for Research

## Objective

Produce one packed file covering exactly the vault slice a task needs, with token counts visible, and with a secret check run before the package leaves this machine.

## Required context

- The task the package serves and the folders or notes in scope.
- Confirmation of where the package will be used (this machine, a subagent, or an outside reviewer named by the author).

## Workflow

1. Scope the pack to the task. Whole-vault packs are a last resort; a named slice is the default.
2. Run Repomix with its Secretlint secret detection enabled, always. Read the secret report before anything else.
3. If the scan flags anything, stop. Show the author what was flagged and let him decide; never clean and re-run silently.
4. Keep the package in the task's working files, not in the vault, unless the author asks for it to be kept.

## Output standard

A single packed file (XML or markdown) with per-file token counts, a clean secret scan on record, and a stated scope.

## Guardrails

- Never pack a repository or folder that holds key files (the agent-mow-toolkit key files are the standing example) without the secret check, and never pack them for an outside destination at all.
- A package is a copy of vault content: it inherits the vault's privacy. It goes only where the author approved.
- Packing does not change any note's status or authority.

## References

- Upstream tool: yamadashy/repomix (MIT), https://github.com/yamadashy/repomix.
