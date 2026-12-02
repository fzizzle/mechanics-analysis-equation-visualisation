#!/usr/bin/env python3
"""Build the Concept Explorers site.

Copies each interactive explorer page out of the Obsidian vault into ./site, adds a
navigation bar (home, previous, next) to each copy, and writes the index page.
The vault files are read only: the copies in the vault stay free of navigation so
they can still be embedded in notes.  Run:  python3 build.py
"""
import html, json, pathlib, shutil

VAULT = pathlib.Path.home() / "Vaults/university-work/university-work/90 Attachments"
OUT = pathlib.Path(__file__).parent / "site"

# (slug, vault file, question, what you drag, source)
COURSES = [
    ("Building Stress Analysis", [
        ("girder-cut", "BSA Building Stress Analysis/interactive/BSA girder cut explorer.html",
         "What are T and M at a cut?", "Drag a cut along the box girder.", "TD1 Exercise 1, part d"),
        ("parallel-axis", "BSA Building Stress Analysis/interactive/BSA parallel axis explorer.html",
         "What is A·d² in the parallel-axis theorem?", "Drag the axis through the box section.", "TD1 Exercise 1, part b"),
        ("bending-stress", "BSA Building Stress Analysis/interactive/BSA bending stress explorer.html",
         "What is y in σ = M·y / I?", "Drag a fibre through the depth of the girder.", "TD1 Exercise 1, part e"),
        ("box-girder-shear", "BSA Building Stress Analysis/interactive/BSA box girder shear explorer.html",
         "What are S* and b in the shear stress formula?", "Drag a horizontal cut down the section.", "TD1 Exercise 1, part f"),
        ("propped-cantilever", "BSA Building Stress Analysis/interactive/BSA propped cantilever explorer.html",
         "Why is the prop reaction 3wL/8?", "Drag the prop reaction until the tip comes back to zero.", "Formula book"),
        ("load-descent", "BSA Building Stress Analysis/interactive/BSA load descent explorer.html",
         "How much of the slab does a beam carry?", "Drag the short span of the slab.", "TD2 Exercise 2"),
    ]),
    ("Continuum Mechanics", [
        ("facet-stress", "CTM Continuum Mechanics/interactive/CTM facet stress explorer.html",
         "What are σₙ and τ on a facet?", "Turn the facet and follow the point round Mohr's circle.", "TD3 Exercise 5"),
    ]),
    ("Fluid Mechanics", [
        ("pipe-core", "FLM Fluid Mechanics/interactive/FLM pipe core explorer.html",
         "Why does the shear stress in a pipe grow with r?", "Drag the radius of a core of fluid in the pipe.", "TD3 Exercise 8"),
    ]),
]

FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap">'

# Tokens shared by the navigation and the index. Same three-state theme pattern as the pages.
TOKENS = """
  :root { --xn-bg: #f5f5f7; --xn-bar: rgba(245,245,247,.82); --xn-panel: #ffffff; --xn-fg: #1d1d1f; --xn-soft: #636672;
    --xn-line: #e2e5ec; --xn-bl: #0066cc; --xn-bl-soft: rgba(0,102,204,.10);
    --xn-shadow: 0 1px 2px rgba(16,24,40,.04), 0 8px 24px rgba(16,24,40,.045);
    --xn-display: "Space Grotesk", -apple-system, BlinkMacSystemFont, "Inter", system-ui, sans-serif;
    --xn-text: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --xn-bg: #0f1116; --xn-bar: rgba(15,17,22,.80);
    --xn-panel: #171a22; --xn-fg: #f1f3f8; --xn-soft: #9aa2b4; --xn-line: #2a2f3d; --xn-bl: #5da6ff; --xn-bl-soft: rgba(93,166,255,.15);
    --xn-shadow: 0 1px 2px rgba(0,0,0,.32), 0 10px 28px rgba(0,0,0,.30); } }
  :root[data-theme="dark"] { --xn-bg: #0f1116; --xn-bar: rgba(15,17,22,.80); --xn-panel: #171a22; --xn-fg: #f1f3f8;
    --xn-soft: #9aa2b4; --xn-line: #2a2f3d; --xn-bl: #5da6ff; --xn-bl-soft: rgba(93,166,255,.15);
    --xn-shadow: 0 1px 2px rgba(0,0,0,.32), 0 10px 28px rgba(0,0,0,.30); }
"""

