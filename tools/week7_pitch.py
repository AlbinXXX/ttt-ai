#!/usr/bin/env python3
"""The week 7 talk in the Neo-Grid Bold system, plus speaker notes.

Same design language as pitch_deck.py (1920x1080, 12x8 grid, paper / ink /
lemon panels, Space Grotesk display, JetBrains Mono labels). This deck is the
week 7 story: the method is taken off the solved board and made to fail, and
then one change is found that gets past the failure.

Every number comes from docs/evidence/week7/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch_deck as P
from pitch_deck import esc, pill, race_row, to_pdf

HERE = os.path.dirname(os.path.abspath(__file__))

# Deliverables live under docs/; this file is a tool that writes them.
DOCS = os.path.join(HERE, os.pardir, "docs")
DOCS_SLIDES = os.path.join(DOCS, "slides")
DOCS_REPORTS = os.path.join(DOCS, "reports")
OUT = DOCS_SLIDES
DECK = "AlbinRushiti_Week7_Deck"
NOTES = "AlbinRushiti_Week7_SpeakerNotes"

# consumed by present.py
PRESENT_STEM = "AlbinRushiti_Week7_Talk"
PRESENT_TITLE = "Tic-Tac-Toe AI - Week 7"
PRESENT_KEY = "ttt-w7"

EXTRA_CSS = """
/* ------------------------------------------- board-size progression row */
.boards { display:flex; align-items:flex-end; gap:54px; margin-top:8px; }
.boards .bx { text-align:left; }
.boards .grid { display:grid; gap:5px; }
.boards .grid i { background:rgba(10,10,10,.16); display:block; }
.card.ink .boards .grid i { background:rgba(245,244,239,.22); }
.boards .grid i.on { background:var(--accent); border:1px solid var(--ink); }
.boards .bn { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:18px; letter-spacing:.1em; text-transform:uppercase; opacity:.65; margin-top:20px; }
.boards .bp { font-weight:700; font-size:58px; line-height:1; letter-spacing:-.02em; margin-top:5px; }

/* ----------------------------------------------------- four-step ladder */
.steps { margin-top:10px; }
.steps .st { display:flex; gap:18px; align-items:baseline; padding:19px 0;
  border-top:1.5px solid rgba(10,10,10,.22); }
.card.ink .steps .st { border-color:rgba(245,244,239,.3); }
.steps .st:last-child { border-bottom:1.5px solid rgba(10,10,10,.22); }
.card.ink .steps .st:last-child { border-color:rgba(245,244,239,.3); }
.steps .sn { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:17px; opacity:.55; width:30px; flex:none; }
.steps .sw { font-weight:700; font-size:30px; text-transform:uppercase;
  letter-spacing:-.01em; width:268px; flex:none; }
.steps .sd { font-size:23px; line-height:1.35; opacity:.82; }

/* --------------------------------------------------------- before/after */
.ba { display:flex; gap:14px; margin-top:16px; }
.ba .bacol { flex:1; }
.ba .bahead { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:14px; letter-spacing:.12em; text-transform:uppercase; opacity:.6;
  padding-bottom:9px; border-bottom:1.5px solid currentColor; }
.ba .bav { font-weight:700; font-size:52px; line-height:1; letter-spacing:-.02em; margin-top:14px; }
.ba .bal { font-size:18px; line-height:1.3; margin-top:9px; opacity:.78; }

/* ------------------------------------------------- search-tree picture */
.tree { margin-top:14px; }
.tree svg { width:100%; height:auto; display:block; }
.tree .ply { stroke:var(--ink); stroke-width:1; opacity:.13; stroke-dasharray:4 6; }
.tree .plyl { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:11px; letter-spacing:.1em; fill:var(--ink); opacity:.38; }
.tree .edge { stroke:var(--ink); stroke-width:1.5; opacity:.5; }
.tree .edge.off { opacity:.12; }
.tree .nd { fill:var(--ink); }
.tree .nd.off { opacity:.14; }
.tree .root { fill:var(--ink); }
.tree .cone { fill:var(--ink); opacity:.8; }
.tree .cut { stroke:var(--ink); stroke-width:2.2; opacity:.3; }
.card.ink .tree .ply, .card.ink .tree .cut { stroke:var(--paper); }
.card.ink .tree .edge { stroke:var(--paper); }
.card.ink .tree .plyl { fill:var(--paper); }
.card.ink .tree .nd, .card.ink .tree .root, .card.ink .tree .cone { fill:var(--paper); }
.tree .cone.keep { fill:var(--accent); stroke:var(--ink); stroke-width:1.6; opacity:1; }
.card.ink .tree .cone.keep { fill:var(--accent); stroke:none; }
.tree .never { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:19px; letter-spacing:.24em; fill:var(--paper); opacity:.3; }
.treefoot { display:flex; align-items:baseline; gap:16px; margin-top:20px; }
.treefoot .tv { font-weight:700; font-size:72px; line-height:1; letter-spacing:-.03em; }
.treefoot .tl { font-size:20px; line-height:1.25; opacity:.75; }

/* ----------------------------------------------------- fork diagram */
.forks { display:flex; gap:48px; align-items:flex-start; margin-top:22px; }
.fk { text-align:left; }
.fkgrid { display:grid; grid-template-columns:repeat(3,104px); grid-auto-rows:104px; gap:9px; }
.fkgrid div {
  background:var(--paper); border:1.5px solid var(--ink);
  display:flex; align-items:center; justify-content:center;
  font-weight:700; font-size:38px; line-height:1;
}
.fkgrid div.x { background:var(--ink); color:var(--paper); }
.fkgrid div { font-size:50px; }
.fkgrid div.o { background:var(--accent); color:var(--ink); }
.fkgrid div.hot { background:var(--ink); color:var(--accent); outline:4px solid var(--accent);
  outline-offset:-4px; }
.fkgrid div.threat { border-style:dashed; border-width:3px; color:var(--ink); opacity:.95; }
.fk .cap { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:14px; letter-spacing:.1em; text-transform:uppercase; opacity:.62; margin-top:16px; }
.fk .sub { font-size:21px; line-height:1.32; margin-top:8px; max-width:310px; }
.fkarrow { align-self:center; font-size:46px; font-weight:700; opacity:.3; margin-top:95px; }

