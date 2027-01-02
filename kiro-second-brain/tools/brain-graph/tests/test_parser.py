"""Unit tests for vault Markdown scanner, frontmatter parser, and edge extraction."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brain_graph.parser import (
    build_resolution_lookup,
    extract_note_links,
    extract_wikilinks,
    iter_vault_markdown_files,
    parse_frontmatter,
    parse_note,
)


class ParserTests(unittest.TestCase):
    def test_parse_frontmatter_scalars_and_lists(self) -> None:
        raw = """---
id: proj-qr-t0
type: project
title: "Đối soát QR T+0"
status: active
domain: [thanh-toan, doi-soat]
systems:
  - "[[systems/sys-payment-core]]"
  - "[[systems/sys-recon]]"
updated: 2027-01-02 # trailing comment
---

# Nội dung chính
"""
        fm, body, has_fm = parse_frontmatter(raw)
        self.assertTrue(has_fm)
        self.assertEqual(fm["id"], "proj-qr-t0")
        self.assertEqual(fm["title"], "Đối soát QR T+0")
        self.assertEqual(fm["domain"], ["thanh-toan", "doi-soat"])
        self.assertEqual(fm["systems"], ["[[systems/sys-payment-core]]", "[[systems/sys-recon]]"])
        self.assertEqual(fm["updated"], "2027-01-02")
        self.assertTrue(body.startswith("# Nội dung chính"))

    def test_extract_wikilinks_ignores_code_and_html_comments(self) -> None:
        body = """
<!-- [[ignored-in-comment]] -->
Đọc [[projects/proj-qr-t0|QR T+0]] và [[decisions/dec-001#context]].
Inline `[[ignored-inline]]` should not be captured.

```markdown
[[ignored-in-fence]]
```
"""
        links = extract_wikilinks(body)
        self.assertEqual([t for t, _ in links], ["projects/proj-qr-t0", "decisions/dec-001"])

    def test_extract_note_links_handles_relative_markdown_and_ignores_external_or_images(self) -> None:
        body = """
Xem [Core Payment](../systems/sys-core.md#flow) và [ADR](../decisions/dec-001.md "title").
Bỏ qua [External](https://example.com), [Anchor](#top), và ![Diagram](../assets/flow.png).
`[Ignored](ignored.md)`
"""
        links = extract_note_links(body, "20-wiki/projects/proj-a.md")
        self.assertEqual([t for t, _ in links], ["20-wiki/systems/sys-core", "20-wiki/decisions/dec-001"])

    def test_iter_vault_skips_kiro_and_sensitive_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".kiro" / "skills" / "brain-ingest").mkdir(parents=True)
            (root / ".kiro" / "skills" / "brain-ingest" / "SKILL.md").write_text("# skill", encoding="utf-8")
            (root / "raw-sensitive").mkdir()
            (root / "raw-sensitive" / "leak.md").write_text("secret", encoding="utf-8")
            (root / "20-wiki" / "projects").mkdir(parents=True)
            (root / "20-wiki" / "projects" / "proj-a.md").write_text("# Project A", encoding="utf-8")

            files = [p.relative_to(root).as_posix() for p in iter_vault_markdown_files(root)]
            self.assertEqual(files, ["20-wiki/projects/proj-a.md"])

    def test_parse_note_and_resolution_lookup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "20-wiki" / "projects").mkdir(parents=True)
            (root / "20-wiki" / "systems").mkdir(parents=True)
            p1 = root / "20-wiki" / "projects" / "proj-a.md"
            p2 = root / "20-wiki" / "systems" / "sys-core.md"
            p1.write_text(
                """---
id: proj-a
type: project
title: Dự án A
status: active
domain: [thanh-toan]
systems: ["[[systems/sys-core]]"]
updated: 2027-01-02
---

Phụ thuộc vào [[sys-core]].
""",
                encoding="utf-8",
            )
            p2.write_text(
                """---
id: sys-core
type: system
title: Core Payment
status: active
updated: 2027-01-02
---

Chi tiết hệ thống.
""",
                encoding="utf-8",
            )
            n1, e1 = parse_note(root, p1)
            n2, _ = parse_note(root, p2)
            lookup = build_resolution_lookup([n1, n2])
            self.assertEqual(lookup["systems/sys-core"], "sys-core")
            self.assertEqual(lookup["sys-core"], "sys-core")
            edge_kinds = {e.kind for e in e1}
            self.assertIn("uses_system", edge_kinds)
            self.assertIn("belongs_domain", edge_kinds)
            self.assertIn("wikilink", edge_kinds)


if __name__ == "__main__":
    unittest.main()
