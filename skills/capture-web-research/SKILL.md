---
name: capture-web-research
description: Turn a web page into clean, dated markdown for research notes, claim checking, and the content factory's source engines. Use when harvesting an article, post, or reference page as research material.
---

# Capture Web Research

## Objective

Capture the main text of a web page as clean markdown with its source URL and publication or capture date attached, stripped of navigation, ads, and boilerplate.

## Required context

- The exact URL, copied from a search result, a tool output, or the author's message. Never guess or construct a URL.
- Where the capture will live: a research note, a factory Research Card, or a session note.

## Workflow

1. Extract with Trafilatura first (dated, clean article text with metadata). For a quick single-page capture, Defuddle is the lighter alternative.
2. Record the source URL, the page's own publication or update date when shown, and the capture date. A page fetched today may still be old; the page's date governs.
3. Keep quotes short and attributed. Summarize in our own words; a capture is evidence, not text to republish.
4. File the capture where the task expects it, with the claim or question it was captured for stated at the top.

## Output standard

A markdown capture with source URL, page date, capture date, and clean main text, filed in the research location the task names.

## Guardrails

- Research is advisory, never canon. A capture does not promote anything into compiled story notes.
- Do not capture login-walled or private content beyond what the author's own access shows.
- If extraction fails or returns boilerplate, say so and fall back to reading the page directly rather than filing a broken capture.

## References

- Upstream tools: adbar/trafilatura (Apache-2.0), https://github.com/adbar/trafilatura; Defuddle from obsidianmd/obsidian-skills (MIT), https://github.com/obsidianmd/obsidian-skills.
- Pairs with `research-story-material` for story research and `verify-claims` for claim checking.
