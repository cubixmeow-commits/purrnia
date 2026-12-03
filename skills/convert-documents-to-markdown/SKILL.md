---
name: convert-documents-to-markdown
description: Convert documents the author hands over (PDF, Word, PowerPoint, Excel, EPUB, images, audio) into clean markdown for research intake and the factory's primary-texts shelf. Use when source material arrives as a file rather than vault text.
---

# Convert Documents to Markdown

## Objective

Turn an incoming document into readable markdown that preserves headings, lists, and tables, in one local step, so the material can be researched, quoted accurately, and filed.

## Required context

- The source file and its location.
- The destination: research note, factory primary-texts shelf, or session note.

## Workflow

1. Convert locally with MarkItDown (`markitdown` CLI or Python API). Local conversion only; do not use its Azure or OpenAI cloud paths.
2. Read the output back and spot-check headings, tables, and any passage the task depends on against the original.
3. If fidelity is not enough (scanned pages, complex layout, formulas), escalate to Docling for that document and say why.
4. File the markdown with the source filename, format, and conversion date noted at the top.

## Output standard

A markdown file whose structure matches the source, verified by a read-back spot check, with provenance noted.

## Guardrails

- Conversion is intake, not canon. Converted research stays advisory until the author rules.
- Never send the author's documents to a cloud conversion service.
- Flag passages where conversion visibly garbled text instead of silently passing them on.

## References

- Upstream tools: microsoft/markitdown (MIT), https://github.com/microsoft/markitdown; escalation: docling-project/docling (MIT), https://github.com/docling-project/docling.