NAV_CSS = TOKENS + """
  .xnav { position: sticky; top: 0; z-index: 50; background: var(--xn-bar); border-bottom: 1px solid var(--xn-line);
    -webkit-backdrop-filter: saturate(1.6) blur(14px); backdrop-filter: saturate(1.6) blur(14px); font-family: var(--xn-text); }
  .xnav-in { max-width: 900px; margin: 0 auto; display: flex; align-items: center; gap: 8px; padding-block: 9px;
    padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }
  .xnav-where { flex: 1; min-width: 0; text-align: center; font-size: 13px; color: var(--xn-soft); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .xbtn { display: inline-flex; align-items: center; gap: 6px; height: 34px; padding: 0 14px; border-radius: 999px; white-space: nowrap;
    border: 1px solid var(--xn-line); background: var(--xn-panel); color: var(--xn-fg); font: 600 13px/1 var(--xn-text); text-decoration: none;
    transition: border-color .2s ease, color .2s ease, transform .2s cubic-bezier(.2,.8,.2,1); }
  .xbtn:hover { border-color: var(--xn-bl); color: var(--xn-bl); }
  .xbtn:active { transform: scale(.97); }
  .xbtn:focus-visible, .xfoot a:focus-visible { outline: 2px solid var(--xn-bl); outline-offset: 2px; }
  .xbtn[aria-disabled="true"] { opacity: .38; pointer-events: none; }
  .xbtn svg { width: 14px; height: 14px; flex: none; }
  .xfoot { max-width: 900px; margin: 0 auto; display: grid; grid-template-columns: 1fr 1fr; gap: 12px; padding-block: 8px 44px;
    padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); font-family: var(--xn-text); }
  .xfoot a { display: block; min-width: 0; padding: 14px 18px; border-radius: 16px; border: 1px solid var(--xn-line); background: var(--xn-panel);
    color: var(--xn-fg); text-decoration: none; box-shadow: var(--xn-shadow); transition: border-color .2s ease, transform .25s cubic-bezier(.2,.8,.2,1); }
  .xfoot a:hover { border-color: var(--xn-bl); transform: translateY(-1px); }
  .xfoot a.next { text-align: right; grid-column: 2; }
  .xfoot small { display: block; font-size: 12.5px; color: var(--xn-soft); margin-bottom: 3px; }
  .xfoot b { display: block; font: 600 15.5px/1.3 var(--xn-display); text-wrap: balance; }
  @media (max-width: 640px) { .xnav-where { display: none; } .xnav-in { justify-content: space-between; } .xnav-in .xsp { flex: 1; }
    .xfoot { grid-template-columns: 1fr; } .xfoot a.next { grid-column: 1; } }
  @media (prefers-reduced-motion: reduce) { .xbtn, .xfoot a { transition: none; } }
"""

CHEV_L = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg>'
CHEV_R = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3l5 5-5 5"/></svg>'
GRID = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="2" y="2" width="5" height="5" rx="1.3"/><rect x="9" y="2" width="5" height="5" rx="1.3"/><rect x="2" y="9" width="5" height="5" rx="1.3"/><rect x="9" y="9" width="5" height="5" rx="1.3"/></svg>'

def e(s): return html.escape(s, quote=True)

def nav_top(course, k, n, prev, nxt):
    def btn(p, label, icon_first):
        if not p: return f'<span class="xbtn" aria-disabled="true">{CHEV_L + label if icon_first else label + CHEV_R}</span>'
        inner = CHEV_L + label if icon_first else label + CHEV_R
        return f'<a class="xbtn" href="{p[0]}.html" title="{e(p[2])}">{inner}</a>'
    return (f'<nav class="xnav" aria-label="Explorers"><div class="xnav-in">'
            f'<a class="xbtn" href="./">{GRID}All explorers</a>'
            f'<span class="xnav-where">{e(course)}, {k} of {n}</span><span class="xsp"></span>'
            f'{btn(prev, "Previous", True)}{btn(nxt, "Next", False)}</div></nav>')

def nav_foot(prev, nxt):
    a = f'<a class="prev" href="{prev[0]}.html"><small>Previous</small><b>{e(prev[2])}</b></a>' if prev else ''
    b = f'<a class="next" href="{nxt[0]}.html"><small>Next</small><b>{e(nxt[2])}</b></a>' if nxt else ''
    return f'<nav class="xfoot" aria-label="Previous and next explorer">{a}{b}</nav>'

