---
name: brain-query
description: Answer questions about work, projects, banking domains, systems, teams, or past decisions strictly from the Second Brain vault with clickable Markdown citations and optional file-back.
---

Answer using verified vault evidence first, keeping facts distinct from gaps and compounding valuable syntheses back into `20-wiki/`.

## Steps

1. **Locate candidate pages.** If the `brain-graph` MCP server is available, call `brain_search` (and `brain_context` or `brain_impact` for cross-system questions). Otherwise, read `20-wiki/_index.md` and `GLOSSARY.md`, then search `20-wiki/`, `30-daily/`, and `10-raw/` with file search. Done when all candidate notes and 1-hop linked neighbors are identified.
2. **Read primary wiki & raw evidence.** Read the matched `20-wiki/` pages; follow `sources` into `10-raw/` when exact wording, dates, or decision context matters. Done when every sub-question has either cited evidence or a confirmed absence.
3. **Synthesize with strict source separation.** Present the answer in two explicit sections:
   - **Đã xác thực trong vault:** facts grounded in notes, citing `[Tên trang](duong-dan.md)` inline and flagging any `superseded` or `[ASSUMPTION]` status.
   - **Chưa có / Cần kiểm chứng (`PENDING`):** gaps the vault does not cover, without inventing banking rules, timelines, or team owners.
   Done when every factual claim carries a source citation and gaps are surfaced honestly.
4. **Offer File-back.** When the answer produces a reusable synthesis (e.g., cross-project comparison, root-cause pattern, or architecture overview), ask if the user wants to save it into `20-wiki/` (if running in `brain-advisor` read-only mode, provide the clean draft and suggest switching to `brain-librarian` or `Default` to write it). Done when the answer is delivered and any requested file-back is saved or drafted.
