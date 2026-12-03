#!/usr/bin/env python3
"""One presentation deck in the Neo-Grid Bold system, plus speaker notes.

Design: 1920x1080 canvas, 12x8 grid inset 40px with 12px gaps, three panel
fills (paper / ink / lemon), Space Grotesk 700 uppercase display, JetBrains
Mono uppercase labels, zero radius, zero shadows.
"""
import html
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# Deliverables live under docs/; this file is a tool that writes them.
DOCS = os.path.join(HERE, os.pardir, "docs")
DOCS_SLIDES = os.path.join(DOCS, "slides")
DOCS_REPORTS = os.path.join(DOCS, "reports")
OUT = DOCS_SLIDES
DECK = "AlbinRushiti_TicTacToeAI_Deck"
NOTES = "AlbinRushiti_TicTacToeAI_SpeakerNotes"

CSS = """
@font-face { font-family: "Space Grotesk"; font-style: normal; font-weight: 300 700;
  src: url(../fonts/SpaceGrotesk-latin.woff2) format("woff2"); }
@font-face { font-family: "Space Grotesk"; font-style: normal; font-weight: 300 700;
  src: url(../fonts/SpaceGrotesk-latin-ext.woff2) format("woff2");
  unicode-range: U+0100-02BA, U+1E00-1E9F, U+2020, U+20A0-20AB; }

:root { --bg:#ECECE8; --ink:#0A0A0A; --paper:#F5F4EF; --accent:#E6FF3D; --muted:#8A8A85; }
@page { size: 1920px 1080px; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin:0; padding:0; background:#1a1a1a; }
body { font-family:"Space Grotesk", Arial, sans-serif; color:var(--ink); }
h1,h2,h3,p { margin:0; }

section.slide { position:relative; width:1920px; height:1080px; background:var(--bg);
  overflow:hidden; page-break-after:always; break-after:page; }
section.slide:last-of-type { page-break-after:auto; break-after:auto; }
.frame { position:absolute; inset:40px; display:grid;
  grid-template-columns:repeat(12,1fr); grid-template-rows:repeat(8,1fr); gap:12px; }
.card { background:var(--paper); position:relative; overflow:hidden; padding:28px 32px; }
.card.ink { background:var(--ink); color:var(--paper); }
.card.lemon { background:var(--accent); color:var(--ink); }
.card.bare { padding:0; }
.card.c { display:flex; flex-direction:column; justify-content:center; }
.card.sb { display:flex; flex-direction:column; justify-content:space-between; }

.display { font-weight:700; font-size:132px; line-height:.92; letter-spacing:-.02em; text-transform:uppercase; }
.title { font-weight:700; font-size:88px; line-height:.95; letter-spacing:-.015em; text-transform:uppercase; }
.subtitle { font-weight:700; font-size:56px; line-height:1; letter-spacing:-.01em; text-transform:uppercase; }
.ch { font-weight:700; font-size:44px; line-height:1; letter-spacing:-.01em; text-transform:uppercase; }
.ch3 { font-weight:700; font-size:30px; line-height:1.05; letter-spacing:-.005em; text-transform:uppercase; }
.body { font-size:28px; line-height:1.35; font-weight:400; }
.body.sm { font-size:22px; line-height:1.4; }
.label { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:24px;
  letter-spacing:.08em; text-transform:uppercase; opacity:.7; }
.label.xs { font-size:14px; letter-spacing:.12em; }
.label.sm { font-size:16px; letter-spacing:.1em; }
.stat { font-weight:700; font-size:156px; line-height:.86; letter-spacing:-.03em; }
.stat.lg { font-size:240px; letter-spacing:-.04em; }
.stat.sm { font-size:96px; letter-spacing:-.025em; }
.stat.xs { font-size:72px; letter-spacing:-.02em; }
mark { background:var(--accent); color:var(--ink); padding:0 8px; }
.card.lemon mark { background:var(--ink); color:var(--accent); }
em { font-style:normal; color:var(--accent); }

.pagenum { position:absolute; left:0; bottom:0; background:var(--paper); color:var(--ink);
  font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:24px;
  padding:14px 22px; letter-spacing:.04em; z-index:5; }
.pagenum.invert { background:var(--ink); color:var(--paper); }
.pagenum.lemon { background:var(--accent); color:var(--ink); }
.corner { position:absolute; top:22px; right:22px; width:36px; height:36px; display:grid;
  grid-template-columns:1fr 1fr; grid-template-rows:1fr 1fr; gap:4px; }
.corner i { background:currentColor; }
.corner i:nth-child(2), .corner i:nth-child(3) { background:transparent; }
.blockmark { width:96px; height:96px; display:grid; grid-template-columns:1fr 1fr;
  grid-template-rows:1fr 1fr; gap:8px; }
.blockmark i { background:currentColor; }
.blockmark i:nth-child(2), .blockmark i:nth-child(3) { background:transparent; }

pre { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:23px;
  line-height:1.5; margin:0; white-space:pre; letter-spacing:0; }
pre.sm { font-size:19px; line-height:1.5; }
pre .c { opacity:.5; }
pre .k { color:var(--accent); }
.card.lemon pre .k, .card pre .k { color:inherit; font-weight:700; }
.card.ink pre .k { color:var(--accent); }

table { width:100%; border-collapse:collapse; }
td, th { padding:14px 16px; text-align:left; font-size:24px;
  border-bottom:1.5px solid var(--ink); border-right:1.5px solid var(--ink); }
td:last-child, th:last-child { border-right:0; }
tr:last-child td { border-bottom:0; }
th { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:15px;
  letter-spacing:.12em; text-transform:uppercase; font-weight:400; opacity:.75; }
td.k { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:16px;
  letter-spacing:.1em; text-transform:uppercase; opacity:.8; width:230px; }
td.n { font-variant-numeric:tabular-nums; font-weight:700; }
.card.ink td, .card.ink th { border-color:rgba(245,244,239,.45); }
table.tight td, table.tight th { padding:10px 14px; font-size:21px; }

.pill { display:inline-block; font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:15px; letter-spacing:.1em; text-transform:uppercase; padding:7px 13px; }
.pill.yes { background:var(--accent); color:var(--ink); }
.pill.no { background:var(--ink); color:var(--paper); }
.pill.part { background:transparent; color:var(--ink); border:1.5px solid var(--ink); }
.card.ink .pill.part { color:var(--paper); border-color:var(--paper); }

img.shot { width:100%; height:100%; object-fit:cover; object-position:top left; display:block; }
.bar { height:34px; background:var(--ink); }
.bar.lemon { background:var(--accent); border:1.5px solid var(--ink); }
.barrow { display:flex; align-items:center; gap:14px; margin-bottom:12px; }
.barrow .bl { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:16px; letter-spacing:.08em; width:118px; text-transform:uppercase; }

/* ------------------------------------------------ classifier flow slide */
.flow-lab { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:14px; letter-spacing:.12em; text-transform:uppercase; opacity:.62; }
.card.ink .flow-lab { opacity:.6; }
.flow-cap { font-size:19px; line-height:1.3; margin-top:auto; }

.mini-board { display:grid; grid-template-columns:repeat(3,80px); grid-auto-rows:80px;
  gap:7px; margin:26px auto 0; }
.mini-board div { background:var(--paper); border:1.5px solid var(--ink);
  display:flex; align-items:center; justify-content:center;
  font-weight:700; font-size:40px; line-height:1; }
.mini-board div.x { background:var(--ink); color:var(--paper); border-color:var(--ink); }
.mini-board div.o { background:var(--accent); color:var(--ink); }

.feat { margin-top:26px; }
.feat .frow { display:flex; align-items:center; gap:8px; margin-bottom:12px; }
.feat .fname { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:12px; letter-spacing:.1em; text-transform:uppercase; width:62px; opacity:.6; }
.feat i { width:25px; height:25px; background:rgba(245,244,239,.16); display:block; }
.feat i.on { background:var(--accent); }

.net { margin-top:20px; }
.net svg { width:100%; height:300px; display:block; }
.net line { stroke:var(--ink); stroke-opacity:.17; stroke-width:1; }
.net circle { fill:var(--ink); }
.net circle.acc { fill:var(--accent); stroke:var(--ink); stroke-width:1.5; }

.outs { margin-top:24px; }
.outs .orow { display:flex; align-items:center; gap:10px; margin-bottom:11px; }
.outs .on { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:13px; width:16px; opacity:.6; }
.outs .obar { height:25px; background:var(--ink); }
.outs .orow.win .obar { background:var(--accent); border:1.5px solid var(--ink); }
.outs .ov { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:13px; font-weight:500; }
.outs .orow.dead .obar { background:rgba(10,10,10,.14); }
.outs .orow.dead .ov { opacity:.4; }

/* ------------------------------------------------------- speed compare */
.race { margin-top:4px; }
.race .rrow { margin-bottom:26px; }
.race .rhead { display:flex; align-items:baseline; gap:14px; }
.race .rname { font-weight:700; font-size:27px; text-transform:uppercase; letter-spacing:-.01em; }
.race .rnum { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:21px; margin-left:auto; font-weight:500; }
.race .rtrack { height:27px; background:rgba(10,10,10,.08); margin-top:9px; position:relative; }
.race .rfill { height:100%; background:var(--ink); }
.race .rrow.me .rfill { background:var(--accent); border:1.5px solid var(--ink); }
.race .rnote { font-size:17px; line-height:1.3; margin-top:7px; opacity:.72; }

.barrow .bv { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:17px; font-weight:500; }
"""

