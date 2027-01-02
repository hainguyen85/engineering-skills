---
name: brain-ingest
description: Compile raw notes, articles, or long documents (via stdlib sharding + distill-before-ingest) from 00-inbox/ or 10-raw/ into structured LLM Wiki pages in 20-wiki/, resolve contradictions, insert clickable Markdown links, and update _index.md.
---

Compile raw material into durable, interlinked knowledge in `20-wiki/` without losing or mutating the clean raw source.

## Steps

1. **Sanitize & classify the source.** Read or inspect the target item in `00-inbox/` (`.md`/`.txt`), inline chat input, or `10-raw/`. Replace any banking PII, CIF, PAN, real account number, token, key, or production hostname with `<REDACTED>`. Done when every sensitive value is redacted and you know which `type` (`project`, `domain`, `system`, `person-team`, `decision`, `concept`) the material updates.
2. **Handle long documents (>15,000 chars) via Distill-before-Ingest.** When a raw `.md`/`.txt` source (e.g., extracted BRD text or platform doc) exceeds ~15,000 characters:
   - Run `python tools/brain-graph/brain_graph/mcp_server.py --root . --shard <source-path>` to split it losslessly into `.brain-index/shards/<slug>/` with `00-map.md`.
   - Read `00-map.md` and distill each numbered shard sequentially into a concise, cited synthesis (capturing key decisions, invariants, flows, and `PENDING` gaps) rather than loading the entire document into context at once.
   Done when large input is distilled into a clean summary ready to archive in `10-raw/`.
3. **Locate existing wiki context.** Read `20-wiki/_index.md` (and call `brain_search` / `brain_context` if the `brain-graph` MCP server is active) to find existing pages covering the same project, domain, system, or team. Done when you have listed every existing page that overlaps or links to the new material.
4. **Check for contradictions before editing.** Compare new claims against `status: active` pages in `20-wiki/`. When a new source contradicts an existing confirmed decision or rule, pause and ask the user whether to supersede the old claim or mark the new claim `PENDING`. Done when all conflicts are either confirmed by the user or marked `PENDING` / `[ASSUMPTION]`.
5. **Preserve raw source, then update `20-wiki/`.**
   - If the source came from `00-inbox/` or chat, save a clean copy (or the distilled summary for oversized docs) with date prefix `YYYY-MM-DD-<slug>.md` in `10-raw/` (leaving `10-raw/` immutable afterward) and remove the processed draft from `00-inbox/`.
   - Create or update the relevant pages in `20-wiki/` following `.kiro/steering/wiki-schema.md`, referencing the raw source in `sources`, inserting clickable relative Markdown links `[Title](../folder/file.md)` between related pages, appending any surfaced tech debt to `20-wiki/tech-debt.md`, and updating `GLOSSARY.md` via `domain-modeling` if a new domain term crystallized.
   Done when all target `20-wiki/` pages follow the schema and link cleanly back to `10-raw/`.
6. **Refresh index & verify.** Update `20-wiki/_index.md` for any new page or changed project status. Run `python tools/brain-graph/brain_graph/mcp_server.py --root . --lint` (and optionally refresh `.brain-index/portal.html` via `--html`) to confirm zero new broken links or missing frontmatter. Done when the lint check reports no new errors on touched files.