/* --------------------------------------------- bar rows (own track) */
.barrow .bl { flex:none; }
.barrow .btrack { flex:1 1 auto; min-width:0; }
.barrow .btrack .bar { display:block; }
.barrow .bv { flex:none; width:96px; }

/* ------------------------------------------------------- oversized bars */
.bigbars .barrow { gap:20px; margin-bottom:26px; }
.bigbars .bar { height:58px; }
.bigbars .bl { width:150px; font-size:20px; }
.bigbars .bv { font-size:26px; width:118px; }
"""

CSS = P.CSS + EXTRA_CSS

SLIDES = []


def slide(panels, page="", notes=None):
    notes = notes or {}
    SLIDES.append({"panels": panels, "page": page, "notes": notes,
                   "seq": notes.pop("seq", None)})


def board_swatch(n, label, pct, lit=None):
    """A small n x n grid with a percentage under it."""
    cell = {3: 54, 4: 42, 5: 34, 6: 28}[n]
    lit = lit or []
    cells = "".join("<i class='%s'></i>" % ("on" if i in lit else "")
                    for i in range(n * n))
    return ("<div class='bx'><div class='grid' style='grid-template-columns:repeat(%d,%dpx);"
            "grid-auto-rows:%dpx'>%s</div><div class='bn'>%s</div>"
            "<div class='bp'>%s</div></div>" % (n, cell, cell, cells, esc(label), esc(pct)))


def fork_board(cells, hot=None, threats=()):
    """A 3x3 diagram. hot = the move being played, threats = the cells it
    now threatens to win on."""
    out = []
    for i, ch in enumerate(cells):
        cls, glyph = "", ""
        if ch == "x":
            cls, glyph = "x", "X"
        elif ch == "o":
            cls, glyph = "o", "O"
        if i == hot:
            cls, glyph = "hot", "X"
        elif i in threats:
            cls, glyph = "threat", "\u00b7"
        out.append("<div class='%s'>%s</div>" % (cls, glyph))
    return "<div class='fkgrid'>%s</div>" % "".join(out)


def fork_panel(cells, cap, sub, hot=None, threats=()):
    return ("<div class='fk'>%s<div class='cap'>%s</div><div class='sub'>%s</div></div>"
            % (fork_board(cells, hot, threats), esc(cap), esc(sub)))


def steps(rows):
    out = []
    for i, (word, desc) in enumerate(rows, 1):
        out.append("<div class='st'><span class='sn'>%02d</span>"
                   "<span class='sw'>%s</span><span class='sd'>%s</span></div>"
                   % (i, esc(word), esc(desc)))
    return "<div class='steps'>%s</div>" % "".join(out)


def search_tree(mode, keep=(4, 6, 9, 11), plies=6):
    """A root with 16 legal moves, drawn as search cones.

    mode 'full'   : every move searched, cones run to the full depth.
    mode 'guided' : the policy keeps four; the rest are cut at the root and
                    the four that survive are searched, but only 2 ply deep.
    """
    W, H, n = 820, 436, 16
    top, y1, step = 20, 112, 50
    xs = [34 + i * (W - 150) / (n - 1) for i in range(n)]
    depth = plies if mode == "full" else 2
    bottom = y1 + depth * step
    half = 22 if mode == "full" else 25
    out = ['<svg viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid meet">' % (W, H)]
    # ply guides, identical on both pictures so the depths compare honestly
    for d in range(1, plies + 1):
        y = y1 + d * step
        out.append('<line class="ply" x1="8" y1="%.0f" x2="%d" y2="%.0f"/>' % (y, W - 76, y))
        out.append('<text class="plyl" x="%d" y="%.0f">PLY %d</text>' % (W - 68, y + 4, d))
    for i, x in enumerate(xs):
        on = (mode == "full") or (i in keep)
        cls = "" if on else " off"
        out.append('<line class="edge%s" x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>'
                   % (cls, (xs[0] + xs[-1]) / 2.0, top, x, y1))
        out.append('<circle class="nd%s" cx="%.1f" cy="%d" r="4.5"/>' % (cls, x, y1))
        if on:
            k = " keep" if mode == "guided" else ""
            out.append('<path class="cone%s" d="M%.1f %d L%.1f %.0f L%.1f %.0f Z"/>'
                       % (k, x, y1 + 4, x - half, bottom, x + half, bottom))
        else:
            out.append('<line class="cut" x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>'
                       % (x - 7, y1 - 7, x + 7, y1 + 7))
            out.append('<line class="cut" x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>'
                       % (x + 7, y1 - 7, x - 7, y1 + 7))
    if mode == "guided":
        out.append('<text class="never" x="%.1f" y="%.0f" text-anchor="middle">'
                   'NEVER LOOKED AT</text>'
                   % ((xs[0] + xs[-1]) / 2.0,
                      bottom + (y1 + plies * step - bottom) / 2 + 31))
    out.append('<circle class="root" cx="%.1f" cy="%d" r="8"/>'
               % ((xs[0] + xs[-1]) / 2.0, top))
    out.append("</svg>")
    return '<div class="tree">%s</div>' % "".join(out)


def barrow(label, pct, value):
    return ("<div class='barrow'><span class='bl'>%s</span>"
            "<span class='btrack'><span class='bar' style='width:%.1f%%'></span></span>"
            "<span class='bv'>%s</span></div>" % (esc(label), pct, esc(value)))


# ---------------------------------------------------------------- 01 cover
slide("""
<div class="card ink sb" style="grid-column:1/span 3; grid-row:1/span 8;">
  <div class="blockmark" style="color:var(--accent)"><i></i><i></i><i></i><i></i></div>
  <div>
    <div class="label sm" style="opacity:.6">ECS-609</div>
    <div class="label sm" style="opacity:.6">Project bank #36</div>
    <div class="label sm" style="opacity:.6; margin-top:14px">Week seven</div>
  </div>
