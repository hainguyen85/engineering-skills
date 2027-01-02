"""Unit and stdio integration tests for JSON-RPC 2.0 MCP server."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class McpStdioTests(unittest.TestCase):
    def test_stdio_json_rpc_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "20-wiki" / "domains").mkdir(parents=True)
            (root / "20-wiki" / "domains" / "doi-soat.md").write_text(
                """---
id: dom-doi-soat
type: domain
title: Đối soát giao dịch T+0
status: active
domain: [doi-soat]
updated: 2027-01-02
---

Quy trình đối soát cut-off cuối ngày.
""",
                encoding="utf-8",
            )

            requests = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "ping"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "brain_sync", "arguments": {}}},
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {"name": "brain_search", "arguments": {"query": "cut-off"}},
                },
                {
                    "jsonrpc": "2.0",
                    "id": 6,
                    "method": "tools/call",
                    "params": {"name": "brain_lint_scan", "arguments": {}},
                },
            ]
            stdin_payload = "\n".join(json.dumps(r, ensure_ascii=False) for r in requests) + "\n"
            server_script = Path(__file__).resolve().parents[1] / "brain_graph" / "mcp_server.py"

            proc = subprocess.run(
                [sys.executable, str(server_script), "--root", str(root)],
                input=stdin_payload,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=15,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            responses = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
            # Notification (no id) must produce no response -> 6 responses for 7 messages
            self.assertEqual(len(responses), 6)
            self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "brain-graph")
            tools = responses[2]["result"]["tools"]
            self.assertEqual(len(tools), 6)
            self.assertIn("dom-doi-soat", responses[4]["result"]["content"][0]["text"])
            self.assertIn("Vault Lint Report", responses[5]["result"]["content"][0]["text"])

    def test_read_only_mode_filters_tools_and_blocks_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "20-wiki").mkdir()
            (root / "20-wiki" / "_index.md").write_text("# Index\n", encoding="utf-8")

            requests = [
                {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "brain_sync", "arguments": {}}},
            ]
            stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
            server_script = Path(__file__).resolve().parents[1] / "brain_graph" / "mcp_server.py"

            proc = subprocess.run(
                [sys.executable, str(server_script), "--root", str(root), "--read-only"],
                input=stdin_payload,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=15,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            responses = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
            tool_names = {t["name"] for t in responses[0]["result"]["tools"]}
            self.assertEqual(tool_names, {"brain_search", "brain_context", "brain_impact", "brain_timeline"})
            self.assertTrue(responses[1]["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
