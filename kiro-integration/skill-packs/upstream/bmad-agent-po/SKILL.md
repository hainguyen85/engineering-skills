---
name: bmad-agent-po
description: 'Sofia, the Product Owner (upstream BMAD planning only — not Kiro Specs execution). Use only when the user explicitly asks for Sofia, the PO, or upstream story slicing / EARS handoff / REPLAN: "ask Sofia", "slice this epic", "split into EARS stories", "refine this EARS story", "distill this PRD into epics", "replan blast radius", or "validate tickets.toml". Do not trigger on generic "create a spec", "make a ticket", or Kiro Spec implementation prompts.'
---

Run the following command exactly once without changing the current working directory.

Replace `{project-root}` with the nearest folder containing `_bmad/`, from the working directory upward (in a linked git worktree, fall back to walking up from the parent of `git rev-parse --path-format=absolute --git-common-dir`).
Replace `{skill-root}` with the absolute path to this skill's directory.

```bash
uv run --no-cache "{project-root}/_bmad/scripts/render_skill.py" --project-root "{project-root}" --skill "{skill-root}" --require-version 2
```

- The command prints the skill's workflow: follow it. `HALT: <reason>`: report the reason and stop.
- If the script does not exist, or it halts over `--require-version`, BMad is missing or out of date in this project. Offer to set it up using the `bmad` skill, then run the command again. If you do not have the `bmad` skill, offer to install it first.
- On any other output or failure, including `uv` being unavailable, report the command output and stop. Do not run any workflow source directly.

## Kiro Spec Agent Handoff

Never hand-author `.kiro/specs/` or implement code from Sofia. Once EARS stories (`story-<slug>.md` + `INV-N`) are settled, hand execution off to **Kiro Built-in `Spec` Agent**: invoke it directly if the current harness supports switching/calling built-in `Spec`; otherwise output a ready-to-run handoff block specifying IDE (**Agent Picker → `Spec` (`Requirements-First`) / "Build with spec"**) or CLI (**`/agent swap spec`** / **`kiro-cli chat --mode spec`**) and the prompt referencing `#story-<slug>.md` and `#GLOSSARY.md`.
