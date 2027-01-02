"""Deterministic vault linter for broken wikilinks, orphans, schema gaps, and stale projects."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from .parser import (
    NoteRecord,
    build_resolution_lookup,
    iter_vault_markdown_files,
    parse_note,
)
from .security import SecurityFinding, scan_vault_files

REQUIRED_WIKI_FRONTMATTER = ("id", "type", "title", "status", "updated")
STRUCTURAL_WIKI_PAGES = {"20-wiki/_index.md", "20-wiki/tech-debt.md"}


@dataclass(slots=True)
class LintReport:
    """Structured health report for a Second Brain vault."""

    total_notes: int
    wiki_notes: int
    broken_links: list[dict[str, str | int]] = field(default_factory=list)
    orphan_pages: list[str] = field(default_factory=list)
    missing_frontmatter: list[dict[str, str | list[str]]] = field(default_factory=list)
    stale_projects: list[dict[str, str | int]] = field(default_factory=list)
    security_warnings: list[SecurityFinding] = field(default_factory=list)

    @property
    def issue_count(self) -> int:
        return (
            len(self.broken_links)
            + len(self.orphan_pages)
            + len(self.missing_frontmatter)
            + len(self.stale_projects)
            + len(self.security_warnings)
        )


def lint_vault(root: Path, stale_days: int = 30, today: date | None = None) -> LintReport:
    """Inspect all vault markdown files and return a LintReport."""
    root = root.resolve()
    ref_today = today or date.today()
    files = iter_vault_markdown_files(root)

    notes: list[NoteRecord] = []
    all_edges = []
    for f in files:
        note, edges = parse_note(root, f)
        notes.append(note)
        all_edges.extend(edges)

    lookup = build_resolution_lookup(notes)
    notes_by_id = {n.id: n for n in notes}

    broken_links: list[dict[str, str | int]] = []
    inbound_non_index: set[str] = set()

    for edge in all_edges:
        target_id = lookup.get(edge.target_raw)
        if edge.kind != "belongs_domain" and target_id is None:
            broken_links.append(
                {
                    "source_path": edge.source_path,
                    "line": edge.line,
                    "kind": edge.kind,
                    "target": edge.target_raw,
                }
            )
        if target_id is not None and edge.source_path != "20-wiki/_index.md":
            if target_id != edge.source_id:
                inbound_non_index.add(target_id)

    wiki_notes = [n for n in notes if n.rel_path.startswith("20-wiki/") and n.rel_path != "20-wiki/_index.md"]
    orphan_pages: list[str] = []
    missing_frontmatter: list[dict[str, str | list[str]]] = []
    stale_projects: list[dict[str, str | int]] = []

    for n in wiki_notes:
        if n.rel_path not in STRUCTURAL_WIKI_PAGES and n.id not in inbound_non_index:
            orphan_pages.append(n.rel_path)

        missing_keys = [k for k in REQUIRED_WIKI_FRONTMATTER if not str(n.frontmatter.get(k, "")).strip()]
        if not n.has_frontmatter or missing_keys:
            missing_frontmatter.append({"rel_path": n.rel_path, "missing": missing_keys})

        if n.note_type == "project" and n.status == "active" and n.updated:
            try:
                updated_dt = datetime.strptime(n.updated[:10], "%Y-%m-%d").date()
                age_days = (ref_today - updated_dt).days
                if age_days > stale_days:
                    stale_projects.append({"rel_path": n.rel_path, "updated": n.updated, "age_days": age_days})
            except ValueError:
                pass

    sec_warnings = scan_vault_files(root, changed_only=False)
    _ = notes_by_id  # reserved for future duplicate checks

    return LintReport(
        total_notes=len(notes),
        wiki_notes=len(wiki_notes),
        broken_links=broken_links,
        orphan_pages=sorted(orphan_pages),
        missing_frontmatter=missing_frontmatter,
        stale_projects=stale_projects,
        security_warnings=sec_warnings,
    )


def format_lint_report(report: LintReport) -> str:
    """Render a compact Markdown summary of LintReport."""
    lines = [
        f"# Vault Lint Report ({report.total_notes} notes scanned, {report.wiki_notes} wiki pages)",
        "",
        f"- **Total issues:** {report.issue_count}",
        f"- **Security warnings:** {len(report.security_warnings)}",
        f"- **Broken links:** {len(report.broken_links)}",
        f"- **Orphan wiki pages (0 non-index inbound links):** {len(report.orphan_pages)}",
        f"- **Missing required frontmatter:** {len(report.missing_frontmatter)}",
        f"- **Stale active projects (>30d):** {len(report.stale_projects)}",
    ]

    if report.security_warnings:
        lines.extend(["", "## Security Warnings"])
        for w in report.security_warnings:
            lines.append(f"- `{w.rel_path}:{w.line}` [{w.kind}] — {w.message}")

    if report.broken_links:
        lines.extend(["", "## Broken Links"])
        for b in report.broken_links:
            lines.append(f"- `{b['source_path']}:{b['line']}` ({b['kind']}) -> `[[{b['target']}]]`")

    if report.orphan_pages:
        lines.extend(["", "## Orphan Wiki Pages"])
        for p in report.orphan_pages:
            lines.append(f"- `{p}`")

    if report.missing_frontmatter:
        lines.extend(["", "## Missing Frontmatter"])
        for m in report.missing_frontmatter:
            missing_str = ", ".join(m["missing"]) if m["missing"] else "no frontmatter block"
            lines.append(f"- `{m['rel_path']}` (missing: {missing_str})")

    if report.stale_projects:
        lines.extend(["", "## Stale Active Projects"])
        for s in report.stale_projects:
            lines.append(f"- `{s['rel_path']}` (updated `{s['updated']}`, {s['age_days']} days ago)")

    return "\n".join(lines)
