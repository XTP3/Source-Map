---
name: source-map-refactor
description: Reorganize AGENTS.md and Source Maps, migrate legacy flat maps, split oversized guidance, consolidate duplicates and repair navigation while preserving project rules.
---

# Source Map Refactor

Use [Source Map](../source-map/SKILL.md) to locate the requested project and [the knowledge rules](../source-map/references/knowledge.md) for document ownership. When installed alone, apply the manual procedure below.

1. **Inventory first.** Start at user-specified indexes or the relevant project root. Read the root and scoped instructions, existing maps, incoming links and any external documentation they reference. Note pre-existing changes. Establish a read-only baseline with `source-map-audit` or equivalent manual checks.
2. **Protect meaning.** Record each rule's scope, source and destination. Preserve user-authored sections, exceptions, approval requirements and decision history. Resolve factual drift against the code. Surface conflicting requirements for a decision when evidence cannot resolve them. Continue independent edits.
3. **Keep the root useful.** Retain the project purpose, essential commands, universal constraints, exceptional reading triggers and maintenance instructions in `AGENTS.md`. Aim for 30–75 lines where practical. Move topic details behind specific reading conditions. Keep directory-specific instructions in scope.
4. **Reorganize by need.** Separate feature paths, instructions, architectural relationships, decisions and reference material. Split when different tasks need different parts. Consolidate only genuinely identical guidance. Prefer one authoritative owner and direct links. A large category can gain its own `INDEX.md` when that saves routine reading.
5. **Migrate deliberately.** Keep flat maps unless migration is requested or required by the requested reorganization. For migration, map every old path to its destination, preserve the old scope, add reading conditions and resolve collisions before moving. Rewrite inbound and outbound links, including relative references whose base moved. Retain repository-relative source paths. Preserve existing index prose. Never regenerate a hand-written table over human edits.
6. **Verify before retiring old content.** Check the proposed destinations and all references. Remove superseded copies only within the authorized scope and after accounting for their contents. Leave externally referenced paths intact when compatibility is unresolved. Update indexes from the leaves upward. Use [the optional tools](../source-map/references/tools.md) or inspect manually.
7. Re-run the audit, compare the original rule inventory with the result and trace representative tasks. Report moved paths, unresolved conflicts, compatibility concerns and the change in root size. Avoid unrelated code edits.
