---
type: project
status: working
updated: 2026-12-02
---

# The Game

Source: Project Brief: Purrnia (received 2026-11-19). The game lives at cubixmeow.com; its site presentation is at iainreid.dev/purrnia from the purrnia repo.

## Tech canon

- Plain PHP 8.0+ and MySQL on shared hosting. No Composer, no npm.
- Strict modular framework. Modules never import from other modules. Cross-module reads go through Database::table().
- All tables use the purr_ prefix. Migrations are PHP closures. Every POST verifies CSRF. Every admin action calls Auth::requireAdmin().
- The flat-file architecture is dead. Only the modular PHP framework roadmap is canonical.

## Roadmap (per the brief)

- Phase 3 (adventure engine CMS): done.
- Phase 4 (public play loop): in progress.
- Phase 5: inventory and progress.
- Phase 6: seed content and polish for v0.1.
- Phase 7+: hearthnook, rituals, bonds, collections, archive, crafting, seasonal events.

Built: homepage with gate/riddle system, region explorer (grove.php) with visit tracking, about.php, purrnia.php.

Planned: Phase 4 loop (adventure runs, flags, log tables, transactional choice-apply). World CMS with 3-layer schema (systems, places and beings, connections and stories), auto-linking glossary, canonical flags, markdown prose fields. Public wiki as a secondary output.

## Meori creation flow

Awakening gesture, Coat, Eyes (named after Purr phenomena), Name, Welcoming reveal, First Moment with Mrs. Meow, then Affinity choice (eight framework scenes, subheading "There is no wrong answer").

## Build workflow

Phases are built in Claude Code from prompts written in conversation, then verified with a six-point checklist (Module.php routes, controller header, em dash grep, terminology grep, file count, PHP syntax check), then committed.
