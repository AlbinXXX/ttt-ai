#!/usr/bin/env python3
"""Animated SVG artwork for the README, in the Neo-Grid Bold style.

GitHub strips CSS and scripts from markdown but renders SVG images, and CSS
animations inside an SVG play. So the README's look lives here:

  docs/readme/hero.svg       banner: a game plays itself to a draw
  docs/readme/week-NN.svg    one clickable card per week
  docs/readme/journey.svg    6x6 losses to a 2-ply search, week by week

Every animation only animates FROM a hidden state, so the resting style is the
finished picture: reduced-motion users and static renderers see it complete.

    python3 tools/readme_art.py
"""
import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, os.pardir))
OUT = os.path.join(ROOT, "docs", "readme")

INK, PAPER, BG, LEMON = "#0A0A0A", "#F5F4EF", "#ECECE8", "#E6FF3D"

with open(os.path.join(ROOT, "docs", "fonts", "SpaceGrotesk-latin.woff2"), "rb") as _fh:
    FONT = base64.b64encode(_fh.read()).decode()

BASE_CSS = """
@font-face { font-family:"SG"; font-weight:300 700;
  src:url(data:font/woff2;base64,%s) format("woff2"); }
text { font-family:"SG", "Space Grotesk", Arial, sans-serif; }
.d { font-weight:700; letter-spacing:-.02em; text-transform:uppercase; }
.m { font-family:ui-monospace, "JetBrains Mono", Menlo, Consolas, monospace;
     letter-spacing:.12em; text-transform:uppercase; }
@keyframes rise { from { opacity:0; transform:translateY(14px); } }
@keyframes fade { from { opacity:0; } }
@keyframes pop  { from { opacity:0; transform:scale(.4); } }
@keyframes draw { from { stroke-dashoffset:var(--len); } }
@keyframes grow { from { transform:scaleX(0); } }
@keyframes drop { from { transform:scaleY(0); } }
.a { animation-fill-mode:both; animation-timing-function:cubic-bezier(.16,.84,.3,1); }
@media (prefers-reduced-motion: reduce) { * { animation:none !important; } }
""" % FONT


def svg(w, h, body, css="", title=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'role="img" aria-label="%s"><title>%s</title><style>%s%s</style>%s</svg>'
            % (w, h, w, h, title, title, BASE_CSS, css, body))


def blockmark(x, y, s, color):
    g = s * 0.12
    c = (s - g) / 2
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
            % (x, y, c, c, color, x + c + g, y + c + g, c, c, color))


