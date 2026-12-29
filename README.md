# Source Maps

Source Maps helps coding agents find an implementation, follow the rules that apply to it and leave the next agent an accurate starting point. Project knowledge lives in Markdown alongside the code.

## Install and Use

Install the four skills together to share the templates and optional tools.

```sh
npx skills add XTP3/Source-Map --skill source-map source-map-create source-map-audit source-map-refactor
```

Alternatively, copy all four folders under `skills/` into the same skills directory supported by your agent. For Codex, use `~/.agents/skills/` for your user or `.agents/skills/` for a project. When upgrading a manual installation, keep the existing folder names and check for local customizations first. Existing installations need to be updated to pick up this revision.

| Skill | Example request |
| --- | --- |
| [source-map-create](skills/source-map-create/SKILL.md) | `$source-map-create Map this repository, preserve our AGENTS.md rules and identify any gaps.` |
| [source-map](skills/source-map/SKILL.md) | `$source-map Add CSV export to the reports screen and update the affected maps.` |
| [source-map-audit](skills/source-map-audit/SKILL.md) | `$source-map-audit Check whether a new agent could find all export paths and tests. Report only.` |
| [source-map-refactor](skills/source-map-refactor/SKILL.md) | `$source-map-refactor Split the export instructions out of AGENTS.md and preserve the existing constraints.` |

Run setup once in the target project. Installing a skill alone leaves your repositories untouched. The root instructions guide subsequent agents, including those without the skills installed. Maintenance happens during agent tasks. There is no background service.

## What an Agent Reads

Suppose a task changes how failed exports are retried. The agent starts at `AGENTS.md` and follows its link to `Source Maps/INDEX.md`. A project might have these entries.

| Document | Read when |
| --- | --- |
| `Features/EXPORT.md` | Changing export generation, retries or delivery |
| `Instructions/JOBS.md` | Adding a worker or changing retry and cancellation rules |
| `Architecture/QUEUE.md` | Changing ownership or the payload passed between services |
| `Decisions/0001-DELIVERY.md` | Reconsidering delivery guarantees |
| `Reference/FORMATS.md` | Interpreting customer-specific file formats |

For a retry fix, the agent needs the first two documents. The feature map names the files and tests. The instructions define how to verify the change. The other documents stay available for changes that need them.

Keep the root brief. Add categories only as the project needs them. See [document formats and ownership](skills/source-map/references/knowledge.md) for examples and the [root instructions](skills/source-map/assets/AGENTS.fragment.md) that setup adds.

## Existing Projects

- Flat maps such as `Source Maps/AUTH.md` and hand-written `Map | Scope` indexes remain supported. Routine work requires no migration. Request a refactor to move files or change the index format.
- A supplied index path takes priority. Otherwise each repository owns its own knowledge. An existing `~/.agents/SOURCE_MAPS_REGISTRY.md` can help find a checkout. Registry writes are opt-in.
- Human instructions and recorded decisions retain their authority. The agent checks paths against code and reports differences between intended and observed behavior. Proposed decisions require user approval before acceptance.

## Optional Checks

Use Python 3.10+ with no third-party packages. From this repository, replace the target path and run the desired command.

```sh
python skills/source-map/scripts/source_maps.py --root "../my-project" init
python skills/source-map/scripts/source_maps.py --root "../my-project" sync
python skills/source-map/scripts/source_maps.py --root "../my-project" check
python skills/source-map/scripts/source_maps.py --root "../my-project" changes
python skills/source-map/scripts/source_maps.py --root "../my-project" stats
```

`init` and `sync` preview changes. Append `--write` to apply them. The helper handles structure. The agent inspects the code, writes descriptions and verifies their meaning. The [tool guide](skills/source-map/references/tools.md) describes managed tables, Git comparisons, limitations and exit codes.

Run the regression suite with `python -B -m unittest discover -s tests -v`.
