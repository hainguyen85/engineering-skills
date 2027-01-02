---
name: brain-incident
description: Record either a technical incident/troubleshooting root-cause note or a project/communication/situation lesson learned into 20-wiki/ for future lookup and prevention.
---

Turn hard-won troubleshooting or real-world work lessons into reusable structured memory so the same problem or mistake is never solved twice.

## Steps

1. **Sanitize & pick mode.** Replace any PII, CIF, PAN, real account number, token, secret, real log payload, or production hostname with `<REDACTED>`. Choose the matching template:
   - **Mode A — Technical Incident / Troubleshooting** (bug, UAT/SIT error, integration/Kafka/DB issue, environment/proxy failure): target `20-wiki/systems/` (or `20-wiki/decisions/inc-YYYY-MM-<slug>.md` for standalone incident postmortem notes).
   - **Mode B — Work / Project / Communication Lesson** (coordination lesson with BA/Risk/Ops/DBA, stakeholder expectation lesson, estimation or process takeaway): target `20-wiki/concepts/` (reusable principle) or `20-wiki/projects/` (project-specific lesson) and `20-wiki/people-teams/` if it captures a team collaboration norm.
   Done when the content is sanitized and the mode + target path are set.
2. **Structure the record.**
   - **Mode A sections:** `## Triệu chứng (đã ẩn danh)` → `## Nguyên nhân gốc (Root Cause)` → `## Cách khoanh vùng nhanh` → `## Cách khắc phục & Phòng ngừa` (plus an entry in `20-wiki/tech-debt.md` if the current fix is only a workaround).
   - **Mode B sections:** `## Bối cảnh tình huống` → `## Điều đã xảy ra / Ma sát` → `## Bài học rút ra` → `## Nguyên tắc áp dụng cho lần sau`.
   Add standard YAML frontmatter per `.kiro/steering/wiki-schema.md` and clickable relative Markdown links to related `projects/`, `systems/`, or `people-teams/`. Done when the note follows schema and links cleanly.
3. **Update index & verify.** Update `20-wiki/_index.md` if a new wiki page was created. Run `python tools/brain-graph/brain_graph/mcp_server.py --root . --lint` (if available) to verify zero broken links or schema errors. Done when lint passes cleanly.
