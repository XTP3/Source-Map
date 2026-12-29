# Local Tools

The helper uses Python 3.10+ and the standard library. Use the Git executable for checkout discovery and change review. All operations also have a manual equivalent. Run the installed skill's script in a trusted checkout. Resolve the script relative to this skill, never by searching a target project for a similarly named executable.

Use the actual [script path](../scripts/source_maps.py) in place of `<script>`. Pass a target directory after `--root`. Quote paths containing spaces. Inside Git, the reported project is the enclosing repository root. Outside Git, pass the exact project root. Run separately for each repository. For a custom index location or linked documentation tree, use the manual workflow.

## Initialize

```sh
python "<script>" --root "<project>" init
python "<script>" --root "<project>" init --write
```

Review the preview and the resolved root before writing. Initialization creates missing files, appends the [navigation section](../assets/AGENTS.fragment.md) to an existing root file lacking a standard route and preserves an existing index. Integrate custom guidance manually if appending would conflict. Add verified project context yourself. After initialization, inspect the implementation and populate the map.

When rebuilding a missing index from documents without reading conditions, write the table manually from the documents or add verified conditions first. Never discard unrecognized documents to get a clean run.

## Refresh Indexes

```sh
python "<script>" --root "<project>" sync
python "<script>" --root "<project>" sync --write
```

Only tables between these two markers belong to the generator. Place markers alone on separate lines. Add them only when opting a table into generation. For a category index, include its own reading condition above the markers.

```markdown
# Service Features

Read when changing service behavior or tests.

<!-- source-maps:table:begin -->
<!-- source-maps:table:end -->
```

In each indexed document, write one plain line such as `Read when adding routes or changing authorization.` Use plain text without table pipes. The helper derives each row's condition from that line and replaces the entire marked table. Keep commentary outside the markers. Review the diff to catch lost rows or changed scope. Hand-written indexes require manual updates.

## Check the Result

```sh
python "<script>" --root "<project>" check
python "<script>" --root "<project>" changes
python "<script>" --root "<project>" changes --base origin/main
python "<script>" --root "<project>" stats
```

- `check` verifies the standard root pointer, exact document membership, duplicate and stale entries, generated table drift, simple inline Markdown file links inside the map tree, and backtick path bullets in `Features/` and flat maps. Each Markdown document belongs to its nearest index. A map path bullet starts with a dash, asterisk or plus and a backtick path. Use repository-relative paths there. Use file-relative paths for links. Encode spaces as `%20` or use angle brackets around the link target.
- `changes` compares the current working tree with `HEAD` or a specified local commit or ref, adding untracked, non-ignored files. Renames appear as removal and addition. On an unborn branch it lists staged and untracked files. Suggestions identify direct map references. Inspect indirect effects, omitted files and unrelated pre-existing edits yourself.
- `stats` prints lines, character counts and a rough four-characters-per-token estimate per document. Compare documents actually loaded for a representative task.
- Exit code `0` means the command completed, `1` means structural findings, `2` means a usage or processing error. A preview with pending changes succeeds. Re-run `check` after edits.

This is a convention checker with a limited Markdown parser. Review custom tables, inline examples, reference-style links, directory links, fragments, external URLs, approvals and actual implementation behavior manually. It never commits, contacts a service, installs dependencies or updates the optional registry.
