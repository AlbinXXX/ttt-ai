"""Neo-Grid Bold slide kit shared by every weekly deck.

The design system is the one the week 5 and week 7 talks were built in
(pitch_deck.py / week7_pitch.py): a 1920x1080 stage, a 12x8 grid of paper,
ink and lemon panels, Space Grotesk display type and mono labels. This module
only adds layout helpers so a week can be written as content, not markup.

A deck is a Deck object. Each slide carries speaker notes, but the notes are
only ever written into the private presenter build (see build_site.py); the
published HTML and PDF never contain them.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import week7_pitch as W7                     # noqa: E402  (CSS + diagram helpers)
from pitch_deck import esc, code, pill, mini_board   # noqa: E402,F401

CSS = W7.CSS + """
/* ------------------------------------------------------ kit additions */
.kicker { font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:16px;
  letter-spacing:.12em; text-transform:uppercase; opacity:.62; }
.big3 { display:flex; gap:12px; margin-top:6px; }
ul.ng { margin:14px 0 0; padding:0; list-style:none; }
ul.ng li { font-size:29px; line-height:1.35; padding:16px 0 16px 34px; position:relative;
  border-top:1.5px solid rgba(10,10,10,.18); }
ul.ng li:last-child { border-bottom:1.5px solid rgba(10,10,10,.18); }
ul.ng li:before { content:""; position:absolute; left:0; top:28px; width:15px; height:15px;
  background:var(--ink); }
.card.ink ul.ng li { border-color:rgba(245,244,239,.28); }
.card.ink ul.ng li:before { background:var(--accent); }
.card.lemon ul.ng li { border-color:rgba(10,10,10,.3); }
ul.ng.sm li { font-size:23px; padding:10px 0 10px 28px; }
ul.ng.sm li:before { top:20px; width:12px; height:12px; }
table.kit td { font-size:28px; padding:18px 18px; line-height:1.25; }
table.kit th { font-size:16px; padding:14px 18px; }
table.kit td.k { font-size:17px; width:260px; }
table.kit.tight td { font-size:23px; padding:12px 14px; }
table.kit.tight td.k { font-size:15px; width:220px; }
.figure { width:100%; height:100%; object-fit:contain; object-position:center; display:block;
  background:var(--paper); }
.quote { font-weight:700; font-size:64px; line-height:1.02; letter-spacing:-.015em;
  text-transform:uppercase; }
.weekstrip { display:grid; grid-template-columns:repeat(6,1fr); gap:10px; }
.weekstrip div { border:1.5px solid currentColor; padding:18px 20px; min-height:160px; }
.weekstrip div.on { background:var(--accent); color:var(--ink); border-color:var(--accent); }
.weekstrip b { display:block; font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace;
  font-size:20px; letter-spacing:.1em; opacity:.7; }
.weekstrip span { display:block; font-weight:700; font-size:34px; line-height:1.1;
  text-transform:uppercase; margin-top:10px; }
