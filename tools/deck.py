#!/usr/bin/env python3
"""Render a weekly deck as 16:9 PDF, in the style of the course examples.

A deck is a dict; slides are dicts with a heading plus either a two-column
label/value table, a header-row table, an image, or a plain lead sentence.
Rendered to HTML, then printed by headless Chromium.
"""
import html
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin: 0; padding: 0; background: #fff; }
body { font-family: "Liberation Sans", Arial, Helvetica, sans-serif; color: #202124; }
.slide {
  position: relative; width: 1280px; height: 720px; padding: 64px 86px 70px;
  page-break-after: always; break-after: page; overflow: hidden; background: #fff;
}
.slide:last-child { page-break-after: auto; break-after: auto; }
.eyebrow {
  position: absolute; top: 40px; left: 86px; font-size: 13px; letter-spacing: .14em;
  color: #7a8290; font-weight: 400;
}
.pageno {
  position: absolute; top: 40px; right: 86px; font-size: 13px; letter-spacing: .07em;
  color: #9aa1ab; font-variant-numeric: tabular-nums;
}
.rule { position: absolute; top: 66px; left: 86px; right: 86px; height: 1px; background: #e8eaed; }

h1 { margin: 34px 0 0; font-size: 36px; line-height: 1.18; font-weight: 700; letter-spacing: -.012em; }
.lead { margin: 20px 0 0; font-size: 19px; line-height: 1.45; color: #3c4043; max-width: 980px; }
.note {
  position: absolute; left: 86px; right: 86px; bottom: 44px;
  font-size: 15px; color: #5f6368; line-height: 1.4;
}
.accent { color: #1a73e8; font-weight: 700; }

table { width: 100%; border-collapse: collapse; margin-top: 28px; }
th {
  text-align: left; font-size: 14px; font-weight: 700; color: #5f6368; padding: 0 18px 10px 0;
  border-bottom: 1px solid #dadce0; letter-spacing: .01em;
}
td { padding: 14px 18px 14px 0; border-bottom: 1px solid #ecedef; vertical-align: top;
     font-size: 16.5px; line-height: 1.42; }
tr:last-child td { border-bottom: 0; }
td.k { width: 262px; font-weight: 700; color: #202124; }
td.num { font-variant-numeric: tabular-nums; }
.t3 td.k { width: 230px; }
table.compact td { padding: 10px 16px 10px 0; font-size: 15.5px; }
table.compact th { font-size: 13px; }
table.tight td { padding: 8px 14px 8px 0; font-size: 14.5px; }
table.tight th { font-size: 12.5px; }

/* ---------------------------------------------------------- title slide */
.title-slide { display: flex; flex-direction: column; justify-content: center; }
.title-slide h1 { font-size: 60px; margin: 0; letter-spacing: -.02em; }
.title-slide .sub { margin-top: 14px; font-size: 25px; color: #3c4043; font-weight: 400; }
.title-slide .lead { margin-top: 38px; font-size: 20px; color: #5f6368; }
.title-slide .byline {
  position: absolute; left: 86px; bottom: 56px; font-size: 15px; color: #5f6368;
}
.title-slide .hair { width: 72px; height: 4px; background: #1a73e8; margin: 34px 0 0; }

figure { margin: 20px 0 0; text-align: center; }
figure img { max-width: 100%; max-height: 452px; border: 1px solid #dadce0; border-radius: 6px; }
figcaption { margin-top: 12px; font-size: 14px; color: #5f6368; }
.two-up { display: flex; gap: 22px; margin-top: 24px; }
.two-up figure { flex: 1; margin: 0; }
.two-up img { max-height: 372px; }

.kpi { display: flex; gap: 18px; margin-top: 30px; }
.kpi div {
  flex: 1; border: 1px solid #dadce0; border-radius: 8px; padding: 18px 20px; background: #f8f9fa;
}
.kpi strong { display: block; font-size: 32px; font-weight: 700; font-variant-numeric: tabular-nums; }
.kpi span { display: block; margin-top: 6px; font-size: 14px; color: #5f6368; line-height: 1.35; }
"""

NUMWORD = {1: "ONE", 2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE", 6: "SIX",
           7: "SEVEN", 8: "EIGHT", 9: "NINE", 10: "TEN", 11: "ELEVEN",
           12: "TWELVE", 13: "THIRTEEN"}


def esc(s):
    """Course decks use a middle dot as the separator, as in 'Week 1 . Topic'."""
    return (html.escape(str(s))
            .replace("--", "&ndash;")
            .replace(" - ", " &middot; "))


def render_rows(sl):
    cols = sl.get("cols")
    rows = sl.get("rows") or []
    if not rows:
        return ""
    cls = []
    if cols and len(cols) >= 3:
        cls.append("t3")
    if sl.get("compact"):
        cls.append("compact")
    if sl.get("tight"):
        cls.append("tight")
    out = ['<table class="%s">' % " ".join(cls)]
    if cols:
        out.append("<tr>" + "".join("<th>%s</th>" % esc(c) for c in cols) + "</tr>")
    for r in rows:
        cells = []
        for i, v in enumerate(r):
            k = ' class="k"' if (i == 0 and not cols) else ""
            cells.append("<td%s>%s</td>" % (k, esc(v)))
        out.append("<tr>" + "".join(cells) + "</tr>")
    out.append("</table>")
    return "".join(out)


def render_slide(deck, sl, idx, total):
    eyebrow = "WEEK " + NUMWORD[deck["week"]]
    if sl.get("title_slide"):
        return (
            '<section class="slide title-slide">'
            '<div class="eyebrow">%s</div>'
            "<h1>%s</h1><div class=\"sub\">%s</div><div class=\"hair\"></div>"
            '<div class="lead">%s</div><div class="byline">%s</div></section>'
            % (eyebrow, esc(deck["title"]), esc(deck["subtitle"]),
               esc(deck["lead"]), esc(deck["footer"])))

    parts = ['<section class="slide">',
             '<div class="eyebrow">%s</div>' % eyebrow,
             '<div class="pageno">%02d / %02d</div>' % (idx, total),
             '<div class="rule"></div>',
             "<h1>%s</h1>" % esc(sl["h"])]
    if sl.get("lead"):
        parts.append('<div class="lead">%s</div>' % esc(sl["lead"]))
    if sl.get("kpi"):
        parts.append('<div class="kpi">%s</div>' % "".join(
            "<div><strong>%s</strong><span>%s</span></div>" % (esc(a), esc(b))
            for a, b in sl["kpi"]))
    parts.append(render_rows(sl))
    imgs = sl.get("images") or ([sl["image"]] if sl.get("image") else [])
    if len(imgs) == 1:
        src, cap = imgs[0]
        parts.append('<figure><img src="%s"><figcaption>%s</figcaption></figure>'
                     % (src, esc(cap)))
    elif len(imgs) > 1:
        parts.append('<div class="two-up">%s</div>' % "".join(
            '<figure><img src="%s"><figcaption>%s</figcaption></figure>' % (s, esc(c))
            for s, c in imgs))
    if sl.get("note"):
        parts.append('<div class="note">%s</div>' % esc(sl["note"]))
    parts.append("</section>")
    return "".join(parts)


def build_html(deck):
    slides = deck["slides"]
    total = len(slides)
    body = "".join(render_slide(deck, sl, i + 1, total) for i, sl in enumerate(slides))
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            "<title>%s</title><style>%s</style></head><body>%s</body></html>"
            % (esc(deck["title"]), CSS, body))


def to_pdf(deck, out_pdf):
    html_path = out_pdf.replace(".pdf", ".html")
    with open(html_path, "w") as fh:
        fh.write(build_html(deck))
    profile = tempfile.mkdtemp(prefix="chrome-deck-")
    cmd = ["chromium", "--headless", "--disable-gpu", "--no-sandbox",
           "--no-pdf-header-footer", "--user-data-dir=" + profile,
           "--virtual-time-budget=8000",
           "--print-to-pdf=" + out_pdf, "file://" + os.path.abspath(html_path)]
    r = subprocess.run(cmd, capture_output=True, timeout=180)
    if not os.path.exists(out_pdf):
        sys.stderr.write(r.stderr.decode()[-1500:])
        raise RuntimeError("chromium did not produce %s" % out_pdf)
    return out_pdf
