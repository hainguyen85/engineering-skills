"""Fast banking security scanner for PANs, private keys, tokens, and hardcoded secrets."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .parser import is_sensitive_or_ignored_path, iter_vault_markdown_files

_PEM_KEY_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
_BEARER_RE = re.compile(r"\bBearer\s+[A-Za-z0-9\-._~+/]{20,}=*", re.IGNORECASE)
_JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")
_AWS_KEY_RE = re.compile(r"\bAKIA[0-9A-Z]{16}\b")
_SECRET_ASSIGN_RE = re.compile(
    r"""(?i)\b(password|passwd|secret|api_key|apikey|client_secret|access_token)\b\s*[:=]\s*['"]([^'"\s]{8,})['"]"""
)
_PAN_CANDIDATE_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
_PUBLIC_GIT_HOSTS = ("github.com", "gitlab.com", "bitbucket.org", "codeberg.org", "gitee.com", "git.sr.ht")


@dataclass(slots=True)
class SecurityFinding:
    """Redacted security warning for a potential banking data leak."""

    rel_path: str
    line: int
    kind: str
    message: str


def is_luhn_valid(digits: str) -> bool:
    """Return True if a 13-19 digit string passes Luhn check and is not trivial/repeated."""
    if not (13 <= len(digits) <= 19) or not digits.isdigit():
        return False
    if len(set(digits)) == 1:
        return False
    total = 0
    reverse_digits = digits[::-1]
    for idx, ch in enumerate(reverse_digits):
        n = ord(ch) - 48
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def scan_text(text: str, rel_path: str) -> list[SecurityFinding]:
    """Scan text line-by-line for potential secrets or unredacted card numbers."""
    findings: list[SecurityFinding] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        if "<REDACTED" in line:
            continue

        if _PEM_KEY_RE.search(line):
            findings.append(SecurityFinding(rel_path, line_no, "private_key", "Private key header detected; replace with <REDACTED>"))
        if _JWT_RE.search(line):
            findings.append(SecurityFinding(rel_path, line_no, "jwt_token", "JWT token detected; replace with <REDACTED>"))
        elif _BEARER_RE.search(line):
            findings.append(SecurityFinding(rel_path, line_no, "bearer_token", "Bearer token detected; replace with <REDACTED>"))
        if _AWS_KEY_RE.search(line):
            findings.append(SecurityFinding(rel_path, line_no, "aws_key", "AWS access key ID detected; replace with <REDACTED>"))

        secret_match = _SECRET_ASSIGN_RE.search(line)
        if secret_match and not secret_match.group(2).startswith("<"):
            findings.append(
                SecurityFinding(
                    rel_path,
                    line_no,
                    "hardcoded_secret",
                    f"Potential secret assignment for '{secret_match.group(1)}'; replace with <REDACTED>",
                )
            )

        for pan_match in _PAN_CANDIDATE_RE.finditer(line):
            digits = re.sub(r"[^0-9]", "", pan_match.group(0))
            if is_luhn_valid(digits):
                findings.append(
                    SecurityFinding(
                        rel_path,
                        line_no,
                        "possible_pan",
                        "Luhn-valid 13-19 digit number (possible card PAN); verify and mask with <REDACTED>",
                    )
                )
                break
    return findings


def _git_changed_files(root: Path) -> list[Path] | None:
    """Return modified/untracked files via git status, or None if git is unavailable."""
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None

    paths: list[Path] = []
    for raw_line in proc.stdout.splitlines():
        if len(raw_line) < 4:
            continue
        status_code = raw_line[:2]
        if "D" in status_code:
            continue
        rel_str = raw_line[3:].strip()
        if " -> " in rel_str:
            rel_str = rel_str.split(" -> ", 1)[1].strip()
        rel_str = rel_str.strip('"').replace("\\", "/")
        if is_sensitive_or_ignored_path(rel_str):
            continue
        candidate = root / rel_str
        if candidate.is_file() and candidate.suffix.lower() in (".md", ".txt", ".json", ".yaml", ".yml"):
            paths.append(candidate)
    return paths


def check_git_remote_policy(root: Path) -> SecurityFinding | None:
    """Warn if a vault git remote points to a public Git host (internal enterprise GitLab is allowed)."""
    if not (root / ".git").exists():
        return None
    try:
        proc = subprocess.run(
            ["git", "remote", "-v"],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None

    for raw_line in proc.stdout.splitlines():
        lowered = raw_line.lower()
        for host in _PUBLIC_GIT_HOSTS:
            if host in lowered:
                return SecurityFinding(
                    ".git/config",
                    1,
                    "public_git_remote",
                    f"Vault git remote points to public host '{host}'; use internal enterprise GitLab only.",
                )
    return None


def scan_vault_files(root: Path, changed_only: bool = True) -> list[SecurityFinding]:
    """Scan changed vault files (or all markdown files) for PII/secrets and check git remote policy."""
    root = root.resolve()
    targets: list[Path] | None = _git_changed_files(root) if changed_only else None
    if targets is None:
        targets = iter_vault_markdown_files(root)

    findings: list[SecurityFinding] = []
    remote_warning = check_git_remote_policy(root)
    if remote_warning is not None:
        findings.append(remote_warning)

    for path in targets:
        rel_path = path.resolve().relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        findings.extend(scan_text(text, rel_path))
    return findings