</div>
<div class="card lemon c" style="grid-column:4/span 9; grid-row:1/span 5;">
  <div class="label" style="opacity:.75">Tic-tac-toe AI</div>
  <h1 class="display" style="margin-top:22px">Does it<br>scale?</h1>
</div>
<div class="card c" style="grid-column:4/span 5; grid-row:6/span 3;">
  <div class="subtitle">Taking the<br>board away</div>
</div>
<div class="card ink sb" style="grid-column:9/span 4; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">Presented by</div>
  <div>
    <div class="ch">Albin<br>Rushiti</div>
    <div class="label sm" style="margin-top:14px; opacity:.6">Tetovo &middot; week 7</div>
  </div>
</div>
""", "lemon", {
 "t": "Cover",
 "say": "Last week I proved my model never loses. This week I tried to break it, because the proof was about a game small enough to cheat at.",
 "time": "8s", "fast": True})

# ------------------------------------------------------------ 02 the catch
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 3;">
  <h1 class="title">Week six proved it.<br>On a <mark>solved</mark> game.</h1>
</div>
<div class="card c" style="grid-column:1/span 4; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.6">What I proved</div>
  <div class="stat sm" style="margin-top:18px">0</div>
  <p class="body sm" style="margin-top:16px">Losses, over all 2,250 positions walked. Not sampled &mdash; walked.</p>
</div>
<div class="card c" style="grid-column:5/span 4; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.6">Why it was easy</div>
  <div class="stat sm" style="margin-top:18px">4,520</div>
  <p class="body sm" style="margin-top:16px">Positions in the whole game. I trained on every single one of them.</p>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.75">The question</div>
  <div class="ch" style="margin-top:18px">Was that my<br>method, or<br>just a tiny<br>game?</div>
</div>
""", "", {
 "t": "The catch",
 "say": "There was no held-out set last week, because there was nothing to hold out — I trained on the entire game. So I could not tell whether my method works, or whether the game was simply small enough to memorise.",
 "time": "14s", "fast": True})

# --------------------------------------------------------- 03 one to many
slide("""
<div class="card c" style="grid-column:1/span 7; grid-row:1/span 3;">
  <h1 class="title">So I took the<br>board away</h1>
  <p class="body" style="margin-top:20px">The engine now plays any n&times;n board where k in a row wins. Tic-tac-toe became one case out of four.</p>
</div>
<div class="card ink c" style="grid-column:8/span 5; grid-row:1/span 3;">
  <div class="label sm" style="opacity:.6">server/mnk.py</div>
  %s
</div>
<div class="card c" style="grid-column:1/span 12; grid-row:4/span 5;">
  <div class="label sm" style="opacity:.6">Same pipeline, four boards, one variable changed</div>
  <div class="boards">%s</div>
</div>
""" % (
    P.code("|k|Game|/k|(n=3, k=3)   #c# tic-tac-toe#/c#\n"
           "|k|Game|/k|(n=4, k=4)\n"
           "|k|Game|/k|(n=5, k=4)\n"
           "|k|Game|/k|(n=6, k=4)", "sm"),
    board_swatch(3, "3 x 3", "9 cells", lit=[0, 4, 8])
    + board_swatch(4, "4 x 4", "16 cells", lit=[0, 5, 10, 15])
    + board_swatch(5, "5 x 5", "25 cells", lit=[0, 6, 12, 18])
    + board_swatch(6, "6 x 6", "36 cells", lit=[0, 7, 14, 21])
), "", {
 "t": "One board becomes four",
 "say": "I generalised the engine to m,n,k games: any square board, any line length. Tic-tac-toe is now just the smallest case, so I can hold the method fixed and change only the size of the problem.",
 "time": "13s"})

# ------------------------------------------------------- 04 verify first
slide("""
<div class="card c" style="grid-column:1/span 5; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Before any result</div>
  <h1 class="title" style="margin-top:16px">I rewrote<br>the search.<br>So I had to<br>break it<br>first.</h1>
  <p class="body sm" style="margin-top:24px">A wrong search makes every number here meaningless. All five pass.</p>
</div>
<div class="card sb" style="grid-column:6/span 7; grid-row:1/span 8;">
  <table>
    <tr><th>Check</th><th>Result</th><th></th></tr>
    <tr><td>Alpha-beta = plain minimax</td><td class="n">392 positions</td><td>%s</td></tr>
    <tr><td>New engine = week 2 oracle</td><td class="n">365 / 365</td><td>%s</td></tr>
    <tr><td>Pruning sound on 4&times;4 too</td><td class="n">12 endgames</td><td>%s</td></tr>
    <tr><td>Fast win check = full scan</td><td class="n">0 disagree</td><td>%s</td></tr>
    <tr><td>Pruning actually cheaper</td><td class="n">169&times; fewer</td><td>%s</td></tr>
  </table>
  <p class="body sm" style="opacity:.72">The week 2 oracle was written independently &mdash; a real cross-check, not me grading my own homework.</p>
</div>
""" % (pill("yes", "pass"), pill("yes", "pass"), pill("yes", "pass"),
       pill("yes", "pass"), pill("yes", "549,945 to 3,262")), "invert", {
 "t": "Verify the instrument first",
 "say": "I rewrote the search, so before trusting a single number I checked it against the oracle I wrote in week two — independently, months earlier. Alpha-beta returns the same answer as plain minimax every time, and it does it with a hundred and sixty-nine times fewer nodes.",
 "time": "15s"})

# ------------------------------------------------------- 05 the collapse
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Then it <mark>fell apart</mark></h1>
</div>
<div class="card c" style="grid-column:1/span 3; grid-row:3/span 4;">
  <div class="label sm" style="opacity:.6">3 &times; 3</div>
  <div class="stat sm" style="margin-top:14px">95.3%</div>
  <p class="body sm" style="margin-top:14px">678 held-out positions</p>
</div>
<div class="card c" style="grid-column:4/span 3; grid-row:3/span 4;">
  <div class="label sm" style="opacity:.6">4 &times; 4</div>
  <div class="stat sm" style="margin-top:14px">80.3%</div>
  <p class="body sm" style="margin-top:14px">1,800 held-out positions</p>
