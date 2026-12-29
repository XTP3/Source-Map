<!-- source-maps:begin -->
## Project Knowledge

Before exploring the codebase, read [Source Maps](Source%20Maps/INDEX.md). Follow the entries that match the task. Open mapped paths directly, then search for missing information. For a small edit at a known path, start there and apply the relevant project rules.

- For implementation work, check the feature map and applicable instructions. For changes to system boundaries, review architecture and decisions too.
- Verify behavior in the code. Flag differences from approved requirements. Record agent proposals as proposed until the user explicitly accepts them.
- When paths, responsibilities, relationships or durable rules change, update the affected documents and their indexes. Leave documentation unchanged on read-only tasks.

### Adding Knowledge

Keep universal rules here. Reuse existing documents first. Create focused files under `Source Maps/` only as needed.

| Directory | Record |
| --- | --- |
| `Features/` | Repository-relative paths in backtick bullets, each with its role and relevant tests |
| `Instructions/` | Task-specific conventions and how to verify them |
| `Architecture/` | Boundaries, ownership and data flow |
| `Decisions/` | Significant choices, status, alternatives and rationale |
| `Reference/` | Terms and links to authoritative sources |

For a new document, use `UPPER_SNAKE_CASE.md` and include a sentence starting with `Read when ` after its title. Link it once from the nearest `INDEX.md` with that reading condition. Refresh generated tables from their documents. Verify affected links and paths before finishing.
<!-- source-maps:end -->