NOTES_CSS = """
@page { size: A4; margin: 14mm 14mm 12mm; }
* { box-sizing:border-box; }
body { font-family:"Liberation Sans",Arial,sans-serif; color:#0A0A0A; font-size:10pt;
  line-height:1.4; margin:0; }
h1 { font-size:16pt; margin:0 0 2px; letter-spacing:-.01em; }
.sub { color:#5f6368; font-size:9pt; margin-bottom:14px; }
.row { display:flex; gap:12px; border-top:1.5px solid #0A0A0A; padding:10px 0; break-inside:avoid; }
.row .n { width:34px; font-weight:700; font-size:15pt; line-height:1; }
.row .b { flex:1; }
.row .t { font-weight:700; font-size:10.5pt; text-transform:uppercase; letter-spacing:.02em; }
.row .say { margin-top:4px; }
.row .meta { margin-top:5px; font-size:8.6pt; color:#5f6368; }
.row .meta b { color:#0A0A0A; }
.fast { background:#E6FF3D; padding:1px 5px; font-size:8pt; font-weight:700;
  letter-spacing:.06em; text-transform:uppercase; }
.box { border:1.5px solid #0A0A0A; padding:9px 11px; margin-bottom:12px; font-size:9.2pt; }
"""


def esc(s):
    return html.escape(str(s))


def code(text, cls=""):
    """Render a code block; |k| marks an accent token, #c# a comment."""
    out = esc(text)
    out = out.replace("|k|", '<span class="k">').replace("|/k|", "</span>")
    out = out.replace("#c#", '<span class="c">').replace("#/c#", "</span>")
    return '<pre class="%s">%s</pre>' % (cls, out)


def pill(kind, text):
    return '<span class="pill %s">%s</span>' % (kind, esc(text))



def mini_board(cells):
    """cells: 9 chars of '.', 'x', 'o'."""
    out = []
    for i, c in enumerate(cells):
        cls = {"x": " class='x'", "o": " class='o'"}.get(c, "")
        g = {"x": "X", "o": "O"}.get(c, "")
        out.append("<div%s style='--p:%d'>%s</div>" % (cls, i, g))
    return '<div class="mini-board">%s</div>' % "".join(out)


