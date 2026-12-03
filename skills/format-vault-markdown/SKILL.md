---
name: format-vault-markdown
description: "Format notes in this vault with correct Obsidian-flavored markdown: wikilinks, embeds, callouts, and frontmatter properties. Use whenever creating or editing vault notes so links, callouts, and properties render and resolve correctly."
---

# Format Vault Markdown

## Objective

Produce vault notes that use Obsidian's markdown dialect correctly, so internal links resolve, callouts render, and properties stay machine-readable across the vault.

## Required context

- The note being created or edited, and the notes it links to (confirm link targets exist or are planned).
- `03 Context/RULES.md` for status labels and note conventions.

## Workflow

1. Link related notes with wikilinks (`[[Note Name]]`), not bare filenames or paths.
2. Embed images and files with the embed syntax (`![[file]]`) when the content belongs inside the note.
3. Use callouts (`> [!note]`, `> [!warning]`, `> [!question]`) for status flags, open questions, and cautions instead of ad-hoc bolded paragraphs.
4. Keep frontmatter properties consistent with neighbouring notes: same property names, same value shapes, status drawn from the vault's labels (established, working, proposed, unresolved, rejected).
5. After editing, re-read the note and check every wikilink target and property name once.

## Output standard

A note that renders cleanly in Obsidian, with resolving wikilinks, valid properties, and callouts used for flags rather than decoration.

## Guardrails

- Formatting never changes a note's story status or content authority.
- Do not rename linked notes to make a link resolve; fix the link or flag the missing target.
- Do not save generated images into the vault; link images kept in goal files or the media library.

## References

- Upstream method: obsidianmd/obsidian-skills (MIT), https://github.com/obsidianmd/obsidian-skills — the Obsidian Flavored Markdown skill is the source; the obsidian-cli skill in that pack does not apply to this environment.
