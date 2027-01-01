# HTML Report Format (Offline / Self-Contained)

The architectural review is rendered as a single **100% offline, self-contained HTML file** in the OS temp directory. Use **inline CSS + inline SVG / structured HTML divs only** — never load Tailwind, Mermaid, fonts, or any resource from external CDNs so the report renders cleanly behind enterprise allow-list networks.

## Scaffold

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Architecture review for {{repo name}}</title>
    <style>
      :root {
        --bg: #fafaf9;
        --surface: #ffffff;
        --ink: #0f172a;
        --muted: #475569;
        --border: #e2e8f0;
        --deep: #0f172a;
        --accent: #047857;
        --amber: #b45309;
        --amber-bg: #fffbeb;
        --leak: #dc2626;
      }
      * { box-sizing: border-box; }
      body {
        margin: 0;
        background: var(--bg);
        color: var(--ink);
        font-family: ui-sans-serif, system-ui, -apple-system, sans-serif;
        line-height: 1.5;
      }
      main { max-width: 1080px; margin: 0 auto; padding: 48px 24px; }
      header { margin-bottom: 40px; border-bottom: 1px solid var(--border); padding-bottom: 16px; }
      h1 { margin: 0 0 8px; font-size: 28px; }
      h2 { margin: 0 0 10px; font-size: 20px; }
      .legend { display: flex; flex-wrap: wrap; gap: 16px; font-size: 13px; color: var(--muted); }
      .card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 24px;
        margin-bottom: 28px;
      }
      .badges { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
      .badge {
        font-size: 12px;
        font-weight: 600;
        padding: 2px 10px;
        border-radius: 999px;
        border: 1px solid var(--border);
        background: #f1f5f9;
      }
      .badge-strong { background: #ecfdf5; color: var(--accent); border-color: #a7f3d0; }
      .badge-worth { background: var(--amber-bg); color: var(--amber); border-color: #fde68a; }
      .files { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; color: var(--muted); margin-bottom: 16px; }
      .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 16px 0; }
      @media (max-width: 760px) { .grid { grid-template-columns: 1fr; } }
      .diagram {
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 14px;
        background: #f8fafc;
        min-height: 220px;
      }
      .diagram-label {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--muted);
        margin-bottom: 10px;
      }
      .mod { border: 1.5px solid #334155; border-radius: 6px; padding: 8px 10px; background: #fff; font-size: 12px; margin: 6px 0; }
      .mod-deep { background: var(--deep); color: #fff; border-color: var(--deep); padding: 14px; }
      .mod-deep .inner { background: rgba(255,255,255,0.1); border: 1px dashed rgba(255,255,255,0.35); margin-top: 8px; padding: 6px 8px; border-radius: 4px; font-size: 11px; color: #cbd5e1; }
      .seam { border-top: 2px dashed #64748b; margin: 8px 0; }
      .leak { color: var(--leak); font-weight: 600; font-size: 12px; }
      .adr-note { background: var(--amber-bg); border-left: 4px solid var(--amber); padding: 8px 12px; font-size: 13px; margin-top: 12px; border-radius: 4px; }
      .top { border: 2px solid var(--deep); background: var(--surface); border-radius: 10px; padding: 24px; }
      ul.wins { margin: 8px 0 0; padding-left: 20px; }
      ul.wins li { margin: 4px 0; font-size: 14px; }
      svg { width: 100%; height: auto; display: block; }
    </style>
  </head>
  <body>
    <main>
      <header>
        <h1>Architecture review for {{repo name}}</h1>
        <div class="legend">
          <span>Date: {{YYYY-MM-DD}}</span>
          <span>Solid box = module</span>
          <span>Dashed line = seam</span>
          <span style="color:#dc2626">Red arrow = leakage</span>
          <span>Dark box = deep module</span>
        </div>
      </header>
      <section id="candidates"><!-- <article class="card">...</article> --></section>
      <section id="top-recommendation" class="top"><!-- Top recommendation --></section>
    </main>
  </body>
</html>
```

## Candidate card

Each candidate is one `<article class="card">`:

- **Title**: short, names the deepening (e.g. "Collapse the Order intake pipeline").
- **Badge row**: recommendation strength (`Strong` = `.badge-strong`, `Worth exploring` = `.badge-worth`, `Speculative` = `.badge`), plus dependency category (`in-process`, `local-substitutable`, `ports & adapters`, `mock`).
- **Files**: monospaced list (`.files`).
- **Before / After diagrams**: side-by-side in `.grid`, built with **inline SVG** (for call graphs / leakage arrows) or `.mod` / `.mod-deep` HTML blocks (for mass diagrams, cross-sections, call-graph collapse).
- **Problem**: one sentence. What hurts.
- **Solution**: one sentence. What changes.
- **Wins**: bullets (`ul.wins`), ≤6 words each.
- **ADR callout** (if applicable): `.adr-note`, one line.

No paragraphs of explanation. If the diagram needs a paragraph to be understood, redraw the diagram.

## Diagram patterns (inline CSS / SVG only)

- **Graph / flow**: inline `<svg viewBox="0 0 360 180">` with `<rect>`, `<line>`, `<marker>` arrowheads, `stroke-dasharray="4 4"` for seams, and `stroke="#dc2626"` for leakage.
- **Cross-section**: stack `.mod` horizontal bands (Before: 5–6 thin pass-through bands; After: 1 thick `.mod-deep` band).
- **Mass diagram**: two rectangles per module comparing interface height vs implementation height (Before: nearly equal; After: short interface, tall implementation).
- **Call-graph collapse**: `.mod-deep` with faded `.inner` boxes showing internals moved behind the seam.

## Top recommendation section

One `.top` box: candidate name, one sentence on why, anchor link to its card.

## Tone

Plain English, concise, using the exact `codebase-design` vocabulary:

**Use exactly:** `module`, `interface`, `implementation`, `depth`, `deep`, `shallow`, `seam`, `adapter`, `leverage`, `locality`.

**Never substitute:** component, service, unit (for module) · API, signature (for interface) · boundary (for seam) · layer, wrapper (for module, when you mean module).