</div>
<div class="card ink c" style="grid-column:7/span 3; grid-row:3/span 4;">
  <div class="label sm" style="opacity:.6">5 &times; 5</div>
  <div class="stat sm" style="margin-top:14px">47.5%</div>
  <p class="body sm" style="margin-top:14px">1,500 held-out positions</p>
</div>
<div class="card ink c" style="grid-column:10/span 3; grid-row:3/span 4;">
  <div class="label sm" style="opacity:.6">6 &times; 6</div>
  <div class="stat sm" style="margin-top:14px">41.6%</div>
  <p class="body sm" style="margin-top:14px">450 held-out positions</p>
</div>
<div class="card lemon c" style="grid-column:1/span 12; grid-row:7/span 2;">
  <div class="ch3">Same network shape, same training, same everything. The only thing I changed was the size of the board.</div>
</div>
""", "", {
 "t": "The collapse",
 "say": "Here is the first real held-out test set this project has ever had. Agreement with the oracle falls from ninety-five percent on three-by-three to forty-two on six-by-six. I changed nothing but the size of the board.",
 "time": "15s", "fast": True})

# -------------------------------------------------- 06 strength falls faster
slide("""
<div class="card c" style="grid-column:1/span 5; grid-row:1/span 8;">
  <h1 class="title">And strength<br>falls <mark>faster</mark><br>than accuracy</h1>
  <p class="body sm" style="margin-top:26px">On 6&times;6 a network that agrees 42%% of the time loses <b>every single game</b> to a two-ply search.</p>
</div>
<div class="card c" style="grid-column:6/span 7; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Games lost to a two-ply search</div>
  <div class="bigbars" style="margin-top:30px">%s%s%s%s</div>
  <p class="body sm" style="margin-top:26px; opacity:.72">240 / 240 / 120 / 80 games, sides alternating.</p>
</div>
""" % (barrow("3 x 3", 14.6, "14.6%"),
       barrow("4 x 4", 14.6, "14.6%"),
       barrow("5 x 5", 90.0, "90.0%"),
       barrow("6 x 6", 100.0, "100%")), "", {
 "t": "Strength falls faster",
 "say": "Accuracy halves, but strength collapses. On six-by-six the network loses eighty games out of eighty to a two-ply search. Accuracy was never the right acceptance test, and at this size that stops being a subtlety.",
 "time": "14s", "fast": True})

# ---------------------------------------------- 07 the result I didn't want
slide("""
<div class="card lemon c" style="grid-column:1/span 7; grid-row:1/span 4;">
  <div class="label" style="opacity:.75">The result I did not want</div>
  <h1 class="title" style="margin-top:20px">My new pipeline<br>made 3&times;3 <mark>worse</mark></h1>
</div>
<div class="card c" style="grid-column:8/span 5; grid-row:1/span 4;">
  <div class="ba">
    <div class="bacol">
      <div class="bahead">Week 6, enumerated</div>
      <div class="bav">100%</div>
      <div class="bal">Optimal on all 4,520 positions.</div>
    </div>
    <div class="bacol">
      <div class="bahead">Week 7, sampled</div>
      <div class="bav">95.3%</div>
      <div class="bal">Loses 35 of 240 games to a two-ply search.</div>
    </div>
  </div>
</div>
<div class="card ink c" style="grid-column:1/span 7; grid-row:5/span 4;">
  <div class="label sm" style="opacity:.6">Why</div>
  <p class="body" style="margin-top:16px">It saw 3,837 of 4,520 positions, not all of them. <em>Enumerating is simply better.</em></p>
</div>
<div class="card c" style="grid-column:8/span 5; grid-row:5/span 4;">
  <div class="label sm" style="opacity:.6">What I did about it</div>
  <p class="body sm" style="margin-top:16px">The week 6 model stays the deployed opponent. The new pipeline is for boards I cannot enumerate.</p>
</div>
""", "lemon", {
 "t": "The honest negative",
 "say": "I am reporting this because it goes against my own method. The new pipeline made my three-by-three model worse — it went from perfect to losing thirty-five games out of two hundred and forty. On a game you can enumerate, enumerating wins. So the old model stays deployed.",
 "time": "16s"})

# ---------------------------------------------------- 08 but it is free
slide("""
<div class="card c" style="grid-column:1/span 5; grid-row:1/span 8;">
  <h1 class="title">But the<br>network is<br>practically<br><mark>free</mark></h1>
  <div class="stat sm" style="margin-top:30px">1,310&times;</div>
  <p class="body sm" style="margin-top:14px">Moves the network answers in the time one depth-6 search takes to answer once, on 4&times;4.</p>
</div>
<div class="card c" style="grid-column:6/span 7; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6; margin-bottom:26px">Cost of one move on 4&times;4 &middot; log scale</div>
  <div class="race">%s%s%s%s</div>
</div>
""" % (race_row("Classifier", "0.062 ms", 0.365, "One forward pass. Zero nodes visited &mdash; it does not search at all.", me=True),
       race_row("Alpha-beta d2", "0.719 ms", 0.581, "35 nodes"),
       race_row("Alpha-beta d4", "9.80 ms", 0.812, "559 nodes"),
       race_row("Alpha-beta d6", "81.8 ms", 1.0, "4,585 nodes")), "", {
 "t": "Cost",
 "say": "The one place the network still wins is cost. It answers in a sixteenth of a millisecond and visits zero nodes, because it does not search. In the time one depth-six search takes, the network answers thirteen hundred times.",
 "time": "13s",
 "meta": "Bars are log scale — say so if anyone asks. The real ratio is larger than it looks. "
         "If challenged on the milliseconds: re-running 6x6 on an idle machine gave identical node "
         "counts and uniformly ~6x faster times, so the ratios hold but the absolute ms do not travel."})

# ---------------------------------------------------------- 10 the ceiling
slide("""
<div class="card ink c" style="grid-column:1/span 12; grid-row:1/span 4;">
  <div class="label" style="opacity:.6">The structural limit</div>
  <h1 class="display" style="margin-top:20px">A perfect student<br>only <em>draws</em><br>its teacher.</h1>
