"""Lossless Markdown/text sharder for long documents using Python Standard Library only."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_HEADING_SPLIT_RE = re.compile(r"^#{1,3}\s+(.+)$")


@dataclass(slots=True)
class ShardInfo:
    """Metadata describing one generated shard file."""

    index: int
    rel_path: str
    title: str
    char_count: int


def _split_blocks_safely(text: str) -> list[tuple[str, bool]]:
    """Split text into logical blocks without breaking inside fenced code blocks or tables."""
    lines = text.splitlines(keepends=True)
    blocks: list[tuple[str, bool]] = []
    buf: list[str] = []
    in_fence = False
    in_table = False

    def flush(is_heading: bool = False) -> None:
        if buf:
            blocks.append(("".join(buf), is_heading))
            buf.clear()

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            buf.append(line)
            in_fence = not in_fence
            continue
        if in_fence:
            buf.append(line)
            continue

        is_table_line = stripped.startswith("|") and stripped.endswith("|")
        if is_table_line:
            in_table = True
            buf.append(line)
            continue
        if in_table:
            in_table = False
            flush()

        if _HEADING_SPLIT_RE.match(stripped):
            flush()
            blocks.append((line, True))
            continue

        buf.append(line)
        if not stripped:
            flush()

    flush()
    return blocks


def shard_document(
    source_path: Path,
    out_dir: Path,
    max_chars: int = 15000,
) -> tuple[Path, list[ShardInfo]]:
    """Split a long .md or .txt file losslessly into numbered shards plus a 00-map.md index."""
    source_path = source_path.resolve()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    text = source_path.read_text(encoding="utf-8", errors="replace")
    if max_chars < 1000:
        raise ValueError("max_chars must be >= 1000")

    blocks = _split_blocks_safely(text)
    chunks: list[tuple[str, str]] = []
    cur_parts: list[str] = []
    cur_len = 0
    cur_title = source_path.stem

    for block_text, is_heading in blocks:
        block_len = len(block_text)
        if is_heading and cur_len > max_chars * 0.4 and cur_parts:
            chunks.append((cur_title, "".join(cur_parts)))
            cur_parts = [block_text]
            cur_len = block_len
            cur_title = block_text.strip().lstrip("#").strip()
            continue

        if not is_heading and cur_len > 0 and (cur_len + block_len) > max_chars:
            chunks.append((cur_title, "".join(cur_parts)))
            cur_parts = [block_text]
            cur_len = block_len
            cur_title = f"{source_path.stem} (tiếp)"
            continue

        if is_heading and cur_len == 0:
            cur_title = block_text.strip().lstrip("#").strip()
        cur_parts.append(block_text)
        cur_len += block_len

    if cur_parts:
        chunks.append((cur_title, "".join(cur_parts)))

    shards: list[ShardInfo] = []
    for idx, (title, content) in enumerate(chunks, start=1):
        fname = f"{idx:02d}-shard.md"
        shard_file = out_dir / fname
        shard_file.write_text(content, encoding="utf-8")
        shards.append(ShardInfo(index=idx, rel_path=fname, title=title[:80], char_count=len(content)))

    map_lines = [
        f"# Shard Map: {source_path.name}",
        "",
        f"- Source chars: {len(text)} | Max per shard: {max_chars} | Total shards: {len(shards)}",
        "",
        "## Danh sách mảnh (đọc lần lượt để distill trước khi ingest)",
    ]
    for s in shards:
        map_lines.append(f"- [{s.rel_path}]({s.rel_path}) — {s.title} ({s.char_count} chars)")
    map_path = out_dir / "00-map.md"
    map_path.write_text("\n".join(map_lines) + "\n", encoding="utf-8")
    return map_path, shards
