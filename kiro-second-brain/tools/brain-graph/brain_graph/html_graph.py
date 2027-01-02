"""Generate a 100% offline, self-contained HTML Knowledge Portal + Graph Viewer (0 Obsidian, 0 CDN)."""

from __future__ import annotations

import html
import json
import math
from pathlib import Path

from .parser import build_resolution_lookup, iter_vault_markdown_files, parse_note

TYPE_COLORS = {
    "project": "#0f766e",
    "domain": "#1d4ed8",
    "system": "#7c3aed",
    "person-team": "#b45309",
    "decision": "#be123c",
    "concept": "#0369a1",
    "daily": "#475569",
    "raw": "#64748b",
    "glossary": "#0d9488",
    "index": "#0f172a",
}


def build_graph_payload(root: Path) -> dict[str, object]:
    """Build JSON-serializable notes (with body for offline reading), lookup map, and edges."""
    root = root.resolve()
    files = iter_vault_markdown_files(root)
    parsed = [parse_note(root, f) for f in files]
    notes = [n for n, _ in parsed]
    lookup = build_resolution_lookup(notes)

    degree: dict[str, int] = {n.id: 0 for n in notes}
    edges_out: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()

    for note, raw_edges in parsed:
        for edge in raw_edges:
            target_id = lookup.get(edge.target_raw)
            if target_id is None or target_id == note.id:
                continue
            key = (note.id, target_id, edge.kind)
            if key in seen:
                continue
            seen.add(key)
            degree[note.id] = degree.get(note.id, 0) + 1
            degree[target_id] = degree.get(target_id, 0) + 1
            edges_out.append({"source": note.id, "target": target_id, "kind": edge.kind})

    total = max(1, len(notes))
    nodes_out: list[dict[str, object]] = []
    for idx, n in enumerate(notes):
        angle = (2.0 * math.pi * idx) / total
        radius = 240.0 if n.note_type in ("project", "domain", "system") else 340.0
        nodes_out.append(
            {
                "id": n.id,
                "label": n.title,
                "type": n.note_type,
                "status": n.status,
                "domains": n.domains,
                "path": n.rel_path,
                "updated": n.updated,
                "summary": n.summary,
                "body": n.body,
                "color": TYPE_COLORS.get(n.note_type, "#334155"),
                "degree": degree.get(n.id, 0),
                "x": round(460.0 + radius * math.cos(angle), 2),
                "y": round(320.0 + radius * math.sin(angle), 2),
            }
        )

    return {"nodes": nodes_out, "edges": edges_out, "lookup": lookup}


