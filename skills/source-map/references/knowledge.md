# Project Knowledge

Use this guide when adding or changing documentation. Existing project conventions take precedence. Begin with the smallest useful set of files.

## What Belongs Where

| Location | Use it for | Update it when |
| --- | --- | --- |
| `AGENTS.md` | Purpose, essential commands, universal constraints, how to find and maintain knowledge | The project-wide contract changes |
| `Source Maps/INDEX.md` | Directory of documents with concrete reading conditions | A document is added, removed, moved, split, combined or changes scope |
| `Features/` | Implementation paths, responsibilities, connections and tests for a user flow or capability | A path, role, relationship or material dependency changes |
| `Instructions/` | Local conventions and testable steps | A durable constraint or agreed workflow changes |
| `Architecture/` | Boundaries, ownership, data flow and cross-service contracts | Responsibilities or contracts change |
| `Decisions/` | Alternatives, rationale, status and conditions for reconsideration | A significant choice is proposed, approved or superseded |
| `Reference/` | Stable terms or links to authoritative specifications | A definition or source changes |

Category paths are relative to `Source Maps/`. Create them only when useful. Use `UPPER_SNAKE_CASE.md` for new documents and `0001-SHORT_NAME.md` for numbered decisions. Preserve existing file and directory names in routine work. A flat `AUTH.md` remains valid.

## Entry Points

For a new project, put the name and one sentence explaining the project at the top of `AGENTS.md`. Include only verified, non-obvious commands and rules that matter to most tasks. Add [the navigation and maintenance section](../assets/AGENTS.fragment.md) or integrate the same policy into existing text. Keep hand-written content intact. Aim for 30–75 lines when practical. Preserve local overrides and user-approved exceptions.

Each index helps an agent choose the documents to read for a task. Use paths relative to the index, with exact case. Include each active document once in its nearest index. The root links to each category index, which owns the documents below it. Add a category index only if grouping materially reduces unrelated reading. Never index a document in itself.

```markdown
| Document | Read when |
| --- | --- |
| [Features/EXPORT.md](Features/EXPORT.md) | Changing export formats, delivery or retry behavior. |
| [Instructions/JOBS.md](Instructions/JOBS.md) | Adding background work or changing cancellation. |
```

A hand-written index owns its conditions. Older tables like `| Map | Scope |` with backtick filenames work too. For tool-managed tables, each document supplies its condition on one line beginning with `Read when ` after the title. The tool derives the table from those sentences. Put human commentary outside the generated markers. Give an indexed category's `INDEX.md` its own condition too.

## Writing the Documents

Name the specific action or boundary that triggers reading. Keep the instruction next to its exceptions and verification step. Split a document when different tasks need different sections. Use the same term throughout. Link to an existing owner when one exists. Prefer a direct relative Markdown link over copying a contract or maintaining parallel lists of paths.

A feature map groups paths across layers. Use a backtick path at the start of each bullet, relative to the project root. Include a concise role and relevant relationships. Inspect each referenced file. Keep planned or generated paths without a local file in prose, outside the verified path list.

```markdown
# Report Export

Read when changing export formats, delivery or retry behavior.

- `src/export/request.ts` — Validates the format and queues a job with the report ID.
- `workers/export.ts` — Reads that job and writes the requested file.
- `tests/export.spec.ts` — Verifies format selection and retry behavior.

For retry changes, read [job rules](../Instructions/JOBS.md).
```

Examples of useful content in the other categories:

- **Instructions.** “Before adding a job, define its cancellation behavior. Verify that cancellation leaves no partially written output.” Name the actual verification command when it is project-specific.
- **Architecture.** “The web service owns request validation. Workers own rendering. The queue carries report IDs and format names.” Link to the feature map for paths.
- **Decisions.** Record a title, reading condition, status, context, choice, alternatives, consequences, evidence of approval and reconsideration criteria. An agent's suggestion starts as **Proposed**. Mark it **Accepted** only with explicit user approval. Preserve previously documented approvals. Link superseding decisions in both directions.
- **Reference.** Define ambiguous project terms and link to the owning specification. Avoid copying dependency versions or generated schema details.

## Evidence and Maintenance

- Use source and tests for implementation, manifests for versions, migrations or schemas for data structure, approved specifications for intent, and accepted decisions for rationale. Fix stale map facts. When code diverges from an approved requirement, identify the discrepancy before changing either. Escalate incompatible instructions that cannot be resolved by authority or scope.
- Capture a durable project preference when the user establishes it. Exclude credentials, private machine details, routine task history, debugging transcripts, speculative behavior and temporary plans.
- Verify the final diff. Check additions, deletions, moves, splits, merges, role changes and newly discovered omissions. Adjust the smallest affected set of documents, refresh indexes and follow links from the entry point. Keep unrelated text and formatting intact.
- A local registry is optional. On explicit opt-in, maintain `~/.agents/SOURCE_MAPS_REGISTRY.md` with **Project Name**, **Path to INDEX.md** and **Description / Scope**. Use an absolute path for each checkout, resolve the home dynamically, verify the index first and avoid duplicate rows. Repair stale entries only when confirmed. Keep this machine-specific file outside the project. Never require it for a portable checkout.
