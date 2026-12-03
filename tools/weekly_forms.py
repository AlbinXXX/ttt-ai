#!/usr/bin/env python3
"""The six filled Weekly Project Progress Forms, laid out like the course form."""
import html
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# Deliverables live under docs/; this file is a tool that writes them.
DOCS = os.path.join(HERE, os.pardir, "docs")
DOCS_SLIDES = os.path.join(DOCS, "slides")
DOCS_REPORTS = os.path.join(DOCS, "reports")
OUT = DOCS_REPORTS

STUDENT = "Albin Rushiti"
PROJECT = "Tic-Tac-Toe AI (Project Bank #36)"
GROUP = "Tetovo"
DATE = "25 November 2026"
# Set this once the repository is pushed and shared with the professor.
REPO = "https://github.com/AlbinXXX/ttt-ai"

CSS = """
@page { size: A4; margin: 12mm 13mm 11mm; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Liberation Sans", Arial, Helvetica, sans-serif; color: #202124;
       font-size: 9.3pt; line-height: 1.32; margin: 0; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
h1 { font-size: 13.2pt; letter-spacing: .04em; margin: 0; text-align: center; font-weight: 700; }
.sub { text-align: center; color: #5f6368; font-size: 8.4pt; margin: 3px 0 10px; font-style: italic; }
.ident { border: 1px solid #9aa0a6; padding: 6px 9px; margin-bottom: 9px; }
.ident table { width: 100%; border-collapse: collapse; }
.ident td { padding: 1.5px 0; font-size: 9.2pt; vertical-align: top; }
.ident td.lbl { width: 92px; color: #5f6368; }
.ident td.val { font-weight: 700; }
.ident td.r { width: 190px; }
table.form { width: 100%; border-collapse: collapse; }
table.form td { border: 1px solid #c9cdd2; padding: 5px 8px; vertical-align: top; }
table.form td.k { width: 136px; background: #f1f3f4; font-weight: 700; font-size: 9pt; }
table.form td.k em { display: block; font-weight: 400; font-style: normal; color: #5f6368;
                     font-size: 7.7pt; margin-top: 2px; line-height: 1.26; }
ul { margin: 0; padding-left: 14px; }
li { margin: 1px 0; }
.score { font-weight: 700; font-size: 10pt; }
.footer { margin-top: 9px; border-top: 1px solid #c9cdd2; padding-top: 6px;
          font-size: 8pt; color: #5f6368; }
.todo { color: #b06000; font-weight: 700; }
code { font-family: "Liberation Mono", monospace; font-size: 9pt; }
"""

FIELDS = [
    ("Previous objective", "What did you commit to completing?", "previous"),
    ("Completed", "What did you actually complete this week?", "completed"),
    ("Evidence", "Repository, notebook, file, diagram, dataset, video or prototype.", "evidence"),
    ("Decision made", "What technical or design decision did you make, and why?", "decision"),
    ("Current blocker", "What is preventing further progress? Write “None” if there is no blocker.", "blocker"),
    ("Next objective", "One specific, realistic and demonstrable objective for next week.", "next"),
    ("Self-evaluation", "0 / 1 / 2 / 3 / 4 points. Explain your rating in one sentence.", "score"),
]


def esc(s):
    return html.escape(str(s))


def cell(v):
    if isinstance(v, list):
        return "<ul>%s</ul>" % "".join("<li>%s</li>" % esc(i) for i in v)
    return esc(v)


def repo_line():
    return ("Repository: %s" % REPO) if REPO else \
        "Repository: add the link before submitting, with access enabled for the professor"


