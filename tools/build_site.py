#!/usr/bin/env python3
"""Build every week's deliverables into docs/week-NN/.

For each of the 12 weeks this writes:

  docs/week-NN/AlbinRushiti_WeekN_Presentation.html   animated deck, no notes
  docs/week-NN/AlbinRushiti_WeekN_Presentation.pdf    the same slides as a PDF
  docs/week-NN/AlbinRushiti_WeekN_Report.pdf          weekly progress form

and, outside the repository's tracked files, the private presenter copy:

  presenter/weekNN.html          deck with P = speaker-notes window
  presenter/weekNN_notes.html    notes window that follows the deck

presenter/ is gitignored. Speaker notes never reach docs/.

    python3 tools/build_site.py            # all weeks
    python3 tools/build_site.py 3 8        # only weeks 3 and 8
    python3 tools/build_site.py --no-pdf   # skip chromium, HTML only
"""
import importlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, os.pardir))
DOCS = os.path.join(ROOT, "docs")
PRESENTER = os.path.join(ROOT, "presenter")
sys.path.insert(0, HERE)

import present  # noqa: E402
import forms    # noqa: E402


def load(week):
    """Return (slides, css, title, key) for one week."""
    if week == 5:
        import pitch_deck as m
        return m.SLIDES, m.CSS, "Tic-Tac-Toe AI — Week 5 — Experiment", "ttt-w5"
    if week == 7:
        import week7_pitch as m
        return m.SLIDES, m.CSS, "Tic-Tac-Toe AI — Week 7 — Bigger boards", "ttt-w7"
    d = importlib.import_module("weeks.week%02d" % week).deck
    return d.SLIDES, d.CSS, d.PRESENT_TITLE, d.PRESENT_KEY


def static_deck(slides, css, title):
    n = len(slides)
    secs = []
    for i, s in enumerate(slides, 1):
        pg = '<div class="pagenum %s">%02d / %02d</div>' % (s["page"], i, n)
        secs.append('<section class="slide"><div class="frame">%s</div>%s</section>'
                    % (s["panels"], pg))
    return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title>"
            "<style>%s</style></head><body>%s</body></html>" % (title, css, "".join(secs)))


def html_to_pdf(html_text, folder, pdf_name, budget=9000):
    """Render through a temp file placed in `folder`, so ../fonts and
    ../figures resolve exactly as they do for the published deck."""
    tmp = os.path.join(folder, ".render-%s.html" % os.getpid())
    pdf = os.path.join(folder, pdf_name)
    with open(tmp, "w") as fh:
        fh.write(html_text)
    profile = tempfile.mkdtemp(prefix="chrome-site-")
    try:
        if os.path.exists(pdf):
            os.remove(pdf)
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox",
                        "--no-pdf-header-footer", "--user-data-dir=" + profile,
                        "--virtual-time-budget=%d" % budget, "--print-to-pdf=" + pdf,
                        "file://" + tmp], capture_output=True, timeout=300)
    finally:
        os.remove(tmp)
    if not os.path.exists(pdf):
        raise RuntimeError("chromium did not produce " + pdf)
    return pdf


def build(week, pdf=True):
    slides, css, title, key = load(week)
    folder = os.path.join(DOCS, "week-%02d" % week)
    os.makedirs(folder, exist_ok=True)
    os.makedirs(PRESENTER, exist_ok=True)
    stem = "AlbinRushiti_Week%d_Presentation" % week

    public, _ = present.render(slides, css, title, key, public=True)
    assert '"say"' not in public, "speaker notes leaked into the public deck"
    with open(os.path.join(folder, stem + ".html"), "w") as fh:
        fh.write(public)

    private, notes = present.render(slides, css, title, key, public=False)
    with open(os.path.join(PRESENTER, "week%02d.html" % week), "w") as fh:
        fh.write(private)
    with open(os.path.join(PRESENTER, "week%02d_notes.html" % week), "w") as fh:
        fh.write(present.build_notes_page(notes, title, key))

    if pdf:
        html_to_pdf(static_deck(slides, css, title), folder, stem + ".pdf")
        html_to_pdf(forms.render_page(week), folder,
                    "AlbinRushiti_Week%d_Report.pdf" % week, budget=4000)
    print("  week %2d  %2d slides  %s" % (week, len(slides), os.path.relpath(folder, ROOT)))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    weeks = [int(a) for a in args] or list(range(1, 13))
    for w in weeks:
        build(w, pdf="--no-pdf" not in sys.argv)
