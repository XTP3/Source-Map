---
name: source-map-create
description: Initialize AGENTS.md and Source Maps, map all or part of a codebase, add project knowledge, or repair missing indexes and feature maps.
---

# Source Map Create

Start with [Source Map](../source-map/SKILL.md) for scope and navigation. Use its [document formats](../source-map/references/knowledge.md) and [optional tools](../source-map/references/tools.md). If the skills were installed separately, locate `source-map` by name. The steps below also work manually.

1. **Resolve scope.** Open any supplied index first. Otherwise use the Git root containing each target, or the requested project root outside Git. Keep repositories independent. Read existing `AGENTS.md`, indexes and applicable maps before exploratory searches.
2. **Establish coverage.** Distinguish an entire repository from a named area. For a full map, inventory tracked source, configuration, schemas and tests, plus relevant new files. Walk from entry points through dependencies. For a partial map, follow the requested flows and describe their limits. Exclude build output, secrets and dependencies unless explicitly relevant. Preserve unrelated maps.
3. **Create missing entry points.** Ensure a repository-root `AGENTS.md` and `Source Maps/INDEX.md`. Use `init --write` after previewing it, or edit manually. Preserve existing user text, scoped instructions and custom routes. Supply the project purpose, essential commands and universal constraints based on evidence. Tell future agents when to read the index and when to maintain it. Never replace an existing root file with a template.
4. **Write only useful documents.** Group by feature across directories. In `Features/NAME.md` give a title, a specific `Read when ...` sentence, repository-relative paths in backticks, responsibilities, important relationships and relevant tests. Use `Instructions/` for conventions, `Architecture/` for boundaries, `Decisions/` for rationale and `Reference/` for stable terminology. Create categories on demand. Link existing authoritative documents. Record agent proposals as proposed until explicitly approved.
5. **Publish the routes.** Verify paths and descriptions, then update the nearest `INDEX.md` for each document. Use a relative link and a concrete reading condition. Preserve old `Map | Scope` indexes and flat files unless migration is requested. Rebuild a missing index from verified documents. Update a global registry only on request or under an existing opt-in policy.
6. **Verify coverage.** Check links, duplicate entries, missing documents and omissions. Trace at least one real task per mapped area from the root instructions to code and tests. State what was mapped, what was deliberately excluded and what remains uncertain. A second pass over unchanged inputs should produce no edits.
