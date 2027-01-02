"""Vault Markdown scanner, frontmatter parser, and wikilink/typed-edge extractor."""

from __future__ import annotations

import fnmatch
import posixpath
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

IGNORED_DIRS = {
    ".git",
    ".kiro",
    ".brain-index",
    "tools",
    "node_modules",
    "__pycache__",
    ".venv",
    "raw-sensitive",
    "secrets",
}

SENSITIVE_FILE_GLOBS = (
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*.p12",
    "*.jks",
    "*.keystore",
    "*.sql",
    "*.dump",
    "*.bak",
    "*.csv",
    "*.parquet",
)

WIKI_CONTENT_PREFIXES = ("00-inbox/", "10-raw/", "20-wiki/", "30-daily/", "90-archive/")

_FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_WIKILINK_RE = re.compile(r"\[\[([^\]\n]+)\]\]")
_MDLINK_RE = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
_DATE_PREFIX_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
_EXTERNAL_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
_NON_NOTE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf", ".xlsx", ".docx", ".csv", ".zip", ".html"}

TYPED_FRONTMATTER_RELATIONS = {
    "systems": "uses_system",
    "teams": "owned_by_team",
    "sources": "sourced_from",
    "superseded_by": "supersedes",
}


@dataclass(slots=True)
class NoteRecord:
    """Normalized metadata and text fields for a vault Markdown file."""

    id: str
    rel_path: str
    note_type: str
    title: str
    status: str
    domains: list[str] = field(default_factory=list)
    updated: str = ""
    headings: list[str] = field(default_factory=list)
    summary: str = ""
    body: str = ""
    frontmatter: dict[str, Any] = field(default_factory=dict)
    has_frontmatter: bool = False


@dataclass(slots=True)
class EdgeRecord:
    """Directed relationship from a source note to a raw wikilink/entity target."""

    source_id: str
    source_path: str
    target_raw: str
    kind: str
    line: int = 0


def is_sensitive_or_ignored_path(rel_path: str) -> bool:
    """Return True if a relative POSIX path belongs to an ignored or sensitive location."""
    parts = [p for p in rel_path.split("/") if p]
    if any(part in IGNORED_DIRS for part in parts):
        return True
    name = parts[-1] if parts else rel_path
    return any(fnmatch.fnmatch(name, pattern) for pattern in SENSITIVE_FILE_GLOBS)


def iter_vault_markdown_files(root: Path) -> list[Path]:
    """Yield sorted Markdown files inside vault content directories, skipping sensitive paths."""
    root = root.resolve()
    files: list[Path] = []
    for path in root.rglob("*.md"):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if is_sensitive_or_ignored_path(rel):
            continue
        files.append(path)
    files.sort()
    return files


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _strip_inline_comment(value: str) -> str:
    in_quote: str | None = None
    for idx, ch in enumerate(value):
        if ch in ("'", '"') and (idx == 0 or value[idx - 1] != "\\"):
            if in_quote is None:
                in_quote = ch
            elif in_quote == ch:
                in_quote = None
        elif ch == "#" and in_quote is None and (idx == 0 or value[idx - 1].isspace()):
            return value[:idx].rstrip()
    return value.strip()


def _parse_scalar_or_inline_list(raw: str) -> Any:
    cleaned = _strip_inline_comment(raw)
    if cleaned.startswith("[") and cleaned.endswith("]"):
        inner = cleaned[1:-1].strip()
        if not inner:
            return []
        return [_strip_quotes(item) for item in inner.split(",") if item.strip()]
    return _strip_quotes(cleaned)


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str, bool]:
    """Parse simple YAML frontmatter without external dependencies."""
    normalized = text.lstrip("\ufeff")
    if not normalized.startswith("---\n") and not normalized.startswith("---\r\n"):
        return {}, normalized, False

    lines = normalized.splitlines()
    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, normalized, False

    data: dict[str, Any] = {}
    current_list_key: str | None = None
    for raw_line in lines[1:end_idx]:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key is not None:
            item_val = _strip_quotes(_strip_inline_comment(stripped[2:]))
            if isinstance(data.get(current_list_key), list) and item_val:
                data[current_list_key].append(item_val)
            continue

        current_list_key = None
        if ":" not in raw_line:
            continue
        key, raw_val = raw_line.split(":", 1)
        key = key.strip()
        val_trimmed = _strip_inline_comment(raw_val)
        if not val_trimmed:
            data[key] = []
            current_list_key = key
        else:
            data[key] = _parse_scalar_or_inline_list(val_trimmed)

    body = "\n".join(lines[end_idx + 1 :]).lstrip("\r\n")
    return data, body, True


