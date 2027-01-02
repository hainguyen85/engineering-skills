---
name: brain-meeting-distill
description: Distill raw meeting notes, call transcripts, or chat threads into structured decisions, action items in 30-daily/todo.md, project wiki updates, and PENDING follow-up questions.
---

Turn messy meeting notes or discussion threads into clean records, actionable tasks, and updated project memory.

## Steps

1. **Sanitize & archive the clean meeting record.** Replace any PII, CIF, PAN, secret, or production host with `<REDACTED>`. Save the cleaned raw transcript/notes as `10-raw/YYYY-MM-DD-hop-<slug>.md` (read-only after saving). Done when the clean raw record exists in `10-raw/`.
2. **Extract 4 structured outputs.** From the clean note, separate:
   - **Decisions confirmed:** facts/choices agreed upon (mark uncertain points `[ASSUMPTION]`).
   - **Action items:** owner role/team, concrete action, and deadline.
   - **Risks / blockers:** anything threatening timeline, integration, or banking invariants (idempotency, cut-off, reconciliation, rollback).
   - **Open questions (`PENDING`):** unresolved gaps needing BA, Risk, Ops, or DBA input.
   Done when every sentence of decision or task maps to a clear owner or `PENDING` tag.
3. **Update `30-daily/` and `20-wiki/`.**
   - Append the meeting summary to `30-daily/YYYY-MM-DD.md` (creating the file if absent).
   - Append personal/team action items as `- [ ] ...` tasks into `30-daily/todo.md` (under priority or waiting sections as appropriate).
   - Update the matching `20-wiki/projects/proj-*.md` page (and create/update `20-wiki/decisions/dec-*.md` for load-bearing architectural or process choices) using clickable relative Markdown links `[Title](../folder/file.md)` and `sources` pointing to the `10-raw/` record, then refresh `20-wiki/_index.md` if status changed.
   Done when daily log, `30-daily/todo.md`, project status, and Markdown links are written and consistent.
4. **Offer questionnaire for `PENDING` items.** If unresolved `PENDING` questions remain for an external team, ask whether to generate a discovery questionnaire using `to-questionnaire`. Done when the summary and `PENDING` list are presented clearly to the user.
