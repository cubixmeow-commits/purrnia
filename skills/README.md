# Shared AI Skills

This folder contains reusable methods for any AI agent working in the Purrnia vault. Skills may guide writing style, research, story development, continuity review, or other repeatable work.

Skills are tool-neutral. An agent may use its own tools, but it should preserve the workflow, constraints, and output standards defined by the skill.

## How agents discover skills

1. Review the catalog below.
2. Match the current request to a skill description.
3. Read that skill's complete `SKILL.md` before acting.
4. Read only the referenced materials needed for the current task.
5. Follow the authors' request and root `AGENTS.md` if either conflicts with a skill.

Do not load every skill automatically. Progressive loading keeps the working context focused.

## Folder standard

```text
skills/
  skill-name/
    SKILL.md
    references/    optional detailed guidance
    scripts/       optional repeatable automation
    assets/        optional templates or output resources
```

Each skill name uses lowercase hyphenated words. Each `SKILL.md` begins with YAML frontmatter containing only `name` and `description`.

## Skill catalog

Transferred from the Seeds of the Throne vault on 2026-12-02 as methods only; no Seeds story content came with them. Each still needs a forward test on a real Purrnia task before it is treated as dependable.

- [`develop-story-session`](develop-story-session/SKILL.md): explore story ideas, preserve alternatives, record decisions, and update memory deliberately.
- [`research-story-material`](research-story-material/SKILL.md): investigate real-world mechanisms with sourced uncertainty and no automatic canon.
- [`check-story-continuity`](check-story-continuity/SKILL.md): audit chronology, character knowledge, causality, systems, terminology, and status.
- [`run-story-continuity-engine`](run-story-continuity-engine/SKILL.md): deterministic continuity checks logged as QA findings for the authors.
- [`run-critique-passes`](run-critique-passes/SKILL.md): structured second-pass critique in separate lanes: continuity against settled canon, craft, and a cold reader.
- [`verify-claims`](verify-claims/SKILL.md): verify load-bearing claims against primary sources and label each before anything ships.
- [`format-vault-markdown`](format-vault-markdown/SKILL.md): format vault notes with correct Obsidian-flavored markdown: wikilinks, embeds, callouts, and properties.
- [`capture-web-research`](capture-web-research/SKILL.md): turn a web page into clean, dated markdown for research notes and claim checking.
- [`convert-documents-to-markdown`](convert-documents-to-markdown/SKILL.md): convert handed-over documents (PDF, Word, EPUB, and more) into clean markdown locally for research intake.
- [`package-vault-for-research`](package-vault-for-research/SKILL.md): pack a scoped slice of the vault into one AI-readable file for research runs, with a mandatory secret check.
- [`dedupe-idea-bank`](dedupe-idea-bank/SKILL.md): semantic duplicate checks at idea intake, so the same topic in new words dies at entry.
- [`harvest-peer-media`](harvest-peer-media/SKILL.md): harvest peer posts, metadata, and subtitles for outlier analysis.
- [`align-narration-timing`](align-narration-timing/SKILL.md): word-level narration timings for karaoke captions and script-match verification.
- [`character-adventure-exercise`](character-adventure-exercise/SKILL.md): turn a day's real events into one proposed Purrnia adventure that develops a character and tests the world, with a session note, site page, images, video, and an honest review. Built fresh in this vault 2026-12-10, first run the same day (Cactus).

## Not transferred

These Seeds skills carry Seeds-specific style, canon, or site machinery and were deliberately left behind. Purrnia versions can be built fresh when the work calls for them: `write-seeds-prose`, `coach-seeds-writing`, `create-seeds-images`, `design-seeds-site`, `update-public-atlas`.

## Creating a skill

Copy `skill-template.md` into `skills/<skill-name>/SKILL.md`, replace every placeholder, and keep the instructions concise. Put long examples or detailed domain material in `references/` and link them directly from `SKILL.md`.

Test a new skill on a realistic task before treating it as dependable.
