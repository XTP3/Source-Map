---
name: source-map
description: Use for codebase navigation and changes. Find the right code, project instructions and decisions through Source Maps, then maintain affected knowledge as the implementation evolves.
---

# Source Map

Use the project's knowledge to choose what to read. Open the actual code before relying on a map. Keep each independent repository separate.

## Choose the Work

- For normal development, follow the workflow below. It also works when this is the only installed skill.
- For a first comprehensive mapping, an extension of map coverage or a repair, use `source-map-create`. For a read-only health check, use `source-map-audit`. For an authorized reorganization or migration, use `source-map-refactor`.
- When creating or editing project knowledge, consult [the writing and maintenance rules](references/knowledge.md). For setup, changed paths, structural checks or index generation, see [the optional local tools](references/tools.md).

## Find the Entry Point

1. Use any index path the user supplied in this task or established earlier for the same scope. Open it directly, then read its relevant maps. A directory implies `INDEX.md`. Resolve relative paths in the provided project context. Skip discovery unless the index is unavailable, belongs elsewhere or explicitly redirects. Honor multiple indexes independently.
2. Otherwise, follow the project's `AGENTS.md` pointer or open `Source Maps/INDEX.md` at the known project root. For an unknown root, use `git -C "<target-directory>" rev-parse --show-toplevel`. Outside Git, use the specific project or component being worked on. Never create a shared index above independent repositories.
3. If still unresolved, an existing `~/.agents/SOURCE_MAPS_REGISTRY.md` may help locate a matching checkout. Verify the repository and path before use. The registry is optional. Do not require or write a home-directory file during routine work.
4. If no index exists, inspect any existing maps and project guidance, then use targeted discovery. Repair missing entry points when project documentation is in scope. Never invent a map or silently use another checkout's paths.

## Read Only What Affects the Task

- Read applicable repository and nested instructions. For a concrete, localized edit at an exact path, open that path directly. Respect explicit index requests and applicable rules even on this fast path. Expand the search if the edit affects other components.
- For discovery, read the index before searching. Select by the **Read when** column or legacy **Scope**. Follow relevant category indexes, feature maps and their applicable instructions. Review architecture for boundary changes and decisions for affected constraints. A cross-cutting change may require several maps.
- Open the listed paths directly. Trace imports, callers, schema references, test fixtures and registrations as needed. For gaps, search for the specific symbol, route or filename locally, then widen only as necessary. Skip generated output, caches and dependencies unless relevant.
- Use the implementation for current behavior and approved requirements for intended behavior. A discrepancy may be a defect. Preserve the requirement and flag unresolved conflicts.

## Leave the Next Agent an Accurate Route

On a read-only task, leave project files and the registry untouched. On implementation work, treat affected knowledge as part of the change, subject to repository rules and the user's scope.

1. When establishing Source Maps, create missing `AGENTS.md` and `Source Maps/INDEX.md` together. Preserve existing instructions. In a project without maps, start with the first substantive change that introduces durable project knowledge, or an explicit setup request. A typo fix alone does not justify a new documentation tree.
2. Review the actual changes for new or removed paths, changed responsibilities, dependencies, conventions and decisions. Update only affected documents. A code change inside an accurately described file needs no map edit.
3. Write and verify the documents first. Update their nearest indexes, then the parent index and root pointer as needed. Keep legacy flat maps usable. Do not migrate a project incidentally.
4. Trace the final route from `AGENTS.md` to the relevant source and tests. Check that changed paths resolve and active documents are discoverable exactly once. Report material gaps or skipped verification. Keep routine handoffs in the task response.