def feature_rows(board):
    """27 one-hot squares from the point of view of the player to move."""
    rows = [("empty", [c == "." for c in board]),
            ("mine", [False] * 9),
            ("theirs", [c == "x" for c in board])]
    html_rows = []
    k = 0
    for name, flags in rows:
        cells = []
        for f in flags:
            cells.append("<i class='%s' style='--p:%d'></i>" % ("on" if f else "", k))
            k += 1
        html_rows.append("<div class='frow'><span class='fname'>%s</span>%s</div>"
                         % (name, "".join(cells)))
    return '<div class="feat">%s</div>' % "".join(html_rows)


def network_svg(layers=(6, 8, 8, 5)):
    w, h, pad = 360, 300, 18
    cols = len(layers)
    xs = [pad + i * (w - 2 * pad) / (cols - 1) for i in range(cols)]
    pts = []
    for li, cnt in enumerate(layers):
        step = (h - 2 * pad) / max(1, cnt - 1)
        pts.append([(xs[li], pad + j * step) for j in range(cnt)])
    parts = ['<svg viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid meet">' % (w, h)]
    e = 0
    for li in range(cols - 1):
        for a in pts[li]:
            for b in pts[li + 1]:
                parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" style="--e:%d"/>'
                             % (a[0], a[1], b[0], b[1], e % 24))
                e += 1
    for li, col in enumerate(pts):
        for j, (x, y) in enumerate(col):
            acc = " acc" if li == cols - 1 and j == 2 else ""
            parts.append('<circle class="n%s" cx="%.1f" cy="%.1f" r="6" style="--p:%d"/>'
                         % (acc, x, y, li * 3 + j))
    parts.append("</svg>")
    return '<div class="net">%s</div>' % "".join(parts)


def output_bars(probs, taken=(0,)):
    rows = []
    mx = max(probs)
    for i, p in enumerate(probs):
        dead = i in taken
        win = (not dead) and p == mx
        rows.append(
            "<div class='orow%s%s' style='--p:%d'><span class='on'>%d</span>"
            "<span class='obar' style='--w:%.1f%%; width:%.1f%%'></span>"
            "<span class='ov'>%s</span></div>"
            % (" win" if win else "", " dead" if dead else "", i, i + 1,
               max(2.0, p / mx * 78), max(2.0, p / mx * 78),
               "&mdash;" if dead else "%.1f%%" % p))
    return '<div class="outs">%s</div>' % "".join(rows)


def race_row(name, num, frac, note, me=False):
    return ("<div class='rrow%s'><div class='rhead'><span class='rname'>%s</span>"
            "<span class='rnum'>%s</span></div>"
            "<div class='rtrack'><div class='rfill' style='--w:%.1f%%; width:%.1f%%'></div></div>"
            "<div class='rnote'>%s</div></div>"
            % (" me" if me else "", name, num, frac * 100, frac * 100, note))


# ======================================================================
# Each slide: (css grid panels as raw html, pagenum variant, notes dict)
# ======================================================================
SLIDES = []


def slide(panels, page="", notes=None):
    notes = notes or {}
    SLIDES.append({"panels": panels, "page": page, "notes": notes,
                   "seq": notes.pop("seq", None)})


# ---------------------------------------------------------------- 01 cover
slide("""
<div class="card ink sb" style="grid-column:1/span 3; grid-row:1/span 8;">
  <div class="blockmark" style="color:var(--accent)"><i></i><i></i><i></i><i></i></div>
  <div>
    <div class="label sm" style="opacity:.6">ECS-609</div>
    <div class="label sm" style="opacity:.6">Project bank #36</div>
  </div>
</div>
<div class="card lemon c" style="grid-column:4/span 9; grid-row:1/span 5;">
  <div class="label" style="opacity:.75">Introduction to artificial intelligence</div>
  <h1 class="display" style="margin-top:22px">Tic-tac-toe<br>AI</h1>
</div>
<div class="card c" style="grid-column:4/span 5; grid-row:6/span 3;">
  <div class="subtitle">A classifier,<br>not a chatbot</div>
</div>
<div class="card ink sb" style="grid-column:9/span 4; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">Presented by</div>
  <div>
    <div class="ch">Albin<br>Rushiti</div>
    <div class="label sm" style="margin-top:14px; opacity:.6">Tetovo &middot; week 5</div>
  </div>
</div>
""", "lemon", {
 "t": "Cover",
 "say": "My project is the tic-tac-toe AI from the project bank. The part I want to show today is what the AI actually is — because it is a classifier, and most people assume AI means a chatbot.",
 "time": "8s"})

# ------------------------------------------------------------- 02 the claim
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 3;">
  <h1 class="title">Where is the <mark>AI</mark> in my project?</h1>
</div>
<div class="card ink c" style="grid-column:1/span 4; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.6">It is not</div>
  <div class="ch" style="margin-top:16px">A language<br>model</div>
  <p class="body sm" style="margin-top:20px; opacity:.75">No prompt. No text. Nothing is generated.</p>
</div>
<div class="card c" style="grid-column:5/span 4; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.6">It is not</div>
  <div class="ch" style="margin-top:16px">A search<br>at play time</div>
  <p class="body sm" style="margin-top:20px; opacity:.75">Minimax only labels the training data.</p>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.75">It is</div>
  <div class="ch" style="margin-top:16px">A move<br>classifier</div>
  <p class="body sm" style="margin-top:20px">Board in, nine probabilities out.</p>