# ------------------------------------------------------------------ hero
def hero():
    W, H = 1200, 430
    # the game: X centre, then a perfect draw that fills the board
    moves = [(4, "x"), (0, "o"), (2, "x"), (6, "o"), (3, "x"),
             (5, "o"), (7, "x"), (1, "o"), (8, "x")]
    t0, dt = 1.0, 0.42
    bx, by, cell, gap = 905, 70, 78, 8
    b = []
    # panels
    b.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))
    b.append('<g class="a" style="animation:rise .6s both"><rect x="16" y="16" width="250" height="398" fill="%s"/>%s'
             '<text class="m" x="40" y="352" font-size="13" fill="%s" opacity=".6">ECS-609 &#183; Intro to AI</text>'
             '<text class="m" x="40" y="374" font-size="13" fill="%s" opacity=".6">Project bank #36</text>'
             '<text class="m" x="40" y="396" font-size="13" fill="%s" opacity=".6">Tetovo group</text></g>'
             % (INK, blockmark(40, 40, 64, LEMON), PAPER, PAPER, PAPER))
    b.append('<g class="a" style="animation:rise .6s .08s both"><rect x="276" y="16" width="600" height="262" fill="%s"/>'
             '<text class="m" x="304" y="58" font-size="15" fill="%s" opacity=".75">Albin Rushiti &#183; 12 weekly presentations</text>'
             '<text class="d" x="300" y="160" font-size="90" fill="%s">Tic-tac-toe</text>'
             '<text class="d" x="300" y="252" font-size="90" fill="%s">AI</text></g>'
             % (LEMON, INK, INK, INK))
    b.append('<g class="a" style="animation:rise .6s .16s both"><rect x="276" y="288" width="600" height="126" fill="%s"/>'
             '<text class="d" x="304" y="342" font-size="34" fill="%s">A classifier,</text>'
             '<text class="d" x="304" y="382" font-size="34" fill="%s">not a search.</text>'
             '<text x="610" y="344" font-size="17" fill="%s" opacity=".75">A neural network picks</text>'
             '<text x="610" y="366" font-size="17" fill="%s" opacity=".75">every move. Minimax only</text>'
             '<text x="610" y="388" font-size="17" fill="%s" opacity=".75">labels the training data.</text></g>'
             % (PAPER, INK, INK, INK, INK, INK))
    b.append('<g class="a" style="animation:rise .6s .24s both"><rect x="886" y="16" width="298" height="398" fill="%s"/>'
             '<text class="m" x="905" y="50" font-size="13" fill="%s" opacity=".6">Hard level vs perfect play</text></g>'
             % (INK, PAPER))
    # board cells
    for i in range(9):
        x = bx + (i % 3) * (cell + gap)
        y = by + (i // 3) * (cell + gap)
        b.append('<rect class="a" x="%d" y="%d" width="%d" height="%d" fill="none" stroke="%s" '
                 'stroke-opacity=".35" stroke-width="1.5" style="animation:fade .4s %.2fs both"/>'
                 % (x, y, cell, cell, PAPER, 0.4 + i * 0.04))
    # marks
    for n, (c, who) in enumerate(moves):
        x = bx + (c % 3) * (cell + gap)
        y = by + (c // 3) * (cell + gap)
        d = t0 + n * dt
        if who == "x":
            b.append('<rect class="a" x="%d" y="%d" width="%d" height="%d" fill="%s" '
                     'style="animation:pop .3s %.2fs both; transform-origin:%dpx %dpx"/>'
                     % (x, y, cell, cell, PAPER, d, x + cell // 2, y + cell // 2))
            p = 22
            for (x1, y1, x2, y2) in ((x + p, y + p, x + cell - p, y + cell - p),
                                     (x + cell - p, y + p, x + p, y + cell - p)):
                b.append('<line class="a" x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="9" '
                         'stroke-linecap="square" style="--len:50; stroke-dasharray:50; '
                         'animation:draw .28s %.2fs both"/>' % (x1, y1, x2, y2, INK, d + 0.12))
        else:
            b.append('<rect class="a" x="%d" y="%d" width="%d" height="%d" fill="%s" '
                     'style="animation:pop .3s %.2fs both; transform-origin:%dpx %dpx"/>'
                     % (x, y, cell, cell, LEMON, d, x + cell // 2, y + cell // 2))
            b.append('<circle class="a" cx="%d" cy="%d" r="19" fill="none" stroke="%s" stroke-width="9" '
                     'style="--len:120; stroke-dasharray:120; animation:draw .32s %.2fs both"/>'
                     % (x + cell // 2, y + cell // 2, INK, d + 0.12))
    end = t0 + len(moves) * dt + 0.15
    b.append('<g class="a" style="animation:rise .5s %.2fs both">'
             '<rect x="905" y="340" width="260" height="56" fill="%s"/>'
             '<text class="d" x="921" y="377" font-size="25" fill="%s">Draw &#183; 0 losses</text></g>'
             % (end, LEMON, INK))
    return svg(W, H, "".join(b), title="Tic-Tac-Toe AI: a classifier, not a search")


# ----------------------------------------------------------------- cards
WEEKS = [
    (1, "Proposal", "Scope, KPIs, test plan"),
    (2, "Dataset", "4,520 positions solved"),
    (3, "Prototype", "It plays: 21,257 params"),
    (4, "Results", "2,000 games per matchup"),
    (5, "Experiment", "96% accurate, loses 29%"),
    (6, "Proof", "0 losses in 2,250"),
    (7, "Bigger boards", "4x4, 5x5, 6x6"),
    (8, "Audit", "A result withdrawn"),
    (9, "Coverage", "Why a human won"),
    (10, "Structure", "69.4% to 49.4% losses"),
    (11, "Self-play", "Beats alpha-beta"),
    (12, "Final", "The whole project"),
]


def card(week, title, line):
    W, H = 400, 230
    # paper / ink / lemon in a pattern that never puts two equal cards side by side
    kind = ["paper", "ink", "lemon"][(week - 1) % 3]
    bg = {"paper": PAPER, "ink": INK, "lemon": LEMON}[kind]
    fg = PAPER if kind == "ink" else INK
    acc = LEMON if kind == "ink" else INK
    size = 50 if len(title) <= 10 else 40
    b = ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, bg),
         '<g class="a" style="animation:fade .5s both">',
         '<text class="m" x="24" y="40" font-size="14" fill="%s" opacity=".65">Week %02d</text>' % (fg, week),
         blockmark(W - 52, 22, 28, acc),
         '</g>',
         '<text class="d a" x="22" y="%d" font-size="%d" fill="%s" style="animation:rise .55s .1s both">%s</text>'
         % (118, size, fg, title),
         '<text class="a" x="24" y="152" font-size="18" fill="%s" opacity=".78" style="animation:rise .55s .18s both">%s</text>'
         % (fg, line),
         # course progress: how far through the 12 weeks
         '<rect x="24" y="186" width="%d" height="6" fill="%s" opacity=".18"/>' % (W - 48, fg),
         '<rect class="a" x="24" y="186" width="%.1f" height="6" fill="%s" '
         'style="animation:grow .9s .3s both; transform-origin:24px 0"/>'
         % ((W - 48) * week / 12.0, acc if kind != "lemon" else INK),
         '<text class="m" x="24" y="216" font-size="12" fill="%s" opacity=".6">&#9654; Open slides</text>' % fg,
         '<text class="m" x="%d" y="216" font-size="12" fill="%s" opacity=".6" text-anchor="end">%d / 12</text>'
         % (W - 24, fg, week)]
    return svg(W, H, "".join(b), title="Week %d: %s" % (week, title))


# --------------------------------------------------------------- journey
def journey():
    W, H = 1200, 400
    steps = [("Start", 100.0, "W7"), ("Labels", 96.7, "W7"), ("Symmetry", 81.7, "W7"),
             ("Opp. data", 75.8, "W7"), ("DAgger", 69.4, "W9"), ("Structure", 49.4, "W10"),
             ("Self-play*", 30.0, "W11")]
    b = ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, INK),
         '<text class="m" x="32" y="44" font-size="14" fill="%s" opacity=".6">6&#215;6, four in a row</text>' % PAPER,
         '<text class="d" x="30" y="92" font-size="44" fill="%s">Losses to a 2-ply search</text>' % PAPER,
         '<text x="32" y="384" font-size="15" fill="%s" opacity=".55">* week 11 is network + tree search at play time; '
         'the others are the network alone. Every number is in docs/evidence/.</text>' % PAPER]
    top, base = 128, 330
    span = base - top
    x0, bw, gap = 32, 140, 18
    for i, (name, pct, wk) in enumerate(steps):
        x = x0 + i * (bw + gap)
        h = span * pct / 100.0
        last = i == len(steps) - 1
        fill = LEMON if last else PAPER
        d = 0.3 + i * 0.16
        b.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" opacity=".07"/>'
                 % (x, top, bw, span, PAPER))
        b.append('<rect class="a" x="%d" y="%.1f" width="%d" height="%.1f" fill="%s" '
                 'style="animation:drop .7s %.2fs both; transform-origin:0 %dpx"/>'
                 % (x, base - h, bw, h, fill, d, base))
        b.append('<text class="d a" x="%d" y="%.1f" font-size="30" fill="%s" style="animation:fade .4s %.2fs both">%s%%</text>'
                 % (x + 10, base - h + 36 if h > 60 else base - h - 10, INK if h > 60 else PAPER,
                    d + 0.45, ("%.1f" % pct).rstrip("0").rstrip(".")))
        b.append('<text class="m" x="%d" y="%d" font-size="12" fill="%s" opacity=".7">%s &#183; %s</text>'
                 % (x, base + 22, PAPER, wk, name))
    return svg(W, H, "".join(b), title="6x6 losses to a 2-ply search fall from 100% to 30%")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    files = {"hero.svg": hero(), "journey.svg": journey()}
    for w, t, l in WEEKS:
        files["week-%02d.svg" % w] = card(w, t, l)
    for name, text in files.items():
        with open(os.path.join(OUT, name), "w") as fh:
            fh.write(text)
    print("wrote %d SVGs to %s" % (len(files), os.path.relpath(OUT, ROOT)))