</div>
<div class="card c" style="grid-column:1/span 4; grid-row:5/span 4;">
  <div class="label sm" style="opacity:.6">Why</div>
  <p class="body sm" style="margin-top:14px">The targets <b>are</b> the oracle's own moves. Copying them perfectly means matching it.</p>
</div>
<div class="card c" style="grid-column:5/span 4; grid-row:5/span 4;">
  <div class="label sm" style="opacity:.6">The evidence</div>
  <p class="body sm" style="margin-top:14px">It never beat alpha-beta at equal depth above 3&times;3. Best case: 205 draws, 35 losses, <b>no wins</b>.</p>
</div>
<div class="card lemon c" style="grid-column:9/span 4; grid-row:5/span 4;">
  <div class="label sm" style="opacity:.75">So</div>
  <p class="body" style="margin-top:14px">More data moves it <b>toward</b> the ceiling. Nothing moves it <b>through</b>.</p>
</div>
""", "invert", {
 "t": "The ceiling",
 "say": "And here is why no amount of training fixes this. The targets are the search's own move distribution, so a perfect student matches the search and can never beat it. More data moves you toward that ceiling, never through it. So I stopped trying to make a better player.",
 "time": "15s", "fast": True})

# -------------------------------------------------------- 11 the new idea
slide("""
<div class="card c" style="grid-column:1/span 5; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">The change</div>
  <h1 class="title" style="margin-top:16px">Stop making<br>it the player.<br>Make it the<br><mark>scout</mark>.</h1>
  <p class="body sm" style="margin-top:26px">The network says where to look. The search does the proving.</p>
</div>
<div class="card c" style="grid-column:6/span 7; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Policy-guided search, one move</div>
  %s
</div>
""" % steps([
    ("One forward pass", "The network scores every legal move."),
    ("Order them", "Best first &mdash; alpha-beta then prunes far harder."),
    ("Throw most away", "Only the top 4 or 5 are searched at all."),
    ("Search what is left", "Depth-2 alpha-beta on the short list."),
]), "", {
 "t": "Policy-guided search",
 "say": "Instead of the network replacing the search, it tells the search where to look. One forward pass ranks the moves, the search throws away everything outside the top four, and then actually searches what is left. Cheap judgement plus real verification.",
 "time": "15s", "fast": True})

# ------------------------------------------------- 11b what the scout does
slide("""
<div class="card lemon c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">17 nodes draws <mark>3,485</mark></h1>
</div>
<div class="card" style="grid-column:1/span 6; grid-row:3/span 6;">
  <div class="label sm" style="opacity:.6">Plain alpha-beta &middot; searches all 16, six ply deep</div>
  %s
  <div class="treefoot"><span class="tv">3,485</span>
    <span class="tl">nodes per move<br>64.56 ms</span></div>
</div>
<div class="card ink" style="grid-column:7/span 6; grid-row:3/span 6;">
  <div class="label sm" style="opacity:.6">Policy-guided &middot; the network cuts 12, searches 4, two ply deep</div>
  %s
  <div class="treefoot"><span class="tv" style="color:var(--accent)">17</span>
    <span class="tl">nodes per move<br>0.50 ms</span></div>
</div>
""" % (search_tree("full"), search_tree("guided")), "lemon", {
 "t": "The picture",
 "say": "Here is the whole idea in one picture. On the left the search looks at all sixteen moves, six ply deep. On the right the network crosses out twelve of them before the search starts, so the search only walks four, and only two ply. Seventeen nodes instead of three and a half thousand — and the two players draw every game.",
 "time": "18s", "fast": True,
 "meta": "Point at the crosses. The network never proves anything here; it only says where not to look."})

# ----------------------------------------------------------- 12 it worked
slide("""
<div class="card lemon c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">On 4&times;4 it stopped losing <mark>entirely</mark></h1>
</div>
<div class="card c" style="grid-column:1/span 3; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Losses</div>
  <div class="stat" style="margin-top:10px">0</div>
  <p class="body sm" style="margin-top:10px">In 360 games, against searches 2, 4 and 6 ply deep.</p>
</div>
<div class="card c" style="grid-column:4/span 3; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Vs depth 6</div>
  <div class="stat sm" style="margin-top:14px">120</div>
  <p class="body sm" style="margin-top:10px">Draws out of 120. A drawn game played correctly.</p>
</div>
<div class="card ink c" style="grid-column:7/span 3; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Nodes per move</div>
  <div class="stat sm" style="margin-top:14px">17</div>
  <p class="body sm" style="margin-top:10px">Against that search's 3,485.</p>
</div>
<div class="card ink c" style="grid-column:10/span 3; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">Cheaper by</div>
  <div class="stat sm" style="margin-top:14px">205&times;</div>
  <p class="body sm" style="margin-top:10px">Fewer nodes than the search it draws.</p>
</div>
<div class="card sb" style="grid-column:1/span 12; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">4&times;4 &middot; 120 games each &middot; win / draw / loss</div>
  <table class="tight">
    <tr><th>Opponent</th><th>Classifier alone</th><th>Policy + search</th></tr>
    <tr><td class="k">Alpha-beta d2</td><td class="n">0 / 85.0 / 15.0</td><td class="n">0 / 100 / 0</td></tr>
    <tr><td class="k">Alpha-beta d4</td><td class="n">0 / 83.3 / 16.7</td><td class="n">0 / 100 / 0</td></tr>
    <tr><td class="k">Alpha-beta d6</td><td class="n">0 / 85.8 / 14.2</td><td class="n">0 / 100 / 0</td></tr>
  </table>
</div>
""", "lemon", {
 "t": "4x4 result",
 "say": "On four-by-four it stopped losing entirely. Zero losses in three hundred and sixty games, including a hundred and twenty draws against a search three times deeper than its own — while visiting seventeen nodes a move against that search's three and a half thousand.",
 "time": "16s", "fast": True})

# ------------------------------------------------------- 13 and where it is not
slide("""
<div class="card c" style="grid-column:1/span 5; grid-row:1/span 8;">
  <h1 class="title">On 5&times;5 it<br>narrows the<br>gap. It does<br><mark>not close it.</mark></h1>
  <p class="body sm" style="margin-top:26px">Losses fall from 90 in 100 to 47. A collapse turned into a contest, not a win.</p>