def normalize_wikilink_target(raw_target: str) -> str:
    """Normalize [[path/note#heading|alias]] into clean link target without alias/heading."""
    target = raw_target.split("|", 1)[0].split("#", 1)[0].strip()
    target = target.replace("\\", "/").lstrip("./")
    if target.endswith(".md"):
        target = target[:-3]
    return target


def normalize_markdown_link(raw_href: str, source_rel_path: str) -> str | None:
    """Resolve a standard Markdown relative link to a normalized vault note path, or None if non-note/external."""
    href = raw_href.strip()
    if href.startswith("<") and ">" in href:
        href = href[1 : href.index(">")].strip()
    else:
        href = href.split()[0].strip()
    if not href or href.startswith("#") or _EXTERNAL_SCHEME_RE.match(href):
        return None
    href = href.split("#", 1)[0].split("?", 1)[0].replace("\\", "/")
    if not href:
        return None

    ext = posixpath.splitext(href)[1].lower()
    if ext and ext != ".md":
        if ext in _NON_NOTE_EXTS or "." in posixpath.basename(href):
            return None

    if href.startswith("/"):
        resolved = posixpath.normpath(href.lstrip("/"))
    else:
        base_dir = posixpath.dirname(source_rel_path)
        resolved = posixpath.normpath(posixpath.join(base_dir, href)) if base_dir else posixpath.normpath(href)

    if resolved.startswith("../") or resolved == "..":
        return None
    if resolved.endswith(".md"):
        resolved = resolved[:-3]
    return resolved


def extract_note_links(body: str, source_rel_path: str, line_offset: int = 1) -> list[tuple[str, int]]:
    """Extract normalized [[wikilinks]] and standard [text](path.md) links, ignoring code blocks and comments."""
    masked = _HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), body)
    masked = _FENCED_CODE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), masked)
    masked = _INLINE_CODE_RE.sub("", masked)

    links: list[tuple[str, int]] = []
    for line_no, line in enumerate(masked.splitlines(), start=line_offset):
        for match in _WIKILINK_RE.finditer(line):
            normalized = normalize_wikilink_target(match.group(1))
            if normalized:
                links.append((normalized, line_no))
        for match in _MDLINK_RE.finditer(line):
            normalized = normalize_markdown_link(match.group(1), source_rel_path)
            if normalized:
                links.append((normalized, line_no))
    return links


def extract_wikilinks(body: str, line_offset: int = 1) -> list[tuple[str, int]]:
    """Backward-compatible wrapper returning normalized [[wikilinks]] from Markdown body."""
    return extract_note_links(body, "", line_offset=line_offset)


def _infer_note_type(rel_path: str) -> str:
    if rel_path == "GLOSSARY.md":
        return "glossary"
    if rel_path == "20-wiki/_index.md":
        return "index"
    if rel_path.startswith("20-wiki/projects/"):
        return "project"
    if rel_path.startswith("20-wiki/domains/"):
        return "domain"
    if rel_path.startswith("20-wiki/systems/"):
        return "system"
    if rel_path.startswith("20-wiki/people-teams/"):
        return "person-team"
    if rel_path.startswith("20-wiki/decisions/"):
        return "decision"
    if rel_path.startswith("20-wiki/concepts/"):
        return "concept"
    if rel_path.startswith("30-daily/"):
        return "daily"
    if rel_path.startswith("10-raw/"):
        return "raw"
    if rel_path.startswith("00-inbox/"):
        return "inbox"
    if rel_path.startswith("90-archive/"):
        return "archive"
    return "note"


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _extract_summary(body: str, headings: list[str]) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("<!--"):
            continue
        return stripped[:240]
    return headings[0] if headings else ""


