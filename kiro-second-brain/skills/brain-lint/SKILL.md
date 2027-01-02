---
name: brain-lint
description: Only use when explicitly asked to lint, audit, clean up, or check the health of the Second Brain vault (orphan pages, broken links, stale projects, schema gaps, or contradictions).
---

Run deterministic Python checks first to save tokens, then apply judgment to fix structural or semantic drift across `20-wiki/`.

## Steps

1. **Run the deterministic scanner.** Execute `python tools/brain-graph/brain_graph/mcp_server.py --root . --lint` (or call `brain_lint_scan` via MCP) to collect:
   - Broken Markdown links and broken `[[wikilinks]]`
   - Orphan pages (0 inbound links outside `_index.md`)
   - Files in `20-wiki/` missing required YAML frontmatter (`id`, `type`, `title`, `status`, `updated`)
   - `status: active` projects untouched for over 30 days
   - Security scan warnings (possible unredacted PAN/keys or configured `git remote`)
   Done when the deterministic lint report is in hand.
2. **Audit semantic health.** Sample recent notes and `_index.md` for:
   - Duplicate pages covering the same entity under slightly different names
   - Domain terms drifting from `GLOSSARY.md`
   - Unresolved contradictions or `active` items that should move to `90-archive/` with `superseded_by`
   Done when semantic issues are listed alongside mechanical issues.
3. **Propose & apply approved fixes.** Present the prioritized fix list (security warnings and broken links first, then stale/duplicate pages) and apply fixes only after user confirmation for merges, archives, or status changes. Re-run `--lint` afterward to verify a clean pass, and rebuild `.brain-index/portal.html` via `--html` if used. Done when reported issues are resolved or explicitly deferred by the user.