def render(w):
    rows = []
    for label, hint, key in FIELDS:
        val = w[key]
        body = cell(val)
        if key == "score":
            body = '<span class="score">%s / 4</span> &nbsp; %s' % (w["score_n"], esc(val))
        rows.append('<tr><td class="k">%s<em>%s</em></td><td>%s</td></tr>'
                    % (esc(label), esc(hint), body))
    sk = "&#9744;" if GROUP != "Skopje" else "&#9746;"
    te = "&#9746;" if GROUP == "Tetovo" else "&#9744;"
    return """
<div class="page">
<h1>WEEKLY PROJECT PROGRESS FORM</h1>
<div class="sub">Submit before each laboratory session</div>
<div class="ident"><table>
<tr><td class="lbl">Student:</td><td class="val">%s</td>
    <td class="lbl r">Project:</td><td class="val">%s</td></tr>
<tr><td class="lbl">Week:</td><td class="val">%d &mdash; %s</td>
    <td class="lbl r">Group:</td><td class="val">%s Skopje &nbsp; %s Tetovo</td></tr>
<tr><td class="lbl">Course:</td><td class="val">ECS-609 Introduction to Artificial Intelligence</td>
    <td class="lbl r">Submission date:</td><td class="val">%s</td></tr>
</table></div>
<table class="form">%s</table>
<div class="footer">Sequence used: COMPLETED &middot; EVIDENCE &middot; NEXT.
Presentation limit: 90 seconds in Skopje, 60 seconds in Tetovo.</div>
</div>""" % (esc(STUDENT), esc(PROJECT), w["week"], esc(w["topic"]), sk, te,
             esc(DATE), "".join(rows))