</div>
""", "invert", {
 "t": "Where is the AI",
 "say": "Three things it is not, and one thing it is. It is not a language model — there is no prompt and no text anywhere. It is not a search while you play — minimax appears only in training. It is a classifier: it takes a board and returns nine probabilities.",
 "time": "15s", "fast": True})

# -------------------------------------------------- 03 classifier vs LLM
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Classifier <em>vs</em> language model</h1>
</div>
<div class="card bare c" style="grid-column:1/span 12; grid-row:3/span 6; padding:26px 30px;">
<table class="tight">
<tr><th></th><th>My classifier</th><th>A general LLM</th></tr>
<tr><td class="k">Input</td><td>9 cells, as 27 numbers</td><td>Text, as tokens</td></tr>
<tr><td class="k">Output</td><td>A probability for each of 9 moves</td><td>The next token, over ~100,000 of them</td></tr>
<tr><td class="k">Parameters</td><td class="n">21,257</td><td class="n">billions</td></tr>
<tr><td class="k">Trained on</td><td>4,520 labelled board states</td><td>Text scraped at web scale</td></tr>
<tr><td class="k">Right answer</td><td>Known exactly, for every input</td><td>Not defined</td></tr>
<tr><td class="k">Per move</td><td>0.0099 ms, CPU</td><td>~1 s, GPU or paid API</td></tr>
<tr><td class="k">Verifiable</td><td>%s</td><td>%s</td></tr>
</table>
</div>
""" % (pill("yes", "Exhaustively"), pill("no", "Sampled at best")), "", {
 "t": "Classifier vs LLM",
 "say": "Same word, AI, two different machines. A classifier picks one label from a fixed, small set, and for my task the correct label is known for every possible input — so I can check it completely. An LLM predicts the next token out of a hundred thousand, trained on text, with no defined right answer, so it can only ever be spot-checked.",
 "meta": "If asked why not use an LLM: it would cost a second and an API call per move, and could not be proven correct.",
 "time": "25s"})

# ------------------------------------------------------------- 04 the model
slide("""
<div class="card c" style="grid-column:1/span 7; grid-row:1/span 2;">
  <div class="label sm" style="opacity:.6">The whole model</div>
  <h1 class="subtitle" style="margin-top:10px">Four lines<br>of arithmetic</h1>
</div>
<div class="card lemon c" style="grid-column:8/span 5; grid-row:1/span 2;">
  <div class="stat sm">21,257</div>
  <div class="label sm" style="margin-top:8px; opacity:.75">Parameters &middot; 83 KB on disk</div>
</div>
<div class="card ink" style="grid-column:1/span 7; grid-row:3/span 6;">
  %s
</div>
<div class="card sb" style="grid-column:8/span 5; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Shape</div>
  <div class="ch3">27 &rarr; 128 &rarr; 128 &rarr; 9</div>
  <p class="body sm">Empty, mine, theirs for each of nine cells. Always from the point of view of whoever is to move, so one model plays both sides.</p>
</div>
<div class="card ink c" style="grid-column:8/span 5; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">Illegal moves</div>
  <div class="ch3" style="margin-top:10px">Masked before<br>the softmax</div>
  <p class="body sm" style="margin-top:16px; opacity:.75">It cannot propose an occupied cell. That is structural, not learned.</p>
</div>
""" % code("""#c## 27 features in, 9 move scores out#/c#
def |k|logits|/k|(board):
    h = encode(board)
    for W, b in layers:
        h = h @ W + b
        h = |k|maximum|/k|(h, 0.0)   #c# relu#/c#
    return h

#c## mask, then softmax over legal cells#/c#
p = |k|softmax|/k|(h / T, mask)"""), "", {
 "t": "The model",
 "say": "This is the entire model. Twenty-one thousand numbers, eighty-three kilobytes, four lines of arithmetic. Occupied cells are masked out before the softmax, so proposing an illegal move is structurally impossible rather than something it had to learn.",
 "meta": "T is the temperature — that one symbol is the difficulty setting, slide 9.",
 "time": "20s"})

# ------------------------------------------------- 04b how it works (flow)
slide("""
<div class="card c" style="grid-column:1/span 9; grid-row:1/span 1;">
  <h1 class="subtitle">One board in, nine numbers out</h1>
</div>
<div class="card lemon c" style="grid-column:10/span 3; grid-row:1/span 1;">
  <div class="ch3">One pass.<br>No branching.</div>
</div>

<div class="card sb" style="grid-column:1/span 3; grid-row:2/span 5;">
  <div><div class="flow-lab">1 &middot; Input</div>%s</div>
  <div class="flow-cap">The position on the board. Nothing else &mdash; no history, no text.</div>
</div>

<div class="card ink sb" style="grid-column:4/span 3; grid-row:2/span 5;">
  <div><div class="flow-lab">2 &middot; Encode</div>%s</div>
  <div class="flow-cap">27 ones and zeros: empty, mine, theirs for each cell &mdash; always from the point of view of whoever moves next.</div>
</div>

<div class="card sb" style="grid-column:7/span 3; grid-row:2/span 5;">
  <div><div class="flow-lab">3 &middot; Multiply</div>%s</div>
  <div class="flow-cap">27 &rarr; 128 &rarr; 128 &rarr; 9. About 21 thousand multiply-adds, the same number every single move.</div>
</div>

<div class="card sb" style="grid-column:10/span 3; grid-row:2/span 5;">
  <div><div class="flow-lab">4 &middot; Output</div>%s</div>
  <div class="flow-cap">A probability for every cell. Occupied cells are masked to zero before the softmax.</div>
</div>

<div class="card ink c" style="grid-column:1/span 4; grid-row:7/span 2;">
  <div class="flow-lab">What it gives us &middot; 1</div>
  <div class="ch3" style="margin-top:10px">Take the highest<br>&rarr; unbeatable</div>
</div>
<div class="card lemon c" style="grid-column:5/span 4; grid-row:7/span 2;">
  <div class="flow-lab">What it gives us &middot; 2</div>
  <div class="ch3" style="margin-top:10px">Flatten the curve<br>&rarr; difficulty</div>
</div>
<div class="card c" style="grid-column:9/span 4; grid-row:7/span 2;">
  <div class="flow-lab">What it gives us &middot; 3</div>
  <div class="ch3" style="margin-top:10px">Read the height<br>&rarr; confidence</div>
</div>
""" % (mini_board("x........"),
       feature_rows("x........"),
       network_svg(),
       output_bars([0.0, 9.2, 7.7, 7.2, 43.0, 7.4, 8.7, 8.0, 8.7])), "", {
 "t": "How it works",
 "say": "This is one real move. The board goes in as twenty-seven ones and zeros \u2014 empty, mine, theirs for each cell, always from the point of view of whoever moves next. That runs through two layers, about twenty-one thousand multiply-adds, and nine numbers come out. Occupied cells are forced to zero. Here it wants the centre at forty-three percent. From that one curve I get three things: take the highest and it is unbeatable, flatten it and I get difficulty, read its height and I get confidence.",
 "meta": "Real numbers: this is the position after X opens in the corner, and 43.0% is what the deployed model actually returns.",
 "time": "35s", "seq": 3400})