</div>
<div class="card sb" style="grid-column:6/span 7; grid-row:1/span 8;">
  <table class="tight">
    <tr><th>5&times;5, 100 games each</th><th>Classifier alone</th><th>Policy + search</th></tr>
    <tr><td class="k">vs alpha-beta d2</td><td class="n">1 / 9 / 90</td><td class="n">17 / 36 / 47</td></tr>
    <tr><td class="k">vs alpha-beta d4</td><td class="n">6 / 11 / 83</td><td class="n">26 / 27 / 47</td></tr>
    <tr><td class="k">vs alpha-beta d6</td><td class="n">19 / 4 / 77</td><td class="n">29 / 26 / 45</td></tr>
    <tr><td class="k">Hybrid vs classifier</td><td class="n">&mdash;</td><td class="n">83 / 10 / 7</td></tr>
  </table>
  <p class="body sm" style="opacity:.72">And 1,003&times; faster than the depth-6 search it takes 26 draws from.</p>
</div>
""", "", {
 "t": "5x5 result",
 "say": "On five-by-five it does not get all the way. Losses to a two-ply search drop from ninety out of a hundred to forty-seven — a collapse turned into a contest. I am calling that a partial result, not a win.",
 "time": "13s"})

# ------------------------------------------------------ 13b the 6x6 test
_SWEEP = (barrow("Net alone", 100.0, "100%")
          + barrow("Top 4", 92.5, "92.5%")
          + barrow("Top 6", 81.2, "81.2%")
          + barrow("Top 10", 76.2, "76.2%"))

slide("""
<div class="card ink c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">On 6&times;6 the scout is <em>guessing too</em></h1>
</div>
<div class="card" style="grid-column:1/span 6; grid-row:3/span 6;">
  <div class="label sm" style="opacity:.6">Games lost to alpha-beta depth 2 &middot; 80 games each</div>
  <div class="bigbars" style="margin-top:26px">@@BARS@@</div>
  <p class="body sm" style="margin-top:24px"><b>Wider keeps helping</b> &mdash; the opposite of 4&times;4. The ranking cannot be trusted.</p>
  <p class="body sm" style="margin-top:12px; opacity:.72">Deeper made it worse: top 6 at depth 4 costs 67&times; more and loses more.</p>
</div>
<div class="card" style="grid-column:7/span 6; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">The hybrid is worth exactly what the policy is worth</div>
  <table class="tight" style="margin-top:14px">
    <tr><th>Board</th><th>Policy agrees</th><th>Net alone loses</th><th>Hybrid loses</th></tr>
    <tr><td class="k">4 &times; 4</td><td class="n">80.3%</td><td class="n">15.0%</td><td class="n">0%</td></tr>
    <tr><td class="k">5 &times; 5</td><td class="n">47.5%</td><td class="n">90.0%</td><td class="n">47.0%</td></tr>
    <tr><td class="k">6 &times; 6</td><td class="n">41.6%</td><td class="n">100%</td><td class="n">76.2%</td></tr>
  </table>
</div>
<div class="card lemon c" style="grid-column:7/span 6; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.75">The honest verdict</div>
  <div class="ch3" style="margin-top:14px">It rescues the network, 97.5 out of 100. It still loses to the plain depth-2 search it is built from.</div>
  <p class="body sm" style="margin-top:14px">A scout is only as good as its eyes.</p>
</div>
""".replace("@@BARS@@", _SWEEP), "invert", {
 "t": "6x6: the scout is guessing",
 "say": "So I ran it on six-by-six. It helps — the hybrid beats the bare network ninety-seven games out of a hundred — but it never catches the search. And notice the direction: on six-by-six, letting it search more of the ranking keeps helping, which is the opposite of four-by-four. The ranking is only forty-two percent right, so pruning hard to the top four throws away good moves. The hybrid is worth exactly what the policy is worth.",
 "time": "20s", "fast": True,
 "meta": "If asked why not just run plain alpha-beta d2: on 6x6 you should. The hybrid only wins when the policy is good, which is the finding."})

# ------------------------------------------- 13c it was the labels, not the net
slide("""
<div class="card ink c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Then I watched it <em>walk past a win</em></h1>
</div>
<div class="card" style="grid-column:1/span 7; grid-row:3/span 6;">
  <div class="label sm" style="opacity:.6">build_data, the line that did it</div>
  %s
  <p class="body sm" style="margin-top:22px">Every position is rescaled to 0&ndash;1 before the softmax. A move that <b>ends the game</b> is put on the same scale as one that is merely nicer.</p>
</div>
<div class="card c" style="grid-column:8/span 5; grid-row:3/span 3;">
  <div class="label sm" style="opacity:.6">6&times;6 target mass on a winning move</div>
  <div class="stat sm" style="margin-top:12px">15%%</div>
</div>
<div class="card ink c" style="grid-column:8/span 5; grid-row:6/span 3;">
  <div class="label sm" style="opacity:.6">6&times;6 immediate wins it took</div>
  <div class="stat sm" style="margin-top:12px">31.7%%</div>
  <p class="body sm" style="margin-top:14px">It was never taught to be sure. Not a capacity problem.</p>
</div>
""" % P.code("legal = vals[mask > 0]\n"
             "spread = legal.|k|max|/k|() - legal.|k|min|/k|()\n"
             "vals = (vals - legal.min()) / spread   #c# <- here#/c#\n"
             "z = beta * 6.0 * vals", "sm"), "invert", {
 "t": "It was the labels",
 "say": "Then I watched it walk straight past a winning move. The cause was not the network: my own labelling rescaled every position to nought-to-one before the softmax, so on six-by-six a move that ends the game held fifteen percent of the mass among thirty quiet ones. It took less than a third of its immediate wins. It learned exactly what I taught it.",
 "time": "18s", "fast": True})

# -------------------------------------------------- 13d the ladder
slide("""
<div class="card lemon c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Win. Block. <mark>Fork.</mark> In that order.</h1>
</div>
<div class="card" style="grid-column:1/span 6; grid-row:3/span 6;">
  %s
  <p class="body sm" style="margin-top:18px">Decided from the rules alone, so no oracle call is needed. Rewriting the targets took <b>seconds</b>; re-labelling would have taken hours.</p>
