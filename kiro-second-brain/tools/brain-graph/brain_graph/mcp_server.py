"""CLI and JSON-RPC 2.0 stdio MCP server for Second Brain Knowledge Graph & FTS5 search."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from brain_graph import __version__
from brain_graph.db import BrainDB
from brain_graph.html_graph import render_offline_html
from brain_graph.lint import format_lint_report, lint_vault
from brain_graph.security import scan_vault_files
from brain_graph.sharder import shard_document
from brain_graph.sync import ensure_fresh, sync_vault

READ_ONLY_TOOLS = {"brain_search", "brain_context", "brain_impact", "brain_timeline"}

TOOL_DEFINITIONS = [
    {
        "name": "brain_sync",
        "description": "Synchronize vault Markdown notes and graph edges into .brain-index/brain.db.",
        "inputSchema": {
            "type": "object",
            "properties": {"incremental": {"type": "boolean", "default": True}},
        },
    },
    {
        "name": "brain_search",
        "description": "Full-text BM25 search across vault notes with optional filters (type, status, domain).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "note_type": {"type": "string"},
                "status": {"type": "string"},
                "domain": {"type": "string"},
                "limit": {"type": "integer", "default": 15},
            },
            "required": ["query"],
        },
    },
    {
        "name": "brain_context",
        "description": "Inspect a note by id, path, or title along with outgoing links, backlinks, and multi-hop neighbors.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string"},
                "hops": {"type": "integer", "default": 1},
            },
            "required": ["target"],
        },
    },
    {
        "name": "brain_impact",
        "description": "Compute cycle-safe multi-hop impact radius of notes, projects, decisions, and teams referencing target.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string"},
                "depth": {"type": "integer", "default": 3},
            },
            "required": ["target"],
        },
    },
    {
        "name": "brain_timeline",
        "description": "List matching notes, decisions, and daily records ordered chronologically from newest to oldest.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "keyword": {"type": "string", "default": ""},
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "brain_lint_scan",
        "description": "Run deterministic vault lint (broken links, orphans, missing frontmatter, stale projects, security scan).",
        "inputSchema": {
            "type": "object",
            "properties": {"stale_days": {"type": "integer", "default": 30}},
        },
    },
]


def _configure_stdio_utf8() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _default_db_path(root: Path) -> Path:
    return root.resolve() / ".brain-index" / "brain.db"


def call_tool(root: Path, db: BrainDB, name: str, args: dict[str, Any]) -> str:
    """Execute one MCP tool handler and return compact Markdown/text output."""
    if name == "brain_sync":
        stats = sync_vault(db, root, incremental=bool(args.get("incremental", True)))
        return (
            f"Synced vault: scanned={stats.scanned_files}, updated={stats.updated_files}, "
            f"deleted={stats.deleted_files}, notes={stats.total_notes}, edges={stats.total_edges} ({stats.elapsed_ms}ms)."
        )

    if name == "brain_lint_scan":
        report = lint_vault(root, stale_days=int(args.get("stale_days", 30)))
        return format_lint_report(report)

    ensure_fresh(db, root)

    if name == "brain_search":
        rows = db.search_notes(
            query=str(args.get("query", "")),
            note_type=args.get("note_type"),
            status=args.get("status"),
            domain=args.get("domain"),
            limit=int(args.get("limit", 15)),
        )
        if not rows:
            return "No matching notes found."
        lines = [f"- `{r['id']}` ({r['note_type']}, {r['status']}, `{r['rel_path']}`, updated `{r['updated']}`): {r['title']} — {r['summary']}" for r in rows]
        return "\n".join(lines)

    if name == "brain_context":
        ctx = db.get_context(target=str(args.get("target", "")), hops=int(args.get("hops", 1)))
        if ctx is None:
            return "Target note not found."
        n = ctx["note"]
        lines = [
            f"# {n['title']} (`{n['id']}`)",
            f"- Path: `{n['rel_path']}` | Type: `{n['note_type']}` | Status: `{n['status']}` | Updated: `{n['updated']}`",
            f"- Domains: {', '.join(n['domains']) or 'none'}",
            "",
            "## Outgoing Links",
        ]
        lines.extend([f"- [{e['kind']}] -> `{e['target_id'] or e['target_raw']}` (`{e['target_path'] or 'UNRESOLVED'}`)" for e in ctx["outgoing"]] or ["- None"])
        lines.append("")
        lines.append("## Incoming Backlinks")
        lines.extend([f"- `{e['source_id']}` (`{e['source_path']}`) -[{e['kind']}]->" for e in ctx["incoming"]] or ["- None"])
        if ctx["multi_hop_neighbors"]:
            lines.append("")
            lines.append("## Multi-hop Neighbors")
            lines.extend([f"- hop {m['hop']}: `{m['id']}` (`{m['rel_path']}`) — {m['title']}" for m in ctx["multi_hop_neighbors"]])
        lines.extend(["", "## Body Preview", n["body_preview"]])
        return "\n".join(lines)

    if name == "brain_impact":
        res = db.get_impact(target=str(args.get("target", "")), depth=int(args.get("depth", 3)))
        if res is None:
            return "Target note not found."
        t = res["target"]
        lines = [f"# Impact Radius for `{t['id']}` (`{t['rel_path']}`)", ""]
        if not res["impacted"]:
            lines.append("No referencing or dependent notes found.")
        else:
            for item in res["impacted"]:
                lines.append(f"- depth {item['min_depth']} | `{item['note_type']}` | `{item['id']}` (`{item['rel_path']}`) via `{item['edge_kind']}` — {item['title']}")
        return "\n".join(lines)

    if name == "brain_timeline":
        rows = db.get_timeline(keyword=str(args.get("keyword", "")), limit=int(args.get("limit", 20)))
        if not rows:
            return "No timeline entries found."
        return "\n".join(f"- `{r['updated'] or 'undated'}` | `{r['note_type']}` | `{r['id']}` (`{r['rel_path']}`) — {r['title']}" for r in rows)

    raise ValueError(f"Unknown tool: {name}")


def handle_rpc_message(
    msg: dict[str, Any],
    root: Path,
    db: BrainDB,
    read_only: bool = False,
) -> dict[str, Any] | None:
    """Process one JSON-RPC 2.0 request and return a response dict (None for notifications)."""
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if req_id is None:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "brain-graph", "version": __version__},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        tools = [t for t in TOOL_DEFINITIONS if not read_only or t["name"] in READ_ONLY_TOOLS]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        if read_only and tool_name not in READ_ONLY_TOOLS:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Tool '{tool_name}' is disabled in read-only mode."}], "isError": True},
            }
        try:
            text = call_tool(root, db, tool_name, tool_args)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": text}]}}
        except Exception as exc:  # noqa: BLE001 - return clean MCP tool error instead of crashing stdio loop
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True}}

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(root: Path, db_path: Path | None = None, read_only: bool = False) -> int:
    """Run blocking JSON-RPC 2.0 MCP server loop over stdin/stdout."""
    _configure_stdio_utf8()
    db = BrainDB(db_path or _default_db_path(root))
    try:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"[brain-graph] Invalid JSON on stdin: {exc}", file=sys.stderr)
                continue
            resp = handle_rpc_message(msg, root, db, read_only=read_only)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
    finally:
        db.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Second Brain Graph & FTS5 MCP Server")
    parser.add_argument("--root", default=".", help="Vault root directory")
    parser.add_argument("--db", default="", help="Optional custom SQLite DB path")
    parser.add_argument("--read-only", action="store_true", help="Expose only read-only query tools in MCP server mode")
    parser.add_argument("--sync-only", action="store_true", help="Sync vault index and exit")
    parser.add_argument("--lint", action="store_true", help="Run vault lint report and exit")
    parser.add_argument("--scan-security", action="store_true", help="Scan vault files for PII/secrets and exit")
    parser.add_argument("--all-files", action="store_true", help="With --scan-security, scan all files instead of git changed files")
    parser.add_argument("--html", default="", help="Write offline HTML Knowledge Graph viewer to path and exit")
    parser.add_argument("--shard", default="", help="Split a long .md/.txt file into numbered shards for Distill-before-Ingest")
    parser.add_argument("--out-dir", default="", help="Optional output folder for --shard (defaults to .brain-index/shards/<stem>)")
    parser.add_argument("--max-chars", type=int, default=15000, help="Max characters per shard when using --shard")
    args = parser.parse_args(argv)

    _configure_stdio_utf8()
    root = Path(args.root).resolve()
    db_path = Path(args.db).resolve() if args.db else _default_db_path(root)

    if args.shard:
        src_path = Path(args.shard)
        if not src_path.is_absolute():
            src_path = (root / src_path).resolve()
        out_dir = Path(args.out_dir).resolve() if args.out_dir else (root / ".brain-index" / "shards" / src_path.stem)
        map_path, shards = shard_document(src_path, out_dir, max_chars=args.max_chars)
        print(f"Created {len(shards)} shards in {out_dir} (map: {map_path})")
        return 0

    if args.scan_security:
        findings = scan_vault_files(root, changed_only=not args.all_files)
        if findings:
            for f in findings:
                print(f"SECURITY WARNING {f.rel_path}:{f.line} [{f.kind}] - {f.message}")
            return 1
        return 0

    if args.lint:
        report = lint_vault(root)
        print(format_lint_report(report))
        return 1 if report.security_warnings else 0

    if args.html:
        out_path = Path(args.html).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(render_offline_html(root), encoding="utf-8")
        print(f"Wrote offline HTML Knowledge Graph to {out_path}")
        return 0

    if args.sync_only:
        db = BrainDB(db_path)
        try:
            stats = sync_vault(db, root, incremental=True)
            print(
                f"Synced {stats.scanned_files} files (updated {stats.updated_files}, deleted {stats.deleted_files}) -> "
                f"{stats.total_notes} notes, {stats.total_edges} edges in {stats.elapsed_ms}ms"
            )
        finally:
            db.close()
        return 0

    return serve_stdio(root, db_path, read_only=args.read_only)


if __name__ == "__main__":
    raise SystemExit(main())