# --------------------------------------------------------- 04c why so fast
slide("""
<div class="card c" style="grid-column:1/span 8; grid-row:1/span 2;">
  <h1 class="title">Why it is <mark>fast</mark></h1>
</div>
<div class="card ink c" style="grid-column:9/span 4; grid-row:1/span 2;">
  <div class="ch3">The work per move<br>never changes</div>
</div>

<div class="card sb" style="grid-column:1/span 7; grid-row:3/span 6;">
  <div><div class="flow-lab">Time for one move &middot; logarithmic scale</div>
  <div class="race">%s%s%s</div></div>
  <div><div class="stat sm">~100,000&times;</div>
  <div class="flow-lab" style="margin-top:8px">Faster per move than a language model, on these figures</div></div>
</div>

<div class="card bare c" style="grid-column:8/span 5; grid-row:3/span 6; padding:28px 32px;">
  <div class="flow-lab">Where the difference comes from</div>
  <table class="tight" style="margin-top:16px">
   <tr><td class="k">Classifier</td><td>One pass of fixed size. The answer is the output layer.</td></tr>
   <tr><td class="k">Search</td><td>Work grows with how much of the game tree is left.</td></tr>
   <tr><td class="k">Language model</td><td>A far larger pass, repeated once per token generated, then the text still has to be parsed into a move.</td></tr>
  </table>
  <p class="body sm" style="margin-top:22px; opacity:.75">The classifier is not clever. It is small, and it does the same small thing every time.</p>
</div>
""" % (race_row("Classifier", "0.0099 ms", 0.30,
                "21,257 multiply-adds. Measured on the host.", me=True),
       race_row("Minimax, cold solve", "9.76 ms", 0.62,
                "Searches the tree from the empty board. Measured on the host."),
       race_row("Language model", "~1,000 ms", 1.0,
                "Billions of parameters, one pass per token. Typical figure, not measured here.")), "", {
 "t": "Why it is fast",
 "say": "Speed is not cleverness here, it is size. The classifier does twenty-one thousand multiply-adds and stops \u2014 the same work for every move, nine hundredths of a millisecond. A search has to explore whatever is left of the game tree. A language model runs a pass that is millions of times larger, and it runs it again for every token it writes, and then you still have to parse the text into a move.",
 "meta": "Be precise if asked: the first two numbers I measured on the Mac mini; the language-model figure is a typical order of magnitude and I label it as such on the slide.",
 "time": "25s", "seq": 2600})

# -------------------------------------------------------------- 05 the data
slide("""
<div class="card lemon c" style="grid-column:1/span 5; grid-row:1/span 4;">
  <div class="stat lg">4,520</div>
  <div class="label" style="margin-top:14px; opacity:.75">Board states, all of them</div>
</div>
<div class="card c" style="grid-column:6/span 7; grid-row:1/span 4;">
  <h1 class="subtitle">No dataset was<br>collected</h1>
  <p class="body" style="margin-top:22px">Every position the game can reach is enumerated, then solved exactly by minimax. The labels are ground truth, not opinion.</p>
</div>
<div class="card ink" style="grid-column:1/span 7; grid-row:5/span 4;">
  %s
</div>
<div class="card sb" style="grid-column:8/span 5; grid-row:5/span 4;">
  <div>
    <div class="label sm" style="opacity:.6">The label is not one-hot</div>
    <p class="body sm" style="margin-top:14px">A good move keeps most of the mass, a weak move keeps a little, in proportion to how weak it is.</p>
  </div>
  <div>
    <div class="ch3">That one choice<br>is what gives me<br><mark>three difficulties</mark></div>
  </div>
</div>
""" % code("""#c## every legal move, scored exactly#/c#
score = {c: -|k|negamax|/k|(play(board, c, me))
         for c in legal_moves(board)}

#c## soft target, not a single best move#/c#
target = |k|softmax|/k|(0.6 * score)

#c## empty board -> all nine moves draw#/c#
#c## -> 11.1% each. checked by hand.#/c#""", "sm"), "", {
 "t": "The data",
 "say": "There was no data collection. The game has four thousand five hundred and twenty reachable positions, so I generated all of them and solved each one exactly. The label for a position is not the single best move — it is a distribution weighted by how good each move is. Remember that choice; it pays off two slides later.",
 "meta": "Hand-check to quote: on an empty board all nine moves draw, so each gets 11.1 percent.",
 "time": "20s"})

