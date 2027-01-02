"""Incremental sync and auto-freshness gate for Second Brain SQLite index."""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from pathlib import Path

from .db import BrainDB
from .parser import NoteRecord, build_resolution_lookup, iter_vault_markdown_files, parse_note

_LAST_SYNC_MONO: dict[str, float] = {}


@dataclass(slots=True)
class SyncStats:
    """Summary of an incremental or full vault sync pass."""

    scanned_files: int
    updated_files: int
    deleted_files: int
    total_notes: int
    total_edges: int
    elapsed_ms: int


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def sync_vault(db: BrainDB, root: Path, incremental: bool = True) -> SyncStats:
    """Scan vault markdown files and synchronize changed/deleted notes into SQLite."""
    t0 = time.perf_counter()
    root = root.resolve()
    disk_files = iter_vault_markdown_files(root)
    disk_by_rel = {p.relative_to(root).as_posix(): p for p in disk_files}

    existing_rows = db.conn.execute("SELECT rel_path, sha256, mtime_ns FROM files").fetchall()
    existing_meta = {r["rel_path"]: (r["sha256"], r["mtime_ns"]) for r in existing_rows}

    deleted_paths = [rel for rel in existing_meta if rel not in disk_by_rel]
    updated_count = 0
    now_sec = int(time.time())

    with db.conn:
        for rel in deleted_paths:
            db.delete_file_records(rel)

        for rel, path in disk_by_rel.items():
            stat = path.stat()
            prev = existing_meta.get(rel)
            if incremental and prev is not None and prev[1] == stat.st_mtime_ns:
                continue
            digest = _sha256_file(path)
            if incremental and prev is not None and prev[0] == digest:
                db.conn.execute("UPDATE files SET mtime_ns = ?, indexed_at = ? WHERE rel_path = ?", (stat.st_mtime_ns, now_sec, rel))
                continue
            note, edges = parse_note(root, path)
            db.upsert_note(note, edges, digest, stat.st_mtime_ns, now_sec)
            updated_count += 1

        if updated_count > 0 or len(deleted_paths) > 0 or not incremental:
            all_rows = db.conn.execute("SELECT id, rel_path, note_type, title, status FROM notes").fetchall()
            stub_notes = [
                NoteRecord(
                    id=r["id"],
                    rel_path=r["rel_path"],
                    note_type=r["note_type"],
                    title=r["title"],
                    status=r["status"],
                )
                for r in all_rows
            ]
            db.resolve_all_edges(build_resolution_lookup(stub_notes))

    total_notes = db.conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    total_edges = db.conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    _LAST_SYNC_MONO[str(root)] = time.monotonic()

    return SyncStats(
        scanned_files=len(disk_files),
        updated_files=updated_count,
        deleted_files=len(deleted_paths),
        total_notes=total_notes,
        total_edges=total_edges,
        elapsed_ms=elapsed_ms,
    )


def ensure_fresh(db: BrainDB, root: Path, ttl_seconds: float = 5.0) -> SyncStats | None:
    """Run incremental sync if no sync happened within ttl_seconds."""
    key = str(root.resolve())
    last = _LAST_SYNC_MONO.get(key)
    if last is not None and (time.monotonic() - last) < ttl_seconds:
        return None
    return sync_vault(db, root, incremental=True)