</div>
<div class="card" style="grid-column:7/span 6; grid-row:3/span 4;">
  <div class="label sm" style="opacity:.6">Before &rarr; after, same opponents</div>
  <table class="tight">
    <tr><th>Board</th><th>Immediate wins taken</th><th>Losses to depth 2</th></tr>
    <tr><td class="k">4 &times; 4</td><td class="n">97.4 &rarr; 99.6%%</td><td class="n">14.6 &rarr; <b>0%%</b></td></tr>
    <tr><td class="k">5 &times; 5</td><td class="n">61.4 &rarr; 98.2%%</td><td class="n">90.0 &rarr; <b>62.5%%</b></td></tr>
    <tr><td class="k">6 &times; 6</td><td class="n">31.7 &rarr; 95.9%%</td><td class="n">100 &rarr; 96.7%%</td></tr>
  </table>
</div>
<div class="card ink c" style="grid-column:7/span 6; grid-row:7/span 2;">
  <div class="ch3">A fork is a <em>theorem</em>: 174 of them checked against exact minimax. Not one was suboptimal.</div>
</div>
""" % steps([
    ("Win", "Complete a line now."),
    ("Block", "They can and we cannot \u2014 the cell is forced."),
    ("Fork", "Two threats at once. They can only answer one."),
    ("Anti-fork", "Take the square they would have forked on."),
]), "lemon", {
 "t": "The ladder",
 "say": "So I taught it the ladder a strong human uses: win, block, fork, anti-fork. The first three are theorems, not heuristics — I checked a hundred and seventy-four forks against exact minimax and none of them was wrong. On four-by-four the bare classifier now draws a hundred and twenty games out of a hundred and twenty, with no search at all. On six-by-six it finally plays the tactics, and still loses, because a two-ply search computes those same tactics exactly.",
 "time": "20s", "fast": True,
 "meta": "Honest line if pressed: the ladder teaches the net what 2-ply already knows, so it closes the tactical gap and nothing more."})

# ----------------------------------------------- 13e the fork, drawn
slide("""
<div class="card c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">A <mark>fork</mark> is a chess trick</h1>
  <p class="body" style="margin-top:10px">One piece attacking two things at once. They save one; you take the other.</p>
</div>
<div class="card" style="grid-column:1/span 12; grid-row:3/span 6;">
  <div class="forks">
    %s
    <div class="fkarrow">&rarr;</div>
    %s
    <div class="fkarrow">&rarr;</div>
    %s
  </div>
</div>
""" % (
    fork_panel("x...o...x", "Position", "X owns two corners. No win on the board yet, and O has no threat either."),
    fork_panel("x...o...x", "X plays the corner", "One move, and now two different lines are one stone from done.", hot=2),
    fork_panel("x.x.o...x", "Two threats", "O can block the top row or the right column. Not both.", threats=(1, 5)),
), "", {
 "t": "The fork, drawn",
 "say": "This is the move I taught it. It is exactly a chess fork: one piece attacking two things at once. X takes the corner, and now two separate lines are each one stone from finishing. O blocks one, X plays the other. The reason I could put it straight into the labels is that it is not a guess — with no opposing threat on the board, a double threat is a forced win.",
 "time": "18s", "fast": True})

# --------------------------------------------- 13f where we got stuck
slide("""
<div class="card ink c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <h1 class="title">Four walls, and what got us <em>through</em></h1>
</div>
<div class="card" style="grid-column:1/span 12; grid-row:3/span 6;">
  <table class="tight">
    <tr><th>Where it stopped</th><th>What I assumed</th><th>What was actually true</th><th>Result</th></tr>
    <tr><td class="k">Walks past easy wins</td><td>the net is too small</td>
        <td>my labels gave a game-ending move 15% of the mass</td>
        <td class="n">6&times;6 wins taken 31.7 &rarr; 96%</td></tr>
    <tr><td class="k">Still loses to a 2-ply search</td><td>let the net prune the search</td>
        <td>imitation is capped by its teacher; on 6&times;6 the hybrid lost to plain search</td>
        <td class="n">4&times;4 0 losses in 360</td></tr>
    <tr><td class="k">6&times;6 starved of data</td><td>label more positions</td>
        <td>0.3 s each &mdash; but the board has 8 symmetries, and those are free</td>
        <td class="n">6&times;6 losses 96.7 &rarr; 81.7%</td></tr>
    <tr><td class="k">Beaten by one opponent</td><td>train harder</td>
        <td>collect from real games against it, and label deeper than it can see</td>
        <td class="n">5&times;5 losses 30.8 &rarr; 20%</td></tr>
  </table>
  <p class="body sm" style="margin-top:20px">Every wall was a wrong assumption of mine, not a limit of the model.</p>
</div>
""", "invert", {
 "t": "Where we got stuck",
 "say": "Four times I got stuck, and four times the thing in my way was my own assumption rather than the model. I thought the network was too small; it was my labels. I thought the fix was to let it prune the search; imitation is capped by its teacher. I thought six-by-six needed more labelling; it needed the eight symmetries I already had for free. And I thought it needed to train harder; it needed to train on the opponent it actually faces.",
 "time": "22s", "fast": True})

# -------------------------------------------------------- 14 not verified
slide("""
<div class="card ink c" style="grid-column:1/span 12; grid-row:1/span 2;">
  <div class="label" style="opacity:.6">Stated before anyone asks</div>
  <h1 class="title" style="margin-top:14px">What I have <em>not</em> shown</h1>