# ------------------------------------------------------ 06 baseline vs AI
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Baseline <em>vs</em> AI model</h1>
</div>
<div class="card c" style="grid-column:1/span 6; grid-row:3/span 6;">
  <div class="label sm" style="opacity:.6">The non-AI baseline</div>
  <div class="ch" style="margin-top:14px">Minimax</div>
  <p class="body" style="margin-top:20px">Searches the game tree every move. Learns nothing. Always exact.</p>
  <div style="margin-top:28px">
    %s %s
  </div>
  <div class="label sm" style="margin-top:28px; opacity:.6">Also does the labelling</div>
</div>
<div class="card lemon c" style="grid-column:7/span 6; grid-row:3/span 6;">
  <div class="label sm" style="opacity:.75">The AI component</div>
  <div class="ch" style="margin-top:14px">The classifier</div>
  <p class="body" style="margin-top:20px">Searches nothing. Learned the answers once. Returns a distribution.</p>
  <div style="margin-top:28px">
    %s %s
  </div>
  <div class="label sm" style="margin-top:28px; opacity:.75">Same inputs, same tests, same games</div>
</div>
""" % (pill("part", "Exact"), pill("no", "No learning"),
       pill("part", "Learned"), pill("yes", "Graded difficulty")), "", {
 "t": "Baseline vs AI",
 "say": "The course asks for a non-AI baseline and an AI component, compared under the same conditions. My baseline is minimax — exact, learns nothing, searches every move. My AI component is the classifier — learned once, searches nothing. Both see identical positions and identical tests.",
 "time": "15s", "fast": True})

# -------------------------------------------------------- 07 test run: train
slide("""
<div class="card c" style="grid-column:1/span 8; grid-row:1/span 2;">
  <div class="label sm" style="opacity:.6">Test run 1 &middot; training, on the Mac mini</div>
  <h1 class="subtitle" style="margin-top:10px">It learned the<br>oracle exactly</h1>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:1/span 2;">
  <div class="stat sm">100%%</div>
  <div class="label sm" style="margin-top:8px; opacity:.75">4,520 of 4,520 positions</div>
</div>
<div class="card ink" style="grid-column:1/span 12; grid-row:3/span 4;">
  %s
</div>
<div class="card c" style="grid-column:1/span 12; grid-row:7/span 2;">
  <p class="body">On every position the game can present, the model's highest-probability move is a move minimax agrees is optimal.</p>
</div>
""" % code("""$ ssh mini 'cd ~/ttt-ai && python3 train.py'

building dataset from the minimax oracle ...
  4520 positions, 0.0s
  epoch    1  loss 1.34373  optimal-move accuracy 0.4987
  epoch 1000  loss 0.81273  optimal-move accuracy |k|1.0000|/k|
  epoch 4000  loss 0.80773  optimal-move accuracy |k|1.0000|/k|
done in 13.5s -- final optimal-move accuracy |k|1.0000 (4520/4520)|/k|"""), "invert", {
 "t": "Test run 1 — training",
 "say": "First test run. Training takes thirteen and a half seconds on the Mac mini, and it ends at a hundred percent agreement with the oracle on all four thousand five hundred and twenty positions.",
 "meta": "If asked about overfitting: say it openly — the dataset is the complete population of positions, so this measures faithfulness to the oracle, not generalisation. That is the goal here.",
 "time": "15s"})

# --------------------------------------------------------- 08 test run: proof
slide("""
<div class="card c" style="grid-column:1/span 8; grid-row:1/span 2;">
  <div class="label sm" style="opacity:.6">Test run 2 &middot; every possible game</div>
  <h1 class="subtitle" style="margin-top:10px">Proved, not<br>sampled</h1>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:1/span 2;">
  <div class="stat">0</div>
  <div class="label sm" style="margin-top:8px; opacity:.75">Losses, over 2,250 positions</div>
</div>
<div class="card ink" style="grid-column:1/span 7; grid-row:3/span 6;">
  %s
</div>
<div class="card sb" style="grid-column:8/span 5; grid-row:3/span 6;">
  <div>
    <div class="label sm" style="opacity:.6">Why this is a proof</div>
    <p class="body sm" style="margin-top:14px">Hard play is deterministic, so the set of games against it is finite. I walk all of them instead of sampling.</p>
  </div>
  <div>
    <div class="label sm" style="opacity:.6">And statistically</div>
    <div class="ch3" style="margin-top:12px">2,000 games<br>vs perfect play</div>
    <div style="margin-top:16px">%s</div>
  </div>
</div>
""" % (code("""$ ssh mini '... python3 evaluate.py'

  hard   vs random    win 86.2%  draw 13.8%  loss |k|0.0%|/k|
  hard   vs perfect   win  0.0%  draw |k|100.0%|/k|  loss  0.0%

exhaustive check, every opponent line:
  as X: 133 wins,  18 draws, |k|0 losses|/k|  (414 nodes)
  as O: 366 wins, 227 draws, |k|0 losses|/k| (1836 nodes)
RESULT: |k|hard is unbeatable|/k|""", "sm"),
       pill("yes", "100% drawn")), "invert", {
 "t": "Test run 2 — the proof",
 "say": "Second test run. Because the hard level never randomises, the set of games anyone could play against it is finite — so I walked every single one, as X and as O. Two thousand two hundred and fifty positions, zero losses. That is a proof for this policy, not a statistic.",
 "time": "18s", "fast": True})

# --------------------------------------------------------- 09 the finding
slide("""
<div class="card c" style="grid-column:1/span 7; grid-row:1/span 3;">
  <div class="label sm" style="opacity:.6">The result that changed the project</div>
  <h1 class="title" style="margin-top:12px">96% accurate<br>and it <mark>loses</mark></h1>
</div>
<div class="card ink c" style="grid-column:8/span 5; grid-row:1/span 3;">
  <div class="stat" style="color:var(--accent)">29.3%</div>
  <div class="label sm" style="margin-top:10px; opacity:.7">Of its games lost, at 96% accuracy</div>
