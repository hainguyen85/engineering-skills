"""Unit tests for deterministic vault linter and offline HTML Knowledge Graph."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brain_graph.html_graph import render_offline_html
from brain_graph.lint import format_lint_report, lint_vault


class LintAndHtmlTests(unittest.TestCase):
    def test_lint_detects_broken_orphan_missing_frontmatter_and_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "20-wiki" / "projects").mkdir(parents=True)
            (root / "20-wiki" / "concepts").mkdir(parents=True)

            (root / "20-wiki" / "_index.md").write_text(
                "---\nid: wiki-index\ntype: index\ntitle: Index\n---\n- [[projects/proj-stale]]\n",
                encoding="utf-8",
            )
            (root / "20-wiki" / "projects" / "proj-stale.md").write_text(
                """---
id: proj-stale
type: project
title: Dự án cũ
status: active
updated: 2026-10-01
---

Chờ [[missing-note]].
""",
                encoding="utf-8",
            )
            # Missing frontmatter + orphan (only _index doesn't even link to it)
            (root / "20-wiki" / "concepts" / "orphan.md").write_text("# Orphan Concept\n", encoding="utf-8")

            report = lint_vault(root, stale_days=30, today=date(2027, 1, 2))
            self.assertEqual(len(report.broken_links), 1)
            self.assertEqual(report.broken_links[0]["target"], "missing-note")
            self.assertEqual(
                set(report.orphan_pages),
                {"20-wiki/concepts/orphan.md", "20-wiki/projects/proj-stale.md"},
            )
            self.assertEqual(len(report.missing_frontmatter), 1)
            self.assertEqual(len(report.stale_projects), 1)

            rendered = format_lint_report(report)
            self.assertIn("Broken Links", rendered)
            self.assertIn("Stale Active Projects", rendered)

    def test_offline_html_graph_contains_no_external_urls_and_escapes_script_close(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "20-wiki" / "projects").mkdir(parents=True)
            (root / "20-wiki" / "projects" / "proj-x.md").write_text(
                "---\nid: proj-x\ntype: project\ntitle: Test </script> XSS\nstatus: active\nupdated: 2027-01-02\n---\nBody\n",
                encoding="utf-8",
            )
            html_out = render_offline_html(root)
            without_svg_ns = html_out.replace("http://www.w3.org/2000/svg", "")
            self.assertNotIn("https://", without_svg_ns)
            self.assertNotIn("http://", without_svg_ns)
            self.assertIn("Test <\\/script> XSS", html_out)
            self.assertIn("tabReader", html_out)
            self.assertIn("tabGraph", html_out)
            self.assertIn("resolveLinkTarget", html_out)


if __name__ == "__main__":
    unittest.main()
