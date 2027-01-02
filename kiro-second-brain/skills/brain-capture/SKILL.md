---
name: brain-capture
description: Quickly capture a to-do item into 30-daily/todo.md, a tech debt item into 20-wiki/tech-debt.md, or a short raw note into 00-inbox/ or 30-daily/ without running full wiki ingestion.
---

Capture fleeting tasks, tech debt, or short notes in seconds with zero friction while protecting banking data security.

## Steps

1. **Sanitize & route the input.** Replace any PII, CIF, PAN, real account number, secret, token, or production hostname with `<REDACTED>`. Classify the input into one of three destinations:
   - **To-do item** (action you need to do, reminder, follow-up): target `30-daily/todo.md`.
   - **Tech debt** (temporary workaround, missing test, refactor needed later): target `20-wiki/tech-debt.md`.
   - **Quick note / snippet** (idea, raw observation, chat excerpt for later digestion): target `00-inbox/quick-YYYY-MM-DD.md` (or `30-daily/YYYY-MM-DD.md` for daily work logs).
   Done when every sensitive value is redacted and the destination is chosen.
2. **Write with minimal structure.**
   - For **To-do**: append `- [ ] <Task description> | Dự án: <project or general> | Hạn: <YYYY-MM-DD or none>` under the matching priority section in `30-daily/todo.md` (creating it if absent).
   - For **Tech debt**: append a new item (`TD-NNN`, system/project link if known, description, risk if deferred, `status: open`, date) to `20-wiki/tech-debt.md`.
   - For **Quick note**: append a timestamped bullet (`- [HH:MM] ...`) to `00-inbox/quick-YYYY-MM-DD.md` or `30-daily/YYYY-MM-DD.md`.
   Done when the item is persisted cleanly in the target file.
3. **Confirm concisely.** Reply in 1–2 lines showing the saved path and exact entry so the user can get right back to work. Done when the confirmation is sent.