def render_offline_html(root: Path, title: str = "Second Brain Offline Portal") -> str:
    """Return a single self-contained HTML Knowledge Portal + Graph Viewer with zero external URLs."""
    payload = build_graph_payload(root)
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    safe_title = html.escape(title)

    return f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{safe_title}</title>
  <style>
    :root {{ --bg: #0f172a; --panel: #111827; --surface: #1e293b; --ink: #f8fafc; --muted: #94a3b8; --border: #334155; --accent: #38bdf8; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--ink); display: grid; grid-template-columns: 300px 1fr; height: 100vh; }}
    @media (max-width: 900px) {{ body {{ grid-template-columns: 1fr; grid-template-rows: 260px 1fr; }} }}
    aside {{ background: var(--panel); border-right: 1px solid var(--border); display: flex; flex-direction: column; overflow: hidden; }}
    .aside-head {{ padding: 14px; border-bottom: 1px solid var(--border); }}
    h1 {{ font-size: 16px; margin: 0 0 6px; }}
    .meta {{ font-size: 12px; color: var(--muted); }}
    .controls {{ display: grid; gap: 8px; margin-top: 10px; }}
    input, select, button {{ background: var(--surface); color: var(--ink); border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; font-size: 13px; }}
    button {{ cursor: pointer; }}
    button.active {{ border-color: var(--accent); background: #0c4a6e; }}
    .note-list {{ flex: 1; overflow-y: auto; padding: 8px; }}
    .note-item {{ width: 100%; text-align: left; background: transparent; border: 1px solid transparent; padding: 8px 10px; border-radius: 6px; margin-bottom: 4px; display: block; }}
    .note-item:hover {{ background: var(--surface); }}
    .note-item.active {{ background: var(--surface); border-color: var(--accent); }}
    .note-item-title {{ font-size: 13px; font-weight: 600; color: var(--ink); }}
    .note-item-meta {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
    main {{ display: flex; flex-direction: column; overflow: hidden; }}
    .topbar {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 10px 18px; border-bottom: 1px solid var(--border); background: var(--panel); }}
    .tabs {{ display: flex; gap: 8px; }}
    .view {{ flex: 1; overflow-y: auto; padding: 24px 32px; display: none; }}
    .view.active {{ display: block; }}
    .graph-view {{ flex: 1; position: relative; overflow: hidden; background: radial-gradient(circle at center, #172554 0%, #0f172a 70%); display: none; }}
    .graph-view.active {{ display: block; }}
    .reader {{ max-width: 860px; margin: 0 auto; }}
    .pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; background: var(--surface); border: 1px solid var(--border); margin-right: 6px; }}
    .md-body {{ margin-top: 18px; line-height: 1.65; font-size: 14px; }}
    .md-body h1, .md-body h2, .md-body h3 {{ margin: 20px 0 8px; color: #e2e8f0; }}
    .md-body pre {{ background: #020617; border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow-x: auto; font-size: 12px; }}
    .md-body code {{ background: #1e293b; padding: 1px 5px; border-radius: 4px; font-size: 12px; }}
    .md-body pre code {{ background: transparent; padding: 0; }}
    .md-body blockquote {{ border-left: 3px solid var(--accent); margin: 10px 0; padding: 4px 12px; color: #cbd5e1; background: rgba(30, 41, 59, 0.45); }}
    .md-body a {{ color: var(--accent); text-decoration: none; cursor: pointer; }}
    .md-body a:hover {{ text-decoration: underline; }}
    .links-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 26px; padding-top: 16px; border-top: 1px solid var(--border); }}
    @media (max-width: 760px) {{ .links-grid {{ grid-template-columns: 1fr; }} }}
    .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 12px; }}
    .card ul {{ margin: 8px 0 0; padding-left: 18px; font-size: 13px; }}
    .card li {{ margin: 4px 0; }}
    svg {{ width: 100%; height: 100%; display: block; }}
    .node-label {{ font-size: 11px; fill: #e2e8f0; pointer-events: none; user-select: none; }}
    .edge-line {{ stroke: #64748b; stroke-opacity: 0.45; stroke-width: 1.4; }}
    .edge-active {{ stroke: var(--accent); stroke-opacity: 0.95; stroke-width: 2.2; }}
  </style>
</head>
<body>
  <aside>
    <div class="aside-head">
      <h1>{safe_title}</h1>
      <div id="stats" class="meta"></div>
      <div class="controls">
        <input id="search" type="search" placeholder="Tìm tiêu đề, nội dung, domain..." />
        <select id="typeFilter">
          <option value="">Tất cả loại ghi chú</option>
          <option value="project">project</option>
          <option value="domain">domain</option>
          <option value="system">system</option>
          <option value="person-team">person-team</option>
          <option value="decision">decision</option>
          <option value="concept">concept</option>
          <option value="daily">daily</option>
          <option value="raw">raw</option>
          <option value="glossary">glossary</option>
        </select>
      </div>
    </div>
    <div id="noteList" class="note-list"></div>
  </aside>
  <main>
    <div class="topbar">
      <div class="tabs">
        <button id="tabReader" class="active" type="button">Wiki & Đọc ghi chú</button>
        <button id="tabGraph" type="button">Đồ thị Tri thức</button>
      </div>
      <div id="activePath" class="meta">100% Offline · Local Only</div>
    </div>
    <section id="readerView" class="view active">
      <div id="reader" class="reader"></div>
    </section>
    <section id="graphView" class="graph-view">
      <svg id="graph" viewBox="0 0 920 640" aria-label="Knowledge Graph"></svg>
    </section>
  </main>
  <script>
    const DATA = {safe_json};
    const BY_ID = Object.fromEntries(DATA.nodes.map(n => [n.id, n]));
    const noteList = document.getElementById('noteList');
    const reader = document.getElementById('reader');
    const svg = document.getElementById('graph');
    const stats = document.getElementById('stats');
    const activePath = document.getElementById('activePath');
    const searchInput = document.getElementById('search');
    const typeFilter = document.getElementById('typeFilter');
    const tabReader = document.getElementById('tabReader');
    const tabGraph = document.getElementById('tabGraph');
    const readerView = document.getElementById('readerView');
    const graphView = document.getElementById('graphView');

    let selectedId = (BY_ID['wiki-index'] && 'wiki-index') || (DATA.nodes[0] && DATA.nodes[0].id) || null;
    let activeTab = 'reader';

    function svgEl(tag, attrs, text) {{
      const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
      for (const [k, v] of Object.entries(attrs || {{}})) node.setAttribute(k, String(v));
      if (text !== undefined) node.textContent = text;
      return node;
    }}

    function resolveLinkTarget(rawHref, sourcePath) {{
      if (!rawHref) return null;
      const cleaned = rawHref.split('#')[0].split('?')[0].replace(/\\\\/g, '/').replace(/\\.md$/, '');
      if (DATA.lookup[cleaned]) return DATA.lookup[cleaned];
      const baseParts = (sourcePath || '').split('/');
      baseParts.pop();
      for (const seg of cleaned.split('/')) {{
        if (!seg || seg === '.') continue;
        if (seg === '..') baseParts.pop();
        else baseParts.push(seg);
      }}
      const joined = baseParts.join('/');
      if (DATA.lookup[joined]) return DATA.lookup[joined];
      const tail = cleaned.split('/').pop();
      return DATA.lookup[tail] || null;
    }}

    function appendInline(parent, text, sourcePath) {{
      const tokenRe = /(\\[\\[[^\\]]+\\]\\]|\\[[^\\]]+\\]\\([^)]+\\)|`[^`]+`|\\*\\*[^*]+\\*\\*)/g;
      let last = 0;
      let m;
      while ((m = tokenRe.exec(text)) !== null) {{
        if (m.index > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
        const tok = m[0];
        if (tok.startsWith('[[')) {{
          const inner = tok.slice(2, -2);
          const parts = inner.split('|');
          const targetId = resolveLinkTarget(parts[0].trim(), sourcePath);
          const a = document.createElement('a');
          a.textContent = (parts[1] || parts[0]).trim();
          a.href = '#';
          a.addEventListener('click', (ev) => {{ ev.preventDefault(); if (targetId && BY_ID[targetId]) selectNote(targetId, 'reader'); }});
          parent.appendChild(a);
        }} else if (tok.startsWith('[')) {{
          const mid = tok.indexOf('](');
          const label = tok.slice(1, mid);
          const href = tok.slice(mid + 2, -1);
          const targetId = resolveLinkTarget(href, sourcePath);
          if (targetId && BY_ID[targetId]) {{
            const a = document.createElement('a');
            a.textContent = label;
            a.href = '#';
            a.addEventListener('click', (ev) => {{ ev.preventDefault(); selectNote(targetId, 'reader'); }});
            parent.appendChild(a);
          }} else {{
            const span = document.createElement('span');
            span.textContent = label + ' (' + href + ')';
            parent.appendChild(span);
          }}
        }} else if (tok.startsWith('`')) {{
          const code = document.createElement('code');
          code.textContent = tok.slice(1, -1);
          parent.appendChild(code);
        }} else if (tok.startsWith('**')) {{
          const strong = document.createElement('strong');
          strong.textContent = tok.slice(2, -2);
          parent.appendChild(strong);
        }}
        last = tokenRe.lastIndex;
      }}
      if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
    }}

    function renderMarkdownInto(container, body, sourcePath) {{
      const lines = (body || '').split(/\\r?\\n/);
      let inCode = false;
      let codeBuf = [];
      let listEl = null;

      function flushList() {{ if (listEl) {{ container.appendChild(listEl); listEl = null; }} }}

      for (const line of lines) {{
        if (line.trim().startsWith('```')) {{
          flushList();
          if (!inCode) {{ inCode = true; codeBuf = []; }}
          else {{
            const pre = document.createElement('pre');
            const code = document.createElement('code');
            code.textContent = codeBuf.join('\\n');
            pre.appendChild(code);
            container.appendChild(pre);
            inCode = false;
          }}
          continue;
        }}
        if (inCode) {{ codeBuf.push(line); continue; }}
        const trimmed = line.trim();
        if (!trimmed || trimmed.startsWith('<!--')) {{ flushList(); continue; }}
        const hm = /^(#{{1,4}})\\s+(.*)$/.exec(trimmed);
        if (hm) {{
          flushList();
          const h = document.createElement('h' + hm[1].length);
          appendInline(h, hm[2], sourcePath);
          container.appendChild(h);
          continue;
        }}
        if (trimmed.startsWith('> ')) {{
          flushList();
          const bq = document.createElement('blockquote');
          appendInline(bq, trimmed.slice(2), sourcePath);
          container.appendChild(bq);
          continue;
        }}
        if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {{
          if (!listEl) listEl = document.createElement('ul');
          const li = document.createElement('li');
          appendInline(li, trimmed.slice(2), sourcePath);
          listEl.appendChild(li);
          continue;
        }}
        flushList();
        const p = document.createElement('p');
        appendInline(p, trimmed, sourcePath);
        container.appendChild(p);
      }}
      flushList();
    }}

    function filteredNodes() {{
      const q = searchInput.value.trim().toLowerCase();
      const tf = typeFilter.value;
      return DATA.nodes.filter(n => {{
        const matchQ = !q || n.label.toLowerCase().includes(q) || n.id.toLowerCase().includes(q) || n.path.toLowerCase().includes(q) || (n.body || '').toLowerCase().includes(q);
        const matchT = !tf || n.type === tf;
        return matchQ && matchT;
      }});
    }}

    function renderSidebar(visible) {{
      noteList.replaceChildren();
      visible.forEach(n => {{
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = n.id === selectedId ? 'note-item active' : 'note-item';
        const t = document.createElement('div'); t.className = 'note-item-title'; t.textContent = n.label;
        const m = document.createElement('div'); m.className = 'note-item-meta'; m.textContent = n.type + ' · ' + n.path;
        btn.append(t, m);
        btn.addEventListener('click', () => selectNote(n.id));
        noteList.appendChild(btn);
      }});
    }}

    function renderReader() {{
      reader.replaceChildren();
      const node = selectedId ? BY_ID[selectedId] : null;
      if (!node) {{ reader.textContent = 'Chưa có ghi chú nào trong vault.'; return; }}
      activePath.textContent = node.path + (node.updated ? ' · cập nhật ' + node.updated : '');

      const h = document.createElement('h1'); h.style.fontSize = '24px'; h.textContent = node.label;
      const meta = document.createElement('div'); meta.style.marginBottom = '10px';
      [node.type, node.status, ...(node.domains || [])].forEach(tag => {{
        const p = document.createElement('span'); p.className = 'pill'; p.textContent = tag; meta.appendChild(p);
      }});

      const bodyDiv = document.createElement('div'); bodyDiv.className = 'md-body';
      renderMarkdownInto(bodyDiv, node.body, node.path);

      const grid = document.createElement('div'); grid.className = 'links-grid';
      const out = DATA.edges.filter(e => e.source === node.id);
      const inc = DATA.edges.filter(e => e.target === node.id);

      const cOut = document.createElement('div'); cOut.className = 'card';
      const tOut = document.createElement('strong'); tOut.textContent = 'Liên kết đi (' + out.length + ')';
      const ulOut = document.createElement('ul');
      out.forEach(e => {{
        const li = document.createElement('li');
        const target = BY_ID[e.target];
        const a = document.createElement('a'); a.href = '#'; a.style.color = '#38bdf8';
        a.textContent = '[' + e.kind + '] ' + (target ? target.label : e.target);
        a.addEventListener('click', (ev) => {{ ev.preventDefault(); if (target) selectNote(target.id, 'reader'); }});
        li.appendChild(a); ulOut.appendChild(li);
      }});
      cOut.append(tOut, ulOut);

      const cInc = document.createElement('div'); cInc.className = 'card';
      const tInc = document.createElement('strong'); tInc.textContent = 'Backlinks (' + inc.length + ')';
      const ulInc = document.createElement('ul');
      inc.forEach(e => {{
        const li = document.createElement('li');
        const src = BY_ID[e.source];
        const a = document.createElement('a'); a.href = '#'; a.style.color = '#38bdf8';
        a.textContent = (src ? src.label : e.source) + ' (' + e.kind + ')';
        a.addEventListener('click', (ev) => {{ ev.preventDefault(); if (src) selectNote(src.id, 'reader'); }});
        li.appendChild(a); ulInc.appendChild(li);
      }});
      cInc.append(tInc, ulInc);
      grid.append(cOut, cInc);

      reader.append(h, meta, bodyDiv, grid);
    }}

    function renderGraph(visible) {{
      const visibleSet = new Set(visible.map(n => n.id));
      svg.replaceChildren();
      DATA.edges.forEach(e => {{
        if (!visibleSet.has(e.source) || !visibleSet.has(e.target)) return;
        const a = BY_ID[e.source], b = BY_ID[e.target];
        const active = selectedId && (e.source === selectedId || e.target === selectedId);
        svg.appendChild(svgEl('line', {{ x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: active ? 'edge-line edge-active' : 'edge-line' }}));
      }});
      visible.forEach(n => {{
        const g = svgEl('g', {{ style: 'cursor:pointer' }});
        const r = Math.min(18, 7 + (n.degree || 0) * 1.5);
        g.appendChild(svgEl('circle', {{
          cx: n.x, cy: n.y, r, fill: n.color,
          stroke: n.id === selectedId ? '#38bdf8' : '#0f172a',
          'stroke-width': n.id === selectedId ? 3 : 1.5
        }}));
        g.appendChild(svgEl('text', {{ x: n.x + r + 4, y: n.y + 4, class: 'node-label' }}, n.label.slice(0, 28)));
        g.addEventListener('click', () => selectNote(n.id, 'reader'));
        svg.appendChild(g);
      }});
    }}

    function selectNote(id, switchTab) {{
      selectedId = id;
      if (switchTab) setTab(switchTab);
      renderAll();
    }}

    function setTab(tab) {{
      activeTab = tab;
      tabReader.classList.toggle('active', tab === 'reader');
      tabGraph.classList.toggle('active', tab === 'graph');
      readerView.classList.toggle('active', tab === 'reader');
      graphView.classList.toggle('active', tab === 'graph');
    }}

    function renderAll() {{
      const visible = filteredNodes();
      const activeProjects = DATA.nodes.filter(n => n.type === 'project' && n.status === 'active').length;
      stats.textContent = visible.length + '/' + DATA.nodes.length + ' notes · ' + activeProjects + ' active projects · ' + DATA.edges.length + ' links';
      renderSidebar(visible);
      renderReader();
      renderGraph(visible);
    }}

    tabReader.addEventListener('click', () => setTab('reader'));
    tabGraph.addEventListener('click', () => setTab('graph'));
    searchInput.addEventListener('input', renderAll);
    typeFilter.addEventListener('change', renderAll);
    renderAll();
  </script>
</body>
</html>
"""
