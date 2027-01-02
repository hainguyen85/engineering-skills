"""SQLite WAL + FTS5 + cycle-safe Recursive CTE storage for Second Brain notes and graph edges."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from .parser import EdgeRecord, NoteRecord

_FTS_TOKEN_RE = re.compile(r"[\w\-\u00C0-\u024F\u1E00-\u1EFF]+")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS files (
  rel_path TEXT PRIMARY KEY,
  sha256 TEXT NOT NULL,
  mtime_ns INTEGER NOT NULL,
  indexed_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS notes (
  id TEXT PRIMARY KEY,
  rel_path TEXT NOT NULL UNIQUE,
  note_type TEXT NOT NULL,
  title TEXT NOT NULL,
  status TEXT NOT NULL,
  domains_json TEXT NOT NULL DEFAULT '[]',
  updated TEXT NOT NULL DEFAULT '',
  headings_json TEXT NOT NULL DEFAULT '[]',
  summary TEXT NOT NULL DEFAULT '',
  body TEXT NOT NULL DEFAULT '',
  metadata_json TEXT NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_notes_type ON notes(note_type);
CREATE INDEX IF NOT EXISTS idx_notes_status ON notes(status);
CREATE INDEX IF NOT EXISTS idx_notes_updated ON notes(updated);

CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
  id UNINDEXED,
  title,
  domains_text,
  headings_text,
  summary,
  body,
  content='notes',
  content_rowid='rowid'
);

CREATE TABLE IF NOT EXISTS edges (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source_id TEXT NOT NULL,
  source_path TEXT NOT NULL,
  target_raw TEXT NOT NULL,
  target_id TEXT,
  kind TEXT NOT NULL,
  line INTEGER NOT NULL DEFAULT 0,
  UNIQUE(source_id, target_raw, kind, line)
);

CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_id, kind);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_id, kind);
CREATE INDEX IF NOT EXISTS idx_edges_path ON edges(source_path);
"""