"""

NUMWORD = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
           7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}

# One line per week, used by the 12-week strip on week 12 and by the README.
ROADMAP = [
    (1, "Proposal"), (2, "Dataset"), (3, "Prototype"), (4, "Results"),
    (5, "Experiment"), (6, "Proof"), (7, "Bigger boards"), (8, "Audit"),
    (9, "Coverage"), (10, "Structure"), (11, "Self-play"), (12, "Final"),
]


class Deck:
    def __init__(self, week, title):
        self.week = week
        self.SLIDES = []
        self.CSS = CSS
        self.PRESENT_TITLE = "Tic-Tac-Toe AI — Week %d — %s" % (week, title)
        self.PRESENT_KEY = "ttt-w%d" % week

    def add(self, panels, page="", notes=None):
        notes = dict(notes or {})
        self.SLIDES.append({"panels": panels, "page": page, "notes": notes,
                            "seq": notes.pop("seq", None)})


def say(t, text, time="15s", meta=None):
    n = {"t": t, "say": text, "time": time}
    if meta:
        n["meta"] = meta
    return n


# ------------------------------------------------------------- primitives
def card(col, cspan, row, rspan, inner, kind="", lay="c", style=""):
    return ('<div class="card %s %s" style="grid-column:%d/span %d; grid-row:%d/span %d;%s">%s</div>'
            % (kind, lay, col, cspan, row, rspan, style, inner))


def label(text, extra=""):
    return '<div class="label sm" style="opacity:.6%s">%s</div>' % (extra, text)


def bullets(items, sm=False):
    return '<ul class="ng%s">%s</ul>' % (" sm" if sm else "",
                                         "".join("<li>%s</li>" % i for i in items))


def table(headers, rows, tight=False, key_col=True):
    """Cells beginning with '#' render as bold tabular numbers."""
    out = ["<table class=\"kit%s\"><tr>%s</tr>" % (" tight" if tight else "",
                                     "".join("<th>%s</th>" % h for h in headers))]
    for r in rows:
        tds = []
        for j, c in enumerate(r):
            c = str(c)
            if c.startswith("#"):
                tds.append('<td class="n">%s</td>' % c[1:])
            elif j == 0 and key_col:
                tds.append('<td class="k">%s</td>' % c)
            else:
                tds.append("<td>%s</td>" % c)
        out.append("<tr>%s</tr>" % "".join(tds))
    out.append("</table>")
    return "".join(out)


def bars(rows, big=False):
    """rows: (label, pct of track, value text)."""
    return '<div class="%s">%s</div>' % ("bigbars" if big else "",
                                         "".join(W7.barrow(l, p, v) for l, p, v in rows))


# ------------------------------------------------------------- layouts
def cover(week, title_html, subtitle_html, eyebrow="Tic-tac-toe AI"):
    return (
        card(1, 3, 1, 8,
             '<div class="blockmark" style="color:var(--accent)"><i></i><i></i><i></i><i></i></div>'
             '<div><div class="label sm" style="opacity:.6">ECS-609</div>'
             '<div class="label sm" style="opacity:.6">Project bank #36</div>'
             '<div class="label sm" style="opacity:.6; margin-top:14px">Week %s</div></div>'
             % NUMWORD[week], "ink", "sb")
        + card(4, 9, 1, 5,
               '<div class="label" style="opacity:.75">%s</div>'
               '<h1 class="display" style="margin-top:22px">%s</h1>' % (eyebrow, title_html),
               "lemon")
        + card(4, 5, 6, 3, '<div class="subtitle">%s</div>' % subtitle_html)
        + card(9, 4, 6, 3,
               '<div class="label sm" style="opacity:.6">Presented by</div>'
               '<div><div class="ch">Albin<br>Rushiti</div>'
               '<div class="label sm" style="margin-top:14px; opacity:.6">Tetovo &middot; week %d</div></div>'
               % week, "ink", "sb"))


def headline(title_html, cards, rows=3):
    """A full-width title, then 2-4 cards underneath.

    card = (kind, label, head_html, body_html) where head is rendered as a
    big stat if it starts with '=' and as a chapter heading otherwise.
    """
    out = [card(1, 12, 1, rows, '<h1 class="title">%s</h1>' % title_html)]
    n = len(cards)
    span = 12 // n
    for i, (kind, lab, head, body) in enumerate(cards):
        if head.startswith("="):
            h = '<div class="stat sm" style="margin-top:18px">%s</div>' % head[1:]
        else:
            h = '<div class="ch" style="margin-top:18px">%s</div>' % head
        b = '<p class="body sm" style="margin-top:16px">%s</p>' % body if body else ""
        out.append(card(1 + i * span, span, rows + 1, 8 - rows,
                        '<div class="label sm" style="opacity:.65">%s</div>%s%s' % (lab, h, b), kind))
    return "".join(out)


def split(left_label, left_title, left_body, right_html, kind_left="", kind_right="",
          lw=5, right_lay="c"):
    """Narrative on the left, evidence (table, bars, bullets) on the right."""
    return (card(1, lw, 1, 8,
                 '%s<h1 class="title" style="margin-top:16px; font-size:72px">%s</h1>%s'
                 % (label(left_label), left_title,
                    '<p class="body sm" style="margin-top:24px">%s</p>' % left_body if left_body else ""),
                 kind_left)
            + card(lw + 1, 12 - lw, 1, 8, right_html, kind_right, right_lay))


def titled(title_html, body_html, kind="", foot=None, rows=2):
    """Title band on top, one big panel underneath, optional lemon foot."""
    out = [card(1, 12, 1, rows, '<h1 class="title" style="font-size:76px">%s</h1>' % title_html,
                "ink")]
    body_rows = 8 - rows - (2 if foot else 0)
    out.append(card(1, 12, rows + 1, body_rows, body_html, kind))
    if foot:
        out.append(card(1, 12, 9 - 2, 2, '<div class="ch3">%s</div>' % foot, "lemon"))
    return "".join(out)


def figure(title_html, img, caption, note=None):
    return (card(1, 4, 1, 8,
                 '%s<h1 class="title" style="margin-top:16px; font-size:66px">%s</h1>'
                 '<p class="body sm" style="margin-top:22px">%s</p>%s'
                 % (label("From the running prototype"), title_html, caption,
                    '<p class="body sm" style="margin-top:16px; opacity:.7">%s</p>' % note if note else ""),
                 "", "sb")
            + card(5, 8, 1, 8, '<img class="figure" src="../figures/%s" alt="">' % img, "bare"))


def close(week, completed, evidence_head, evidence_html, next_head, next_body):
    """The closing COMPLETED / EVIDENCE / NEXT slide every week ends on."""
    return (card(1, 4, 1, 8,
                 '%s<div class="ch3" style="margin-top:16px">%s</div>'
                 % (label("Completed"), completed), "", "sb")
            + card(5, 4, 1, 8,
                   '%s<div class="ch3" style="margin-top:16px">%s</div>'
                   '<div class="body sm" style="margin-top:14px">%s</div>'
                   % (label("Evidence"), evidence_head, evidence_html), "ink", "c")
            + card(9, 4, 1, 8,
                   '<div class="label sm" style="opacity:.75">Next</div>'
                   '<div><div class="ch" style="margin-top:12px">%s</div>'
                   '<p class="body sm" style="margin-top:22px">%s</p></div>'
                   '<div class="label sm" style="opacity:.75">Albin Rushiti &middot; ECS-609 &middot; week %d</div>'
                   % (next_head, next_body, week), "lemon", "sb"))


def unverified(items, title="What I have <em>not</em> shown"):
    """items: (heading, body); up to three, plus an optional fourth as a lemon band."""
    out = [card(1, 12, 1, 2, '<div class="label" style="opacity:.6">Stated before anyone asks</div>'
                '<h1 class="title" style="margin-top:14px; font-size:72px">%s</h1>' % title, "ink")]
    main, extra = items[:3], items[3:]
    span = 12 // len(main)
    rspan = 3 if extra else 6
    for i, (h, b) in enumerate(main):
        out.append(card(1 + i * span, span, 3, rspan,
                        '<div class="ch3">%s</div><p class="body sm" style="margin-top:14px">%s</p>' % (h, b)))
    if extra:
        h, b = extra[0]
        out.append(card(1, 12, 6, 3, '<div class="ch3">%s</div><p class="body sm" style="margin-top:12px">%s</p>'
                        % (h, b), "lemon"))
    return "".join(out)


def steps(rows):
    """Numbered steps; like week7_pitch.steps but the text may hold markup."""
    out = []
    for i, (word, desc) in enumerate(rows, 1):
        out.append("<div class='st'><span class='sn'>%02d</span>"
                   "<span class='sw'>%s</span><span class='sd'>%s</span></div>" % (i, word, desc))
    return "<div class='steps'>%s</div>" % "".join(out)


def weekstrip(current):
    cells = "".join('<div class="%s"><b>W%02d</b><span>%s</span></div>'
                    % ("on" if w == current else "", w, name) for w, name in ROADMAP)
    return '<div class="weekstrip">%s</div>' % cells