</div>
<div class="card bare c" style="grid-column:1/span 12; grid-row:4/span 3; padding:22px 30px;">
<table class="tight">
<tr><th>Same data, only the hidden layers change</th><th>Params</th><th>Accuracy</th><th>Losing lines</th><th>vs perfect play</th></tr>
<tr><td>Linear, no hidden layer</td><td class="n">252</td><td class="n">64.6%</td><td class="n">484</td><td>100% lost</td></tr>
<tr><td>MLP, 16 hidden units</td><td class="n">601</td><td class="n">96.0%</td><td class="n">35</td><td>29.3% lost</td></tr>
<tr><td>MLP 128-128 &middot; deployed</td><td class="n">21,257</td><td class="n">100%</td><td class="n">0</td><td>100% drawn</td></tr>
</table>
</div>
<div class="card lemon c" style="grid-column:1/span 12; grid-row:7/span 2;">
  <p class="body">A game is a chain. One wrong move in a critical position is not averaged away, so accuracy is the wrong acceptance test &mdash; the losing-line count is.</p>
</div>
""", "", {
 "t": "The finding",
 "say": "This is the result I did not expect. I trained the same thing at three sizes. The middle one reaches ninety-six percent accuracy and still loses nearly a third of its games, with thirty-five distinct losing lines. A game is a chain, so one error in a critical position is not averaged away. I stopped using accuracy as my acceptance test and switched to the exhaustive losing-line count.",
 "meta": "This is the strongest slide for marks — it falsified my own hypothesis. Do not rush it.",
 "time": "25s"})

# ------------------------------------------------------- 10 difficulty knob
slide("""
<div class="card c" style="grid-column:1/span 5; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Optional extension</div>
  <h1 class="subtitle" style="margin-top:12px">Difficulty is<br>one number</h1>
  <p class="body" style="margin-top:24px">Same weights, three levels. Nothing is handicapped and no random move is ever injected.</p>
  <div style="margin-top:26px">%s</div>
  <p class="body sm" style="margin-top:26px; opacity:.75">A weak move at easy is a move the model itself ranked highly enough to sample.</p>
</div>
<div class="card" style="grid-column:6/span 7; grid-row:1/span 5;">
  <div class="label sm" style="opacity:.6">Blunder rate as temperature rises</div>
  <div style="margin-top:26px">
    %s
  </div>
</div>
<div class="card ink c" style="grid-column:6/span 7; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">The three shipped levels</div>
  <table class="tight" style="margin-top:12px">
   <tr><td>Easy</td><td class="n">T 6.0</td><td class="n">45.5%%</td><td>sampled</td></tr>
   <tr><td>Medium</td><td class="n">T 0.75</td><td class="n">12.2%%</td><td>sampled</td></tr>
   <tr><td>Hard</td><td class="n">T 0</td><td class="n">0.0%%</td><td>argmax</td></tr>
  </table>
</div>
""" % (code("p = softmax(logits / |k|T|/k|)"),
       "".join('<div class="barrow"><span class="bl">T = %s</span>'
               '<span class="bar %s" style="width:%dpx"></span>'
               '<span class="bv">%s</span></div>'
               % (t, "lemon" if t in ("0.75", "6.00") else "", int(v * 7.4) + 4, "%.1f%%" % v)
               for t, v in [("0.00", 0.0), ("0.25", 1.1), ("0.50", 6.7), ("0.75", 12.9),
                            ("1.00", 19.2), ("2.00", 32.7), ("4.00", 42.0), ("6.00", 45.5)])), "", {
 "t": "Difficulty",
 "say": "The optional extension in the project bank was difficulty levels. Because the labels were a distribution, I get them from one number: the temperature I divide the scores by. Zero is the unbeatable level, six is the easy one. Same weights throughout — nothing is handicapped.",
 "time": "18s"})

# ------------------------------------------------------------- 11 the verdict
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Did the AI beat the <mark>baseline</mark>?</h1>
</div>
<div class="card c" style="grid-column:1/span 4; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Strength</div>
  <div class="stat xs" style="margin-top:12px">Tie</div>
  <p class="body sm" style="margin-top:14px">Both never lose. Both draw perfect play 100% of the time.</p>
</div>
<div class="card ink c" style="grid-column:5/span 4; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Speed and exploitation</div>
  <div class="stat xs" style="margin-top:12px; color:var(--accent)">Baseline</div>
  <p class="body sm" style="margin-top:14px">Minimax is faster warm and beats weak players more often: 91.0% against 85.6%.</p>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.75">Graded difficulty, confidence</div>
  <div class="stat xs" style="margin-top:12px">Model</div>
  <p class="body sm" style="margin-top:14px">One mechanism gives three verified levels and a confidence per move.</p>
</div>
<div class="card c" style="grid-column:1/span 12; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">Honest answer</div>
  <p class="body" style="margin-top:14px; font-size:34px; line-height:1.3">For a solved game this small, the classifier does not beat exact search on strength &mdash; and I report that rather than hide it. What it buys is one calibrated model where the baseline would need a second mechanism.</p>
</div>
""", "", {
 "t": "Verdict",
 "say": "Honest answer: no. On a game this small, exact search ties the model on strength and beats it slightly on speed and on punishing weak players. I report that rather than hide it. What the model buys is one calibrated mechanism where the baseline would need a second one bolted on.",
 "meta": "Expect a question here. The rubric rewards reporting a result against your own method — say that you chose to.",
 "time": "20s"})

