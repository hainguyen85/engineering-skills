"""Unit tests for SQLite FTS5 search, incremental sync, and cycle-safe Recursive CTEs."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brain_graph.db import BrainDB
from brain_graph.sync import sync_vault


class DbAndSyncTests(unittest.TestCase):
    def _seed_vault(self, root: Path) -> None:
        (root / "20-wiki" / "projects").mkdir(parents=True)
        (root / "20-wiki" / "systems").mkdir(parents=True)
        (root / "20-wiki" / "decisions").mkdir(parents=True)

        (root / "20-wiki" / "systems" / "sys-core.md").write_text(
            """---
id: sys-core
type: system
title: Core Payment Engine
status: active
domain: [thanh-toan]
updated: 2027-01-01
---

Xử lý bút toán hạch toán và idempotency. Liên quan [[proj-a]].
""",
            encoding="utf-8",
        )
        (root / "20-wiki" / "projects" / "proj-a.md").write_text(
            """---
id: proj-a
type: project
title: Chuyển tiền nhanh QR
status: active
domain: [thanh-toan]
systems: ["[[systems/sys-core]]"]
updated: 2027-01-02
---

Triển khai luồng QR gọi [[sys-core]] và tuân thủ [[dec-001]].
""",
            encoding="utf-8",
        )
        (root / "20-wiki" / "decisions" / "dec-001.md").write_text(
            """---
id: dec-001
type: decision
title: Chốt khóa Idempotency theo Channel và RefId
status: active
domain: [thanh-toan]
updated: 2027-01-02
---

Áp dụng cho [[proj-a]] khi gọi [[sys-core]].
""",
            encoding="utf-8",
        )

    def test_incremental_sync_search_and_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_vault(root)
            db = BrainDB(root / ".brain-index" / "brain.db")
            try:
                stats1 = sync_vault(db, root, incremental=True)
                self.assertEqual(stats1.scanned_files, 3)
                self.assertEqual(stats1.updated_files, 3)

                stats2 = sync_vault(db, root, incremental=True)
                self.assertEqual(stats2.updated_files, 0)

                hits = db.search_notes("idempotency", note_type="decision")
                self.assertEqual(len(hits), 1)
                self.assertEqual(hits[0]["id"], "dec-001")

                # Delete one file and re-sync
                (root / "20-wiki" / "decisions" / "dec-001.md").unlink()
                stats3 = sync_vault(db, root, incremental=True)
                self.assertEqual(stats3.deleted_files, 1)
                self.assertEqual(stats3.total_notes, 2)
                self.assertEqual(db.search_notes("Channel RefId"), [])
            finally:
                db.close()

    def test_cycle_safe_impact_and_context(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_vault(root)
            db = BrainDB(root / ".brain-index" / "brain.db")
            try:
                sync_vault(db, root, incremental=False)
                # sys-core <-> proj-a <-> dec-001 form a cycle; must terminate cleanly
                impact = db.get_impact("sys-core", depth=4)
                self.assertIsNotNone(impact)
                impacted_ids = {item["id"] for item in impact["impacted"]}
                self.assertEqual(impacted_ids, {"proj-a", "dec-001"})

                ctx = db.get_context("proj-a", hops=2)
                self.assertIsNotNone(ctx)
                self.assertEqual(ctx["note"]["id"], "proj-a")
                self.assertGreaterEqual(len(ctx["outgoing"]), 2)
                self.assertGreaterEqual(len(ctx["incoming"]), 1)

                tl = db.get_timeline("thanh-toan", limit=5)
                self.assertEqual(tl[0]["updated"], "2027-01-02")
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