# ===================================================================== data
WEEKS = [
{
 "week": 1, "topic": "Project proposal and AI Project Canvas",
 "previous": "Submit three project ideas and have one of them approved as my individual project.",
 "completed": [
   "Re-scoped the project to Tic-Tac-Toe AI (Project Bank #36) after the professor directed me to this topic; my earlier proposal (TriageMate, IT ticket triage) was not from the approved bank.",
   "Wrote the project canvas: one player, one problem, one measurable AI capability.",
   "Defined the AI component (a supervised move classifier) separately from the non-AI baseline (exact minimax) and from the main software functionality (the playable game).",
   "Fixed the scope boundary: no self-play, no reinforcement learning, no larger boards, no accounts or persistence.",
   "Wrote the KPI table and the test method for each KPI before writing any code.",
 ],
 "evidence": [
   "Week 1 presentation (14 slides) submitted with this form.",
   "Project canvas with the ten required fields and the 60-second pitch.",
   "KPI table with a target and a measurement method for each metric.",
   repo_line(),
 ],
 "decision": "Minimax is the core method named in the project bank, but the course requires the AI component to be distinct from the non-AI baseline. I therefore use minimax as the exact baseline and as the source of training labels, and make the AI component a neural classifier that learns to reproduce optimal play from the board alone, with no search at play time. This keeps the required method in the project, gives a genuine learned component, and makes the optional extension (difficulty levels) fall out of the model's own probability distribution rather than from injected randomness.",
 "blocker": "None for the work itself. One item to confirm with the professor: that a learned classifier trained on minimax labels is accepted as the AI component, with minimax retained as the baseline. Weeks 1 to 6 are submitted together on this date because of the project change.",
 "next": "Enumerate every reachable non-terminal position in the game, label each one with exact minimax values, and demonstrate the non-AI baseline producing results that can be checked by hand.",
 "score_n": 3,
 "score": "The canvas, scope and measurement plan are complete and defensible, but this week contains no implementation and therefore nothing I can demonstrate running.",
},
{
 "week": 2, "topic": "Dataset, data model and baseline system",
 "previous": "Enumerate every reachable position, label each with exact minimax, and demonstrate a non-AI baseline whose output can be checked manually.",
 "completed": [
   "Implemented the rules, the minimax oracle with depth-preferring scores, the 27-value board encoding and the dataset generator in ttt.py.",
   "Generated the complete dataset: 4,520 reachable non-terminal positions, every legal move scored exactly.",
   "Built the target distribution rule (softmax over 0.6 x minimax score) and hand-checked it on the empty board and on a forced-block position.",
   "Implemented both baselines: the minimax oracle and a random legal-move player.",
   "Wrote 8 dataset and oracle test cases with expected values fixed in advance; all pass.",
 ],
 "evidence": [
   "server/ttt.py and the regenerated 4,520-position dataset (deterministic, no stored file needed).",
   "docs/evidence/test_log.csv - expected against actual for every case.",
   "Hand-calculated check: all nine opening moves score 0, so each receives 11.1% of the target mass.",
   repo_line(),
 ],
 "decision": "The labels are a distribution over all legal moves rather than a single best move. Weighting each move by its exact minimax score keeps the argmax optimal while leaving probability on weaker moves in proportion to how weak they are. This one choice is what later lets a single trained model serve three difficulty levels from a temperature parameter, instead of needing a separate weakening mechanism.",
 "blocker": "None.",
 "next": "Train the classifier on this dataset and demonstrate a complete playable game in which the network, not the search, chooses every move.",
 "score_n": 4,
 "score": "The full state space is enumerated and exactly labelled, both baselines run, and every claim is backed by a test case with a pre-written expected value.",
},
{
 "week": 3, "topic": "Functional prototype development",
 "previous": "Train the classifier and demonstrate a complete workflow from a clicked cell to a model-chosen reply.",
 "completed": [
   "Trained the move classifier: 27-128-128-9, 21,257 parameters, masked softmax cross-entropy, full-batch Adam, fixed seed, 13.5 s on the host.",
   "Reached 100% optimal-move agreement with the oracle on all 4,520 positions.",
   "Built the model host (serve.py) with a three-command JSON protocol: ping, move, analyze.",
   "Built two clients: a terminal game and a browser interface, both playing through the hosted model.",
   "Implemented and tested six input-validation and error paths, including loss of the connection mid-game.",
   "Deployed the model on a separate machine (Mac mini, Apple M4); the clients never load the weights.",
 ],
 "evidence": [
   "Week 3 presentation with a screenshot of the running interface.",
   "server/train.py, server/serve.py, web/ and play.py - all runnable from a clean checkout.",
   "Measured latency: 0.0099 ms per forward pass, about 90 ms per move end to end.",
   "Six validation cases in docs/evidence/test_log.csv, all passing.",
   repo_line(),
 ],
 "decision": "The model is hosted on a separate machine and reached over one long-lived connection, rather than being loaded into the game client. One connection is opened per session instead of one per move, which keeps a move at about 90 ms instead of paying connection setup every time. It also forces a clean boundary: the client holds the rules of the game, the host holds the policy, and the protocol between them is one JSON line each way.",
 "blocker": "None.",
 "next": "Measure the system properly: optimal-move accuracy, blunder rate per difficulty, and 2,000 games per matchup against both baselines.",
 "score_n": 4,
 "score": "The prototype plays a complete game end to end with the network choosing every move, and every error path I claimed is covered by a passing test.",
},
{
 "week": 4, "topic": "Results, metrics and evaluation",
 "previous": "Select metrics appropriate to the project and report measured results against both baselines.",
 "completed": [
   "Selected and justified five metrics, and stated why precision, recall and F1 do not fit a game policy.",
   "Measured optimal-move accuracy: 4,520 of 4,520 positions.",
   "Ran 2,000 games per matchup, sides alternating, for all three difficulties against both a random and a perfect opponent.",
   "Measured the blunder rate per difficulty: 45.5%, 12.2% and 0.0%.",
   "Confirmed hard draws 100% of games against perfect play and loses none.",
   "Wrote the error analysis, including a result that is worse than the baseline.",
 ],
 "evidence": [
   "Week 4 presentation with the full results tables.",
   "server/evaluate.py - reproduces every figure.",
   "Screenshots of the model's confidence at two difficulties in the same position.",
   repo_line(),
 ],
 "decision": "I report that minimax beats my classifier against a weak opponent (91.0% against 85.6% wins) instead of leaving the comparison out. Both never lose, but among moves that all draw against perfect play the two break ties differently, and minimax happens to punish a random opponent more often. Recording this told me that optimal play and maximal exploitation are different objectives, which is a distinction my KPI table did not originally make.",
 "blocker": "None. One honest limitation: because the dataset is the complete population of reachable positions, accuracy here measures faithfulness to the oracle and cannot be read as generalisation.",
 "next": "Run the controlled experiment: vary only network capacity, and establish whether the AI component adds measurable value over the minimax baseline.",
 "score_n": 4,
 "score": "Every KPI is measured under stated conditions with a reproducible script, and I report the comparison that goes against my own method rather than omitting it.",
},
{
 "week": 5, "topic": "AI experiment and model comparison",
 "previous": "Run a controlled experiment comparing the AI component against the baseline and against other model sizes.",
 "completed": [
   "Trained three models on identical data with identical settings, varying only the hidden layers: linear, 16 hidden units, and 128-128.",
   "Measured each on accuracy, exhaustive losing lines and 2,000 games against both baselines.",
   "Falsified my own hypothesis: the 16-unit model reaches 96.0% optimal-move accuracy and still loses 29.3% of its games, with 35 distinct losing lines.",
   "Swept the temperature across nine settings and showed difficulty is continuous and monotonic from 0.0% to 47.5% blunder rate.",
   "Compared latency: classifier 0.0099 ms, minimax 0.0030 ms warm and 9.76 ms for a cold solve.",
   "Reached an honest verdict on whether the AI component adds measurable value.",
 ],
 "evidence": [
   "Week 5 presentation with the capacity, baseline and temperature tables.",
   "server/experiment.py and docs/evidence/experiment_results.json - the raw numbers behind every table.",
   repo_line(),
 ],
 "decision": "I changed the acceptance criterion for the project. Optimal-move accuracy was my headline KPI in week 1, but a model at 96% accuracy still loses nearly a third of its games, because a game is a chain of moves and one error in a critical position is not averaged away. The decisive KPI is now the exhaustive count of losing lines, and only the 128-128 model passes it.",
 "blocker": "None.",
 "next": "Verify the final system exhaustively, retest after the defects found during development, and prepare the demonstration and the defense.",
 "score_n": 4,
 "score": "The experiment is controlled, it falsified one of my two hypotheses, and it changed the project's acceptance criterion rather than being written up to confirm what I already believed.",
},
{
 "week": 6, "topic": "Final verification and defense preparation",
 "previous": "Verify every claim exhaustively, retest after corrections, and prepare the demonstration and defense.",
 "completed": [
   "Walked every game a perfect opponent could force against the hard level, as X and as O: 2,250 positions, 499 wins, 245 draws, 0 losses.",
   "Ran the full test suite: 34 cases across rules, oracle, dataset, model, protocol and latency - all pass.",
   "Fixed and retested three defects, including one where my own test expectation was wrong rather than the code.",
   "Confirmed every week 1 KPI target is met, with the measured value recorded beside the target.",
   "Wrote down what is not verified: the sampled difficulties, the absence of human playtesting, and the limits of any claim beyond tic-tac-toe.",
   "Prepared the demonstration script and five likely defense questions with the live modification I would make for each.",
 ],
 "evidence": [
   "Week 6 presentation with the verification table and the final KPI results.",
   "docs/evidence/test_log.csv - 34 of 34 cases passing, expected values written before training.",
   "server/evaluate.py - reproduces the exhaustive check in one command.",
   repo_line(),
 ],
 "decision": "I treat the deterministic hard level as something to prove rather than sample. Because it never randomises, the set of games against it is finite and can be walked completely, so zero losses is a proof for this policy and not a statistic. The sampled easy and medium levels cannot be proven the same way, and I report them statistically and say so.",
 "blocker": "None. Remaining before the final submission: push the repository and enable access for the professor, record the demonstration video, and complete the AI use log with exact dates.",
 "next": "Final report, demonstration video and the individual oral defense, including a live modification of the system.",
 "score_n": 4,
 "score": "Every claim in the project is now backed by a reproducible command, the exhaustive check proves the central claim, and the defects and unverified areas are documented rather than hidden.",
},
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for w in WEEKS:
        body = render(w)
        doc = ("<!doctype html><html><head><meta charset='utf-8'><title>Week %d</title>"
               "<style>%s</style></head><body>%s</body></html>" % (w["week"], CSS, body))
        name = "AlbinRushiti_Week%d_Report" % w["week"]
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
        print("  %s.pdf" % name)
    print("\nwrote %d forms to %s" % (len(WEEKS), OUT))
    if not REPO:
        print("  NOTE: set REPO at the top of this script once the repo is shared,"
              " then re-run to stamp the link into every form.")


if __name__ == "__main__":
    main()
