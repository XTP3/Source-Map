---
name: source-map-audit
description: Audit AGENTS.md and Source Maps for stale paths, uncovered features, broken indexes, conflicting guidance and excessive context. Report findings without editing files.
---

# Source Map Audit

Keep the audit read-only, including on first use. For a separately requested repair, preserve the initial findings and verify again after the repair.

1. Follow [Source Map discovery](../source-map/SKILL.md). Open supplied indexes directly. Otherwise check each target repository or non-Git project root independently. Inspect `AGENTS.md`, `Source Maps/INDEX.md` and the relevant documents. Report missing entry points without creating them.
2. Use [the shared checks](../source-map/references/tools.md) when available. Run `check` and `stats`. For a change review, run `changes` against the intended baseline. If unavailable, compare the index to the documents and inspect the actual diff manually. Treat legacy flat maps as valid.
3. Verify every route within scope. Look for missing and unindexed documents, duplicate targets, links that lead to the wrong checkout, stale file roles, obsolete relationships and ambiguous reading conditions. Check navigation from a realistic task through its map to implementation and tests.
4. Compare coverage with entry points, service registrations, schemas, tests and changed paths. Check whether an unmapped file materially participates in the stated scope before reporting an omission.
5. Apply [the knowledge rules](../source-map/references/knowledge.md). Check for contradictions between guidance, accepted decisions, code and requirements. Distinguish stale documentation from potential code defects. Look for duplicated facts, persistent session notes, sensitive content and excessive always-loaded text. Avoid reproducing secrets in findings.
6. Lead with concrete findings ordered by impact. Give the path and line or section, evidence, consequence and smallest useful fix. State coverage, unverified areas and any tool limitations. Separate measured size from estimated tokens. If clean, report the scope checked and any residual gaps.

If installed alone, use the manual checks above. Never treat a passing path check as proof of semantic accuracy.