def parse_note(root: Path, file_path: Path) -> tuple[NoteRecord, list[EdgeRecord]]:
    """Parse a vault Markdown file into a NoteRecord and its outgoing EdgeRecords."""
    root = root.resolve()
    rel_path = file_path.resolve().relative_to(root).as_posix()
    text = file_path.read_text(encoding="utf-8", errors="replace")
    fm, body, has_fm = parse_frontmatter(text)

    stem_id = rel_path[:-3] if rel_path.endswith(".md") else rel_path
    note_id = str(fm.get("id") or stem_id).strip()
    note_type = str(fm.get("type") or _infer_note_type(rel_path)).strip()
    headings = [m.group(2).strip() for m in _HEADING_RE.finditer(body)]
    title = str(fm.get("title") or (headings[0] if headings else file_path.stem)).strip()
    status = str(fm.get("status") or "active").strip()
    domains = _as_list(fm.get("domain"))

    updated = str(fm.get("updated") or "").strip()
    if not updated:
        date_match = _DATE_PREFIX_RE.search(file_path.name)
        if date_match:
            updated = date_match.group(1)

    summary = _extract_summary(body, headings)
    note = NoteRecord(
        id=note_id,
        rel_path=rel_path,
        note_type=note_type,
        title=title,
        status=status,
        domains=domains,
        updated=updated,
        headings=headings,
        summary=summary,
        body=body,
        frontmatter=fm,
        has_frontmatter=has_fm,
    )

    edges: list[EdgeRecord] = []
    seen_edges: set[tuple[str, str]] = set()

    for fm_key, edge_kind in TYPED_FRONTMATTER_RELATIONS.items():
        for raw_item in _as_list(fm.get(fm_key)):
            for m in _WIKILINK_RE.finditer(raw_item):
                target = normalize_wikilink_target(m.group(1))
                if target and (target, edge_kind) not in seen_edges:
                    seen_edges.add((target, edge_kind))
                    edges.append(EdgeRecord(note_id, rel_path, target, edge_kind, 1))
            if "[[" not in raw_item:
                md_match = _MDLINK_RE.search(raw_item)
                if md_match:
                    target = normalize_markdown_link(md_match.group(1), rel_path) or ""
                else:
                    target = normalize_wikilink_target(raw_item)
                if target and (target, edge_kind) not in seen_edges:
                    seen_edges.add((target, edge_kind))
                    edges.append(EdgeRecord(note_id, rel_path, target, edge_kind, 1))

    for dom in domains:
        target = f"domains/{dom}"
        if (target, "belongs_domain") not in seen_edges:
            seen_edges.add((target, "belongs_domain"))
            edges.append(EdgeRecord(note_id, rel_path, target, "belongs_domain", 1))

    fm_line_count = len(text.splitlines()) - len(body.splitlines()) + 1
    for target, line_no in extract_note_links(body, rel_path, line_offset=max(1, fm_line_count)):
        if (target, "wikilink") not in seen_edges:
            seen_edges.add((target, "wikilink"))
            edges.append(EdgeRecord(note_id, rel_path, target, "wikilink", line_no))

    return note, edges


def build_resolution_lookup(notes: list[NoteRecord]) -> dict[str, str]:
    """Build lookup map from wikilink/id variations to canonical note_id."""
    lookup: dict[str, str] = {}
    stem_counts: dict[str, int] = {}

    for n in notes:
        no_ext = n.rel_path[:-3] if n.rel_path.endswith(".md") else n.rel_path
        stem = Path(no_ext).name
        stem_counts[stem] = stem_counts.get(stem, 0) + 1

    for n in notes:
        no_ext = n.rel_path[:-3] if n.rel_path.endswith(".md") else n.rel_path
        lookup[n.id] = n.id
        lookup[no_ext] = n.id
        if no_ext.startswith("20-wiki/"):
            lookup[no_ext[len("20-wiki/") :]] = n.id
        stem = Path(no_ext).name
        if stem_counts.get(stem) == 1:
            lookup.setdefault(stem, n.id)
    return lookup
