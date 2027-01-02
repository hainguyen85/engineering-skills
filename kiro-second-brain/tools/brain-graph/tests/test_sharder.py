"""Unit tests for lossless long-document Markdown/text sharder."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brain_graph.sharder import shard_document


class SharderTests(unittest.TestCase):
    def test_shard_document_preserves_code_and_tables_and_writes_map(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "long-brd.md"
            part_a = "# Section 1\n\n" + ("Line A detail.\n" * 60)
            part_b = (
                "## Section 2 Code\n\n```python\n"
                + ("x = 1\n" * 60)
                + "```\n\n## Section 3 Table\n\n| Col1 | Col2 |\n|---|---|\n"
                + ("| val1 | val2 |\n" * 40)
            )
            full_text = part_a + "\n" + part_b
            src.write_text(full_text, encoding="utf-8")

            out_dir = root / "shards"
            map_path, shards = shard_document(src, out_dir, max_chars=1200)
            self.assertTrue(map_path.is_file())
            self.assertGreaterEqual(len(shards), 2)

            reconstructed = "".join((out_dir / s.rel_path).read_text(encoding="utf-8") for s in shards)
            self.assertEqual(reconstructed, full_text)

            # Ensure fenced code block was not split across shards
            for s in shards:
                shard_txt = (out_dir / s.rel_path).read_text(encoding="utf-8")
                self.assertEqual(shard_txt.count("```") % 2, 0)


if __name__ == "__main__":
    unittest.main()