class BrainDB:
    """Thin wrapper over SQLite WAL database storing Second Brain notes and graph edges."""

    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode = WAL;")
        self.conn.execute("PRAGMA synchronous = NORMAL;")
        self.conn.execute("PRAGMA busy_timeout = 5000;")
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def delete_file_records(self, rel_path: str) -> None:
        """Delete note, FTS entry, outgoing edges, and file metadata for rel_path."""
        row = self.conn.execute("SELECT rowid, id, title, domains_json, headings_json, summary, body FROM notes WHERE rel_path = ?", (rel_path,)).fetchone()
        if row is not None:
            self.conn.execute(
                "INSERT INTO notes_fts(notes_fts, rowid, id, title, domains_text, headings_text, summary, body) "
                "VALUES('delete', ?, ?, ?, ?, ?, ?, ?)",
                (
                    row["rowid"],
                    row["id"],
                    row["title"],
                    " ".join(json.loads(row["domains_json"])),
                    " ".join(json.loads(row["headings_json"])),
                    row["summary"],
                    row["body"],
                ),
            )
            self.conn.execute("DELETE FROM notes WHERE rel_path = ?", (rel_path,))
        self.conn.execute("DELETE FROM edges WHERE source_path = ?", (rel_path,))
        self.conn.execute("DELETE FROM files WHERE rel_path = ?", (rel_path,))

    def upsert_note(self, note: NoteRecord, edges: list[EdgeRecord], sha256: str, mtime_ns: int, indexed_at: int) -> None:
        """Replace records for note.rel_path in the current transaction."""
        self.delete_file_records(note.rel_path)
        self.conn.execute("DELETE FROM notes WHERE id = ?", (note.id,))
        domains_json = json.dumps(note.domains, ensure_ascii=False)
        headings_json = json.dumps(note.headings, ensure_ascii=False)
        meta_json = json.dumps(note.frontmatter, ensure_ascii=False)
        cur = self.conn.execute(
            """
            INSERT INTO notes(id, rel_path, note_type, title, status, domains_json, updated, headings_json, summary, body, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                note.id,
                note.rel_path,
                note.note_type,
                note.title,
                note.status,
                domains_json,
                note.updated,
                headings_json,
                note.summary,
                note.body,
                meta_json,
            ),
        )
        rowid = cur.lastrowid
        self.conn.execute(
            "INSERT INTO notes_fts(rowid, id, title, domains_text, headings_text, summary, body) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                rowid,
                note.id,
                note.title,
                " ".join(note.domains),
                " ".join(note.headings),
                note.summary,
                note.body,
            ),
        )
        for edge in edges:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO edges(source_id, source_path, target_raw, target_id, kind, line)
                VALUES (?, ?, ?, NULL, ?, ?)
                """,
                (edge.source_id, edge.source_path, edge.target_raw, edge.kind, edge.line),
            )
        self.conn.execute(
            "INSERT OR REPLACE INTO files(rel_path, sha256, mtime_ns, indexed_at) VALUES (?, ?, ?, ?)",
            (note.rel_path, sha256, mtime_ns, indexed_at),
        )

    def resolve_all_edges(self, lookup: dict[str, str]) -> None:
        """Resolve target_id for all edges using canonical lookup table."""
        rows = self.conn.execute("SELECT id, target_raw FROM edges").fetchall()
        updates: list[tuple[str | None, int]] = []
        for row in rows:
            resolved = lookup.get(row["target_raw"])
            updates.append((resolved, row["id"]))
        self.conn.executemany("UPDATE edges SET target_id = ? WHERE id = ?", updates)

    def _safe_fts_query(self, query: str) -> str:
        tokens = _FTS_TOKEN_RE.findall(query)
        if not tokens:
            return ""
        return " AND ".join(f'"{tok}"*' for tok in tokens)

    def search_notes(
        self,
        query: str,
        note_type: str | None = None,
        status: str | None = None,
        domain: str | None = None,
        limit: int = 15,
    ) -> list[dict[str, Any]]:
        """Full-text search notes with optional type, status, and domain filters."""
        fts_expr = self._safe_fts_query(query)
        clauses: list[str] = []
        params: list[Any] = []
        if note_type:
            clauses.append("n.note_type = ?")
            params.append(note_type)
        if status:
            clauses.append("n.status = ?")
            params.append(status)
        if domain:
            clauses.append("n.domains_json LIKE ?")
            params.append(f'%"{domain}"%')

        where_sql = (" AND " + " AND ".join(clauses)) if clauses else ""
        if fts_expr:
            sql = f"""
                SELECT n.id, n.rel_path, n.note_type, n.title, n.status, n.updated, n.summary,
                       bm25(notes_fts) AS rank
                FROM notes_fts
                JOIN notes n ON n.rowid = notes_fts.rowid
                WHERE notes_fts MATCH ? {where_sql}
                ORDER BY rank ASC, n.updated DESC
                LIMIT ?
            """
            rows = self.conn.execute(sql, [fts_expr, *params, limit]).fetchall()
        else:
            filter_only = ("WHERE " + " AND ".join(clauses)) if clauses else ""
            sql = f"""
                SELECT n.id, n.rel_path, n.note_type, n.title, n.status, n.updated, n.summary, 0.0 AS rank
                FROM notes n
                {filter_only}
                ORDER BY n.updated DESC, n.rel_path ASC
                LIMIT ?
            """
            rows = self.conn.execute(sql, [*params, limit]).fetchall()
        return [dict(r) for r in rows]

    def resolve_note_row(self, target: str) -> sqlite3.Row | None:
        """Find note row by exact id, rel_path, stem, or title substring."""
        cleaned = target.strip().removeprefix("[[") .removesuffix("]]")
        row = self.conn.execute(
            "SELECT * FROM notes WHERE id = ? OR rel_path = ? OR rel_path = ?",
            (cleaned, cleaned, f"{cleaned}.md"),
        ).fetchone()
        if row is not None:
            return row
        return self.conn.execute(
            "SELECT * FROM notes WHERE id LIKE ? OR rel_path LIKE ? OR title LIKE ? ORDER BY length(rel_path) ASC LIMIT 1",
            (f"%{cleaned}%", f"%{cleaned}%", f"%{cleaned}%"),
        ).fetchone()

    def get_context(self, target: str, hops: int = 1) -> dict[str, Any] | None:
        """Fetch note details, outgoing links, and incoming backlinks within `hops`."""
        row = self.resolve_note_row(target)
        if row is None:
            return None
        note_id = row["id"]
        outgoing = self.conn.execute(
            """
            SELECT e.target_raw, e.target_id, e.kind, e.line, n.title AS target_title, n.rel_path AS target_path
            FROM edges e
            LEFT JOIN notes n ON n.id = e.target_id
            WHERE e.source_id = ?
            ORDER BY e.kind, e.line
            """,
            (note_id,),
        ).fetchall()
        incoming = self.conn.execute(
            """
            SELECT e.source_id, e.source_path, e.kind, e.line, n.title AS source_title, n.note_type AS source_type
            FROM edges e
            JOIN notes n ON n.id = e.source_id
            WHERE e.target_id = ?
            ORDER BY e.kind, e.source_path
            """,
            (note_id,),
        ).fetchall()

        second_hop: list[dict[str, Any]] = []
        if hops > 1:
            second_rows = self.conn.execute(
                """
                WITH RECURSIVE nbr(node_id, depth, path) AS (
                  SELECT COALESCE(target_id, target_raw), 1, '|' || ? || '|' || COALESCE(target_id, target_raw) || '|'
                  FROM edges WHERE source_id = ? AND target_id IS NOT NULL
                  UNION
                  SELECT source_id, 1, '|' || ? || '|' || source_id || '|'
                  FROM edges WHERE target_id = ?
                  UNION ALL
                  SELECT e.target_id, n.depth + 1, n.path || e.target_id || '|'
                  FROM edges e JOIN nbr n ON e.source_id = n.node_id
                  WHERE n.depth < ? AND e.target_id IS NOT NULL AND instr(n.path, '|' || e.target_id || '|') = 0
                )
                SELECT DISTINCT n.id, n.rel_path, n.note_type, n.title, MIN(nbr.depth) AS hop
                FROM nbr
                JOIN notes n ON n.id = nbr.node_id
                WHERE nbr.depth > 1 AND n.id != ?
                GROUP BY n.id
                ORDER BY hop ASC, n.rel_path ASC
                LIMIT 25
                """,
                (note_id, note_id, note_id, note_id, hops, note_id),
            ).fetchall()
            second_hop = [dict(r) for r in second_rows]

        return {
            "note": {
                "id": row["id"],
                "rel_path": row["rel_path"],
                "note_type": row["note_type"],
                "title": row["title"],
                "status": row["status"],
                "domains": json.loads(row["domains_json"]),
                "updated": row["updated"],
                "summary": row["summary"],
                "body_preview": row["body"][:2000],
            },
            "outgoing": [dict(r) for r in outgoing],
            "incoming": [dict(r) for r in incoming],
            "multi_hop_neighbors": second_hop,
        }

    def get_impact(self, target: str, depth: int = 3) -> dict[str, Any] | None:
        """Compute cycle-safe multi-hop blast radius of notes referencing or depending on target."""
        row = self.resolve_note_row(target)
        if row is None:
            return None
        start_id = row["id"]
        rows = self.conn.execute(
            """
            WITH RECURSIVE walk(node_id, edge_kind, depth, path) AS (
              SELECT source_id, kind, 1, '|' || ? || '|' || source_id || '|'
              FROM edges
              WHERE target_id = ?
              UNION ALL
              SELECT e.source_id, e.kind, w.depth + 1, w.path || e.source_id || '|'
              FROM edges e
              JOIN walk w ON e.target_id = w.node_id
              WHERE w.depth < ?
                AND instr(w.path, '|' || e.source_id || '|') = 0
            )
            SELECT n.id, n.rel_path, n.note_type, n.title, n.status, w.edge_kind, MIN(w.depth) AS min_depth
            FROM walk w
            JOIN notes n ON n.id = w.node_id
            WHERE n.id != ?
            GROUP BY n.id, w.edge_kind
            ORDER BY min_depth ASC, n.note_type ASC, n.rel_path ASC
            """,
            (start_id, start_id, depth, start_id),
        ).fetchall()
        return {
            "target": {"id": row["id"], "rel_path": row["rel_path"], "title": row["title"], "note_type": row["note_type"]},
            "impacted": [dict(r) for r in rows],
        }

    def get_timeline(self, keyword: str = "", limit: int = 20) -> list[dict[str, Any]]:
        """Return chronological timeline of matching notes/decisions/daily entries."""
        if keyword.strip():
            matched = self.search_notes(keyword, limit=limit * 2)
            matched.sort(key=lambda r: (r["updated"] or "0000-00-00", r["rel_path"]), reverse=True)
            return matched[:limit]
        rows = self.conn.execute(
            """
            SELECT id, rel_path, note_type, title, status, updated, summary
            FROM notes
            WHERE updated != ''
            ORDER BY updated DESC, rel_path DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