# ---------------------------------------------------------------- 12 demo
slide("""
<div class="card bare" style="grid-column:1/span 8; grid-row:1/span 8;">
  <img class="shot" src="../figures/02_hard_probs.png">
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:1/span 3;">
  <div class="label sm" style="opacity:.75">Live now</div>
  <div class="ch" style="margin-top:12px">Playable<br>demo</div>
  <p class="body sm" style="margin-top:18px">The model runs on the Mac mini. The browser holds only the rules.</p>
</div>
<div class="card ink sb" style="grid-column:9/span 4; grid-row:4/span 5;">
  <div>
    <div class="label sm" style="opacity:.6">On screen</div>
    <p class="body sm" style="margin-top:12px; opacity:.85">Every cell shows what the model believed before it moved, and each move is labelled optimal or blunder against the oracle.</p>
  </div>
  <div>
    <div class="label sm" style="opacity:.6">Round trip</div>
    <div class="stat sm" style="color:var(--accent)">90 ms</div>
    <div class="label sm" style="margin-top:6px; opacity:.6">One SSH pipe, one JSON line per move</div>
  </div>
</div>
""", "lemon", {
 "t": "Demo",
 "say": "Here it is running. The model is on the Mac mini; the browser only knows the rules of the game. Each cell shows what the model believed before it played, and every move is labelled optimal or blunder against the oracle, so you can watch it be wrong on the easy setting.",
 "meta": "Have http://127.0.0.1:8787 open in another window. Play one move on hard, then switch to easy and show a blunder label.",
 "time": "20s"})

# --------------------------------------------------------------- 13 closing
slide("""
<div class="card ink c" style="grid-column:1/span 4; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Completed</div>
  <div class="ch3" style="margin-top:16px">Classifier trained,<br>hosted and playable</div>
  <p class="body sm" style="margin-top:18px; opacity:.75">100%% agreement with the oracle on all 4,520 positions.</p>
</div>
<div class="card c" style="grid-column:5/span 4; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Evidence</div>
  <div class="ch3" style="margin-top:16px">34 of 34<br>tests pass</div>
  <p class="body sm" style="margin-top:18px">Exhaustive check: 0 losses over 2,250 positions. Expected values written before training.</p>
  <div style="margin-top:22px">%s</div>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.75">Next</div>
  <div class="ch3" style="margin-top:16px">Final report,<br>video, defense</div>
  <p class="body sm" style="margin-top:18px">Including a live modification of the system.</p>
  <div class="label sm" style="margin-top:26px; opacity:.75">Albin Rushiti &middot; ECS-609</div>
</div>
""" % pill("yes", "Reproducible from a clean checkout"), "invert", {
 "t": "Completed / Evidence / Next",
 "say": "Completed: the classifier is trained, hosted and playable. Evidence: thirty-four of thirty-four tests pass and the exhaustive check shows zero losses. Next: the final report, the demo video and the defense.",
 "time": "12s", "fast": True})


# ======================================================================
def build_deck():
    n = len(SLIDES)
    out = []
    for i, s in enumerate(SLIDES, 1):
        pg = ('<div class="pagenum %s">%02d / %02d</div>' % (s["page"], i, n))
        out.append('<section class="slide"><div class="frame">%s</div>%s</section>'
                   % (s["panels"], pg))
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            "<title>Tic-Tac-Toe AI</title><style>%s</style></head><body>%s</body></html>"
            % (CSS, "".join(out)))


def build_notes():
    rows = []
    total = sum(int(s["notes"].get("time", "0s").rstrip("s")) for s in SLIDES)
    fast = [i for i, s in enumerate(SLIDES, 1) if s["notes"].get("fast")]
    fast_time = sum(int(s["notes"].get("time", "0s").rstrip("s"))
                    for s in SLIDES if s["notes"].get("fast"))
    for i, s in enumerate(SLIDES, 1):
        nt = s["notes"]
        meta = ""
        if nt.get("meta"):
            meta = '<div class="meta"><b>Note:</b> %s</div>' % esc(nt["meta"])
        tag = ' <span class="fast">60s path</span>' if nt.get("fast") else ""
        rows.append(
            '<div class="row"><div class="n">%02d</div><div class="b">'
            '<div class="t">%s &middot; %s%s</div>'
            '<div class="say">%s</div>%s</div></div>'
            % (i, esc(nt.get("t", "")), esc(nt.get("time", "")), tag,
               esc(nt.get("say", "")), meta))
    head = (
        '<h1>Tic-Tac-Toe AI &mdash; speaker notes</h1>'
        '<div class="sub">Albin Rushiti &middot; ECS-609 &middot; %d slides</div>'
        '<div class="box"><b>Full run: about %d seconds.</b> '
        'Tetovo allows 60 seconds for the weekly update, so if you are cut short, '
        'show only slides %s (about %d seconds) and keep the rest as backup for questions. '
        'Sequence stays COMPLETED &middot; EVIDENCE &middot; NEXT.</div>'
        % (len(SLIDES), total, ", ".join("%02d" % f for f in fast), fast_time))
    return ("<!doctype html><html><head><meta charset='utf-8'><title>Speaker notes</title>"
            "<style>%s</style></head><body>%s%s</body></html>"
            % (NOTES_CSS, head, "".join(rows)))


def to_pdf(html_text, stem):
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, stem + ".html")
    pdf = os.path.join(OUT, stem + ".pdf")
    with open(hp, "w") as fh:
        fh.write(html_text)
    profile = tempfile.mkdtemp(prefix="chrome-deck-")
    subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox",
                    "--no-pdf-header-footer", "--user-data-dir=" + profile,
                    "--virtual-time-budget=9000", "--print-to-pdf=" + pdf,
                    "file://" + os.path.abspath(hp)], capture_output=True, timeout=240)
    if not os.path.exists(pdf):
        raise RuntimeError("chromium did not produce " + pdf)
    return pdf


if __name__ == "__main__":
    to_pdf(build_deck(), DECK)
    to_pdf(build_notes(), NOTES)
    print("  %s.pdf  (%d slides)" % (DECK, len(SLIDES)))
    print("  %s.pdf" % NOTES)