INDEX_CSS = TOKENS + """
  html { -webkit-font-smoothing: antialiased; color-scheme: light dark; }
  body { margin: 0; background: var(--xn-bg); color: var(--xn-fg); font: 16px/1.55 var(--xn-text); }
  main { max-width: 820px; margin: 0 auto; padding-block: clamp(36px, 8vw, 84px) 64px;
    padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }
  h1 { font: 700 clamp(34px, 6.4vw, 54px)/1.04 var(--xn-display); letter-spacing: -.03em; margin: 0 0 14px; text-wrap: balance; }
  .lede { font-size: clamp(16px, 2.2vw, 19px); color: var(--xn-soft); max-width: 56ch; margin: 0; }
  section { margin-top: clamp(34px, 6vw, 54px); }
  h2 { display: flex; align-items: baseline; gap: 10px; font: 600 15px/1.2 var(--xn-text); color: var(--xn-soft); margin: 0 0 12px; }
  h2 span { font-weight: 400; font-variant-numeric: tabular-nums; }
  ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
  li a { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 6px 18px; padding: 18px 20px; border-radius: 18px;
    background: var(--xn-panel); border: 1px solid var(--xn-line); box-shadow: var(--xn-shadow); color: inherit; text-decoration: none;
    transition: transform .3s cubic-bezier(.2,.8,.2,1), border-color .2s ease; }
  li a:hover { transform: translateY(-2px); border-color: var(--xn-bl); }
  li a:active { transform: scale(.992); }
  li a:focus-visible { outline: 2px solid var(--xn-bl); outline-offset: 3px; }
  .q { font: 600 clamp(18px, 2.6vw, 21px)/1.25 var(--xn-display); letter-spacing: -.01em; text-wrap: balance; }
  .d { grid-column: 1; color: var(--xn-soft); font-size: 14.5px; }
  .d i { font-style: normal; white-space: nowrap; }
  .d i::before { content: ""; display: inline-block; width: 3px; height: 3px; border-radius: 50%; background: currentColor; vertical-align: middle; margin: 0 9px 2px 7px; opacity: .6; }
  .go { grid-column: 2; grid-row: 1 / span 2; display: inline-flex; align-items: center; gap: 6px; height: 38px; padding: 0 16px; border-radius: 999px;
    background: var(--xn-bl-soft); color: var(--xn-bl); font: 600 14px/1 var(--xn-text); transition: background .2s ease, color .2s ease; }
  .go svg { width: 14px; height: 14px; }
  li a:hover .go { background: var(--xn-bl); color: var(--xn-panel); }
  footer { margin-top: 48px; font-size: 13.5px; color: var(--xn-soft); max-width: 60ch; }
  @media (max-width: 560px) { li a { grid-template-columns: 1fr; padding: 16px; } .go { grid-column: 1; grid-row: auto; justify-self: start; margin-top: 6px; }
    .d i { display: block; } .d i::before { display: none; } }
  @media (prefers-reduced-motion: reduce) { li a, .go { transition: none; } }
"""

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.iterdir():          # keep .vercel (the link to the Vercel project) across rebuilds
        if f.name != ".vercel": shutil.rmtree(f) if f.is_dir() else f.unlink()
    flat = [(c, i, len(ps), p) for c, ps in COURSES for i, p in enumerate(ps, 1)]
    for idx, (course, k, n, page) in enumerate(flat):
        slug, rel = page[0], page[1]
        src = (VAULT / rel).read_text(encoding="utf-8")
        prev = flat[idx - 1][3] if idx > 0 else None
        nxt = flat[idx + 1][3] if idx + 1 < len(flat) else None
        assert src.count("<body>") == 1 and "</body>" in src and "</head>" in src, rel
        out = src.replace("</head>", f"<style>{NAV_CSS}</style>\n</head>", 1)
        out = out.replace("<body>", "<body>\n" + nav_top(course, k, n, prev, nxt), 1)
        head, sep, tail = out.rpartition("</body>")
        out = head + nav_foot(prev, nxt) + "\n" + sep + tail
        (OUT / f"{slug}.html").write_text(out, encoding="utf-8")
    sections = ""
    for course, pages in COURSES:
        rows = "".join(
            f'<li><a href="{s}.html"><span class="q">{e(q)}</span>'
            f'<span class="go">Open{CHEV_R}</span>'
            f'<span class="d">{e(d)}<i>{e(src)}</i></span></a></li>' for s, _, q, d, src in pages)
        count = f"{len(pages)} explorer" + ("s" if len(pages) != 1 else "")
        sections += f'<section><h2>{e(course)}<span>{count}</span></h2><ul>{rows}</ul></section>'
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Concept Explorers</title>
<meta name="description" content="Interactive diagrams for formulas from Building Stress Analysis, Continuum Mechanics and Fluid Mechanics.">
{FONTS}
<style>{INDEX_CSS}</style>
</head>
<body>
<main>
<h1>What do those symbols mean in those equations?</h1>
<p class="lede">Interactive diagrams for formulas from Building Stress Analysis, Continuum Mechanics and Fluid Mechanics. Pick a question and drag the slider.</p>
{sections}
<footer>Each page uses the numbers from the exercise named beside it.</footer>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(index, encoding="utf-8")
    (OUT / "vercel.json").write_text(json.dumps({"cleanUrls": True, "trailingSlash": False}, indent=2) + "\n")
    print("built", len(flat), "pages + index in", OUT)

if __name__ == "__main__":
    build()
