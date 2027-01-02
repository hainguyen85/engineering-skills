---
name: brain-briefing
description: Generate a concise briefing from the Second Brain: daily/weekly status report (including 30-daily/todo.md and tech-debt), pre-meeting preparation pack, or sanitized Spec Context Pack for a code repository.
---

Assemble a tailored, high-signal briefing from vault records for execution or communication.

## Steps

1. **Identify briefing mode.** Pick the mode matching the user's request (ask once if ambiguous):
   - **Daily / Weekly Status:** review `30-daily/todo.md` (open & overdue tasks), `30-daily/YYYY-MM-DD.md` logs, recent changes in `20-wiki/projects/` (using `git log` over the target window), and high-priority items in `20-wiki/tech-debt.md` if requested.
   - **Pre-Meeting Brief:** gather the target `20-wiki/projects/` page, linked `people-teams/` owners, recent `10-raw/` meeting notes, and open `PENDING` items.
   - **Spec Context Pack (for a code repo):** compile a standalone, banking-sanitized brief (domain rules from `GLOSSARY.md` + `20-wiki/domains/`, relevant ADRs from `20-wiki/decisions/`, and logic-level system integrations from `20-wiki/systems/`) ready to feed into Kiro `Spec` Agent or `bmad-planner`.
   Done when the target scope, date window, or project slug is locked.
2. **Gather & verify sources.** Use `brain_search` / `brain_impact` (if MCP is active) or read `20-wiki/_index.md`, `30-daily/todo.md`, and linked pages. Confirm zero PII, CIF, PAN, secrets, or real production hostnames appear in the collected snippets. Done when every fact in the draft traces to a source file.
3. **Render the concise briefing.** Output a crisp Markdown briefing under 1 page with explicit `[Tên trang](duong-dan.md)` citations and a `PENDING / Cần xác nhận` block at the bottom (never burying open risks). Offer to save weekly reports into `30-daily/weekly-YYYY-Www.md`. Done when the briefing is delivered and ready for immediate use.
