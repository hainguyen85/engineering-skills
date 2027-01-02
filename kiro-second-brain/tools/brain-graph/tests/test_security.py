"""Unit tests for banking PII/PAN/secret scanner."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brain_graph.security import check_git_remote_policy, is_luhn_valid, scan_text, scan_vault_files


class SecurityTests(unittest.TestCase):
    def test_luhn_validation(self) -> None:
        self.assertTrue(is_luhn_valid("4111111111111111"))
        self.assertFalse(is_luhn_valid("4111111111111112"))
        self.assertFalse(is_luhn_valid("0000000000000000"))

    def test_scan_text_catches_pan_key_token_and_respects_redacted(self) -> None:
        sample = "\n".join(
            [
                "Safe line with PAN: <REDACTED> and token: <REDACTED>",
                "Unredacted card: 4111-1111-1111-1111",
                "-----BEGIN RSA PRIVATE KEY-----",
                "Authorization: Bearer abcdefghijklmnopqrstuvwxyz123456",
                'api_key = "super_secret_token_value"',
            ]
        )
        findings = scan_text(sample, "00-inbox/note.md")
        kinds = {f.kind for f in findings}
        self.assertEqual(kinds, {"possible_pan", "private_key", "bearer_token", "hardcoded_secret"})
        self.assertTrue(all(f.line >= 2 for f in findings))

    def test_scan_vault_files_all_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "00-inbox").mkdir()
            (root / "00-inbox" / "clean.md").write_text("Card: <REDACTED>\n", encoding="utf-8")
            (root / "00-inbox" / "dirty.md").write_text("AKIA1234567890ABCDEF\n", encoding="utf-8")

            findings = scan_vault_files(root, changed_only=False)
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0].kind, "aws_key")

    def test_check_git_remote_policy_allows_internal_blocks_public(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init"], cwd=str(root), capture_output=True, check=True)
            self.assertIsNone(check_git_remote_policy(root))

            subprocess.run(
                ["git", "remote", "add", "origin", "https://gitlab.internal.bank/user/memo.git"],
                cwd=str(root),
                capture_output=True,
                check=True,
            )
            self.assertIsNone(check_git_remote_policy(root))

            subprocess.run(
                ["git", "remote", "set-url", "origin", "https://github.com/public/leak.git"],
                cwd=str(root),
                capture_output=True,
                check=True,
            )
            finding = check_git_remote_policy(root)
            self.assertIsNotNone(finding)
            self.assertEqual(finding.kind, "public_git_remote")


if __name__ == "__main__":
    unittest.main()
