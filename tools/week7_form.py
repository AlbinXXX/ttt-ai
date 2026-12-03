#!/usr/bin/env python3
"""The Week 7 Weekly Project Progress Form, in the course layout.

Reuses the layout and CSS from weekly_forms.py and only overrides the
submission date, so this form is identical in form to weeks 1 to 6.
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weekly_forms as wf

wf.DATE = "2 December 2026"
OUT = wf.OUT

W7 = {
    "week": 7, "topic": "Generalising the method to larger boards",
    "previous": "Finish the final verification and the defense material for the 3x3 system (week 6 objective), then establish whether the result depends on the method or on the size of the game.",
    "completed": [
        "Generalised the engine to m,n,k games: any n x n board where k in a row wins, with 3x3 as one instance (server/mnk.py).",
        "Implemented alpha-beta with a transposition table and a depth-limited variant with a heuristic evaluation, alongside plain minimax, with node counts recorded for every search.",
        "Verified the new search before using it: alpha-beta returns the same value and best move as plain minimax on 392 random 3x3 positions and 12 4x4 endgames, and the new engine agrees with the independently written week 2 oracle on 365 of 365 positions (server/test_search.py, all five checks pass).",
        "Rebuilt the data pipeline around sampling instead of enumeration, with an 85 / 15 split, giving the project its first genuine held-out test set.",
        "Trained and evaluated one 256-256 classifier per board on 3x3, 4x4, 5x5 and 6x6, holding the architecture fixed so board size is the only variable, and measured cost and strength at equal depth on all four.",
        "Implemented and measured a hybrid in which the network orders and prunes the root moves and alpha-beta searches only its top 4 or 5.",
    ],
    "evidence": [
        "Week 7 presentation (23 slides) submitted with this form.",
        "docs/evidence/week7/: the four bigresults JSON files, the four model meta files, the data and evaluation logs, the two hybrid logs and the test_search output.",
        "Headline numbers: held-out oracle agreement 95.3% / 80.3% / 47.5% / 41.6% from 3x3 to 6x6; losses to a two-ply search rise from 15% on 4x4 to 100% on 6x6; policy-guided search draws alpha-beta depth 6 on 4x4 across 120 games while visiting 205x fewer nodes.",
        wf.repo_line(),
    ],
    "decision": "Imitation is capped by its teacher: the targets are the oracle's own move distribution, so a perfect student draws the oracle and can never beat it, which the measurements confirm (the classifier never beat alpha-beta at equal depth on any board above 3x3). I therefore stopped trying to make the network a better player and changed its role: it now ranks the legal moves and alpha-beta searches only its top few, in that order, which keeps the cheap judgement the network is good at and adds the verification it cannot do. On 4x4 the hybrid draws a depth-6 search 120 games out of 120 using 17 nodes per move against that search's 3,485. I also kept the week 6 enumerated model as the deployed 3x3 opponent, because the sampled pipeline measurably made 3x3 worse.",
    "blocker": "None blocking. One open constraint: labelling is the bottleneck, at roughly 0.3 s per 6x6 position, so the 6x6 model has only 2,550 training rows and its 41.6% agreement is a statement about my compute budget as much as about the method. I cannot separate the two without a larger labelling run.",
    "next": "Sweep the hybrid's top-k and search depth on 4x4 and 5x5 to find where its own advantage stops, and re-label 6x6 with a much larger budget so the method and the compute limit can be told apart.",
    "score_n": 4,
    "score": "I set out to find where my method breaks rather than to produce another success, located the break between 4x4 and 5x5 with measurements on four boards, reported that the new pipeline made my own 3x3 model worse, and then found and measured a way past the ceiling I had identified.",
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    body = wf.render(W7)
    doc = ("<!doctype html><html><head><meta charset='utf-8'><title>Week %d</title>"
           "<style>%s</style></head><body>%s</body></html>" % (W7["week"], wf.CSS, body))
    name = "AlbinRushiti_Week7_Report"
    hp = os.path.join(OUT, name + ".html")
    pdf = os.path.join(OUT, name + ".pdf")
    with open(hp, "w") as fh:
        fh.write(doc)
    profile = tempfile.mkdtemp(prefix="chrome-form-")
    subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox",
                    "--no-pdf-header-footer", "--user-data-dir=" + profile,
                    "--virtual-time-budget=5000", "--print-to-pdf=" + pdf,
                    "file://" + os.path.abspath(hp)],
                   capture_output=True, timeout=120)
    if not os.path.exists(pdf):
        raise RuntimeError("failed to render %s" % pdf)
    print("wrote %s" % pdf)
    if not wf.REPO:
        print("  NOTE: set REPO at the top of weekly_forms.py once the repo is shared,"
              " then re-run to stamp the link in.")