</div>
<div class="card c" style="grid-column:1/span 4; grid-row:3/span 3;">
  <div class="ch3">Nothing here is exhaustive</div>
  <p class="body sm" style="margin-top:14px">Everything above 3&times;3 is a sample of 80 to 240 games. No confidence intervals.</p>
</div>
<div class="card c" style="grid-column:5/span 4; grid-row:3/span 3;">
  <div class="ch3">6&times;6 is under-trained</div>
  <p class="body sm" style="margin-top:14px">2,550 rows, at 0.3 s each. Its 42% is my compute budget, not only my method.</p>
</div>
<div class="card c" style="grid-column:9/span 4; grid-row:3/span 3;">
  <div class="ch3">The big-board oracle is not truth</div>
  <p class="body sm" style="margin-top:14px">Depth-limited heuristic alpha-beta. Above 3&times;3 I say <b>oracle agreement</b>, never <b>optimal</b>.</p>
</div>
<div class="card lemon c" style="grid-column:1/span 12; grid-row:6/span 3;">
  <div class="ch3">The hybrid is swept on 6&times;6 only. On 4&times;4 and 5&times;5, one setting.</div>
  <p class="body sm" style="margin-top:12px">And my timings do not travel &mdash; compare nodes, not milliseconds.</p>
</div>
""", "invert", {
 "t": "Not verified",
 "say": "What I have not shown. Nothing this week is exhaustive — it is all samples. The six-by-six model is under-trained because labelling is expensive, so its score is partly about my compute budget. And above three-by-three my oracle is itself only a depth-limited search, so I say oracle agreement, not optimal.",
 "time": "17s"})

# ---------------------------------------------------------- 15 the close
slide("""
<div class="card sb" style="grid-column:1/span 3; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Completed</div>
  <div class="ch3" style="margin-top:16px">Four boards, one pipeline. Found where the method breaks, and one way past it.</div>
  <div style="margin-top:auto">%s</div>
</div>
<div class="card ink c" style="grid-column:4/span 4; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.6">Evidence</div>
  <div class="ch3" style="margin-top:16px">Losses to a two-ply search</div>
  <p class="body sm" style="margin-top:14px">4&times;4 <b>14.6 &rarr; 0%%</b><br>5&times;5 <b>90 &rarr; 20%%</b><br>6&times;6 <b>100 &rarr; 75.8%%</b></p>
  <p class="body sm" style="margin-top:16px"><em>4&times;4 never loses. 5&times;5 now wins more than it loses. Both beat random 100&ndash;0.</em></p>
  <p class="body sm" style="margin-top:16px; opacity:.6">docs/evidence/week7/</p>
</div>
<div class="card lemon sb" style="grid-column:8/span 5; grid-row:1/span 8;">
  <div class="label sm" style="opacity:.75">Next</div>
  <div>
    <div class="ch" style="margin-top:12px">Replace the<br>evaluation,<br>not the policy</div>
    <p class="body sm" style="margin-top:22px">The tactics are learned now &mdash; 5&times;5 and 6&times;6 take <b>100%%</b> of wins, blocks and forks.</p>
    <p class="body sm" style="margin-top:14px">6&times;6 still loses to a two-ply search, because that search computes the same tactics exactly.</p>
    <div class="ch3" style="margin-top:22px">Next: a learned value head, so it can plan past the tactics it can already see.</div>
  </div>
  <div class="label sm" style="opacity:.75">Albin Rushiti &middot; ECS-609</div>
</div>
""" % pill("yes", "All five search checks reproduce from a clean checkout"), "lemon", {
 "t": "Completed / Evidence / Next",
 "say": "Completed: the engine is generalised, the new search is verified against week two, and I found where the method breaks. Evidence: agreement falls from ninety-five to forty-two percent, and policy-guided search draws a depth-six search a hundred and twenty out of a hundred and twenty. Next: I already tested using the policy purely to order the search — it is sound, it cuts nodes by forty-seven percent, and a net twenty-two times smaller buys a full extra ply. It still does not win. A whole extra ply bought nothing, so the bottleneck is my leaf evaluation, not the policy, and that is what I replace next week.",
 "time": "22s", "fast": True,
 "meta": "If asked why not a bigger policy: measured — 4,676 params order as well as 102,948 (41.33% vs 41.56%). Scaling the policy is the wrong lever."})


# ======================================================================
def build_deck():
    n = len(SLIDES)
    out = []
    for i, s in enumerate(SLIDES, 1):
        pg = '<div class="pagenum %s">%02d / %02d</div>' % (s["page"], i, n)
        out.append('<section class="slide"><div class="frame">%s</div>%s</section>'
                   % (s["panels"], pg))
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            "<title>Tic-Tac-Toe AI &mdash; Week 7</title><style>%s</style></head>"
            "<body>%s</body></html>" % (CSS, "".join(out)))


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
        '<h1>Tic-Tac-Toe AI &mdash; week 7 speaker notes</h1>'
        '<div class="sub">Albin Rushiti &middot; ECS-609 &middot; %d slides</div>'
        '<div class="box"><b>Full run: about %d seconds.</b> '
        'Tetovo allows 60 seconds for the weekly update, so if you are cut short, '
        'show only slides %s (about %d seconds) and keep the rest as backup for questions. '
        'Sequence stays COMPLETED &middot; EVIDENCE &middot; NEXT.</div>'
        '<div class="box"><b>The one line to land:</b> the network cannot beat the search '
        'it copied &mdash; a perfect student only draws its teacher &mdash; so I stopped using it '
        'as the player and started using it to tell the search where to look. '
        'On 4&times;4 that draws a depth-6 search 120 times out of 120 at 205&times; fewer nodes.</div>'
        % (len(SLIDES), total, ", ".join("%02d" % f for f in fast), fast_time))
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            "<title>Week 7 speaker notes</title>"
            "<style>%s</style></head><body>%s%s</body></html>"
            % (P.NOTES_CSS, head, "".join(rows)))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    to_pdf(build_deck(), DECK)
    to_pdf(build_notes(), NOTES)
    print("  %s.pdf  (%d slides)" % (DECK, len(SLIDES)))
    print("  %s.pdf" % NOTES)
