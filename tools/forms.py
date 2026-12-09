"""The twelve Weekly Project Progress Forms, in the course layout.

Weeks 1-6 live in weekly_forms.py and week 7 in week7_form.py (unchanged
text); weeks 8-12 are below. Layout and CSS come from weekly_forms.py, so
every form looks the same.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weekly_forms as wf   # noqa: E402
import week7_form           # noqa: E402

# The class meets on Thursdays; each form carries that week's Thursday, as on
# the paper forms handed in at the session.
DATES = {
    1: "Thursday, 22 October 2026",
    2: "Thursday, 29 October 2026",
    3: "Thursday, 5 November 2026",
    4: "Thursday, 12 November 2026",
    5: "Thursday, 19 November 2026",
    6: "Thursday, 26 November 2026",
    7: "Thursday, 3 December 2026",
    8: "Thursday, 10 December 2026",
    9: "Thursday, 17 December 2026",
    10: "Thursday, 24 December 2026",
    11: "Thursday, 31 December 2026",
    12: "Thursday, 7 January 2027",
}

EV = "docs/evidence/"

W8 = {
    "week": 8, "topic": "Auditing my own measurements",
    "previous": "Sweep the policy-guided search on 4x4 and 5x5 and re-label 6x6 with a larger budget, so the method and the compute limit can be told apart.",
    "completed": [
        "Audited the equal-time comparison from week 7 and found it invalid: best_move_ab(time_budget=X) aimed one unbounded search at a deadline, so when the clock expired it had examined only the first root move and returned it. The tell was 6x6 scoring identically at 1x, 10x and 100x budget.",
        "Wrote a real iterative-deepening search (Game.best_move_timed): keeps the last completed depth and searches the previous best move first. test_search.py still passes all five checks.",
        "Re-ran every timed match and withdrew the old result. Corrected, at 100x budget the classifier goes from 58/0/2 to 4/5/51 on 5x5; on 6x6 at 1000x from 34/0/26 to 0/0/60.",
        "Measured the policy as move ordering only (prunes nothing, so it cannot change the answer: 0 of 60 fixed-depth values altered). 6x6 nodes to depth 3 fall from 2,186 to 1,156 (47% fewer).",
        "Showed a 32-unit ordering net (4,676 parameters) orders as well as the 256x256 net (41.33% vs 41.56%) and reaches 3.60 ply vs 2.62 in 20 ms - and still does not win (117/14/109 of 240 games).",
        "Found and fixed a browser bug: 'Battle 10' replayed one deterministic game ten times; each pair of games now shares a seeded random opening and swaps sides.",
    ],
    "evidence": [
        "Week 8 presentation submitted with this form.",
        EV + "week08/: timedresults_*.json (corrected timed matches), raceresults_*.json (ordering race), meta_6x6_k4_h32.json (the 32-unit ordering net).",
        "tests/test_search.py: five of five checks pass after the search change.",
        wf.repo_line(),
    ],
    "decision": "I withdrew a favourable result of my own rather than keep it. The equal-time win came from a broken clock, not from the model, and the corrected numbers say the classifier never beats alpha-beta above 3x3 once the search is given a real time budget. I also stopped scaling the policy: a 22x smaller net orders the search just as well, and a whole extra ply bought nothing, so the bottleneck is the leaf evaluation and the training data, not the size of the policy.",
    "blocker": "None blocking. The open question is why a human can still beat the 6x6 model in a few moves.",
    "next": "Reproduce a human win against the 6x6 model exactly, diagnose which of the learned tactics failed, and fix the cause.",
    "score_n": 4,
    "score": "I found a flaw in my own week 7 measurement, replaced the instrument, re-ran every affected match and published the corrected result against my own interest.",
}

W9 = {
    "week": 9, "topic": "Why a human still beats 6x6: coverage",
    "previous": "Reproduce a human win against the 6x6 model exactly, diagnose which learned tactic failed, and fix the cause.",
    "completed": [
        "Reproduced the exact loss: X on cells 25 and 26 with 24, 27 and 28 empty. fork_cells(X) returns [27], so O must play 27 or lose; the model played 20 at 56.9% confidence and X completed 24-25-26-27.",
        "Ruled out the obvious explanation: wincheck.py says anti-fork is taken 100% of the time on the training distribution for 4x4, 5x5 and 6x6. The rule was learned; the position was off-distribution.",
        "Quantified coverage: about 3,700 real 6x6 positions for a 36-cell board, 74% held-out agreement, so roughly one unseen position in four is answered wrongly.",
        "Ran DAgger round 2: 320 games against alpha-beta depth 2 with the improved model, 2,388 new distinct positions labelled at depth 4, merged onto the repaired set (2,550 + 2,388 = 4,938 rows, 36,144 after symmetry). The 450 held-out rows were not touched.",
        "Result: held-out agreement 74.0% -> 80.0%; losses to depth 2 75.8% -> 69.4%; to depth 4 69.2% -> 65.0%; random still 100-0.",
    ],
    "evidence": [
        "Week 9 presentation submitted with this form.",
        EV + "week09/opp.log and opp2.log (both DAgger rounds, full output).",
        "tests/wincheck.py: the tactical audit used to separate 'not learned' from 'not covered'.",
        wf.repo_line(),
    ],
    "decision": "I did not add another hand-written rule. The audit showed the rule was already learned, so a rule fix would have been a patch for one position. The cause is coverage of the state space, so the fix is more of the right positions: DAgger, which collects positions from the model's own games against the opponent it faces. Because oppdata re-merges onto the same base each round, round N supersedes N-1 and must use more games.",
    "blocker": "Collection cannot cover a board of about 1.5e17 states. 4,938 real positions is 3e-14 of the space; more data alone will not close the gap.",
    "next": "Change what the network sees, not how much: give it the board's line structure so knowledge transfers between the 54 lines instead of being learned 54 times.",
    "score_n": 4,
    "score": "I diagnosed a human win down to one cell, used my own audit to rule out the obvious cause, and measured a fix that moved every number in the right direction.",
}

W10 = {
    "week": 10, "topic": "Structural encoding: learning strategy, not positions",
    "previous": "Give the network the board's line structure so knowledge transfers between lines instead of being learned once per line.",
    "completed": [
        "Diagnosed the input as the limit: three one-hot planes into a fully connected net means each of the 54 lines on 6x6 is learned separately, with nothing shared between them.",
        "Added Game.encode_feat: per cell and per side, how many lines through that cell hold j of that side's stones and none of the other's (j = 1..k-1), scaled by 0.25. 6x6 input grows from 108 to 324 values.",
        "Kept it honest: the encoding gives structure, never the answer - there is no win, block or fork flag.",
        "Re-encoded the existing data from the stored boards (bigboard.py reencode --enc feat): same labels, same positions, 3 seconds, no re-labelling. Retrained in 45 s.",
        "Changing only the input: held-out agreement 80.0% -> 89.1%; losses to depth 2 69.4% -> 49.4% (wins 27.5 -> 41.2); depth 4 65.0 -> 51.9; depth 1 15.0 -> 4.4; random 100-0.",
        "The exact week 9 position is fixed: the model now plays the blocking cell 27 at 90% confidence instead of 20.",
        "Made the server read the encoding from the model's meta file, so a model can never be served with the wrong input size.",
    ],
    "evidence": [
        "Week 10 presentation submitted with this form.",
        EV + "week10/feat.log (full run), meta_6x6_k4.json (feat model) and meta_6x6_k4.plain.json (the old one, kept).",
        wf.repo_line(),
    ],
    "decision": "One variable at a time: same labels, same positions, same network size, only the encoding changed, so the gain can be attributed to the encoding. The old plain model and dataset are kept so the comparison can be re-run. The encoding is applied to 6x6 only for now; 3x3 to 5x5 still use the plain input, and I say so.",
    "blocker": "None blocking. The supervised net is still an imitation of a depth-limited search, so it can at best draw its teacher.",
    "next": "Remove the teacher: self-play with a policy and a value head and Monte Carlo tree search, so the target can exceed the search that produced the data.",
    "score_n": 4,
    "score": "A single, controlled change produced the largest gain of the project, and the position a human beat it from is now answered correctly.",
}

W11 = {
    "week": 11, "topic": "Self-play: beating the search it learned from",
    "previous": "Self-play with a policy and value network and MCTS, so the model is no longer capped by its teacher.",
    "completed": [
        "Wrote server/zero.py, AlphaZero-shaped: one network with a policy head and a value head, PUCT tree search guided by the network (no rollouts), self-play games whose visit counts become the policy target and whose result becomes the value target. Alpha-beta is only a yardstick, never a label.",
        "First attempt, from scratch, 7 iterations (later 62) at 100 simulations: flat. Diagnosed: 100 simulations over 36 legal moves is 2.8 visits per root move, so search was no better than the policy. Tells: value loss pinned near 0, empty-board value 0.999, no draws, 9-ply games.",
        "Fix: warm-start the trunk from the week 10 supervised feat net (only the value head is new) and raise to 320 simulations (8.9 per root move). 14 iterations x 50 games = 700 self-play games.",
        "Confirmation, 90 games each with randomised openings on 6x6: vs alpha-beta depth 2 59 won / 4 drawn / 27 lost; vs depth 4 61 / 2 / 27. Every opponent is now net positive.",
    ],
    "evidence": [
        "Week 11 presentation submitted with this form.",
        EV + "week11/zero.log (from scratch), zero3.log (warm start), confirm.log (90-game confirmation), zerometa_6x6_k4*.json.",
        wf.repo_line(),
    ],
    "decision": "Report it as what it is: network plus search at play time, the AlphaZero design. It is not the 'no search while you play' classifier. The raw policy alone still loses to depth 2 (36.7 / 6.7 / 56.7), so the no-search claim stays with the supervised model only, and the game keeps serving the supervised model.",
    "blocker": "Compute: each iteration is about 16 s on the Mac mini, and the confirmation sample is 90 games per opponent, so the margins have no confidence intervals yet.",
    "next": "Final week: consolidate twelve weeks into one defensible story, re-run the test suites from a clean checkout, and prepare the demonstration and the oral defense.",
    "score_n": 4,
    "score": "The model now beats every algorithm it was measured against, the first failure was diagnosed from its symptoms rather than guessed, and the limits of the claim are stated.",
}

W12 = {
    "week": 12, "topic": "Final presentation and defense",
    "previous": "Consolidate the project, re-run the test suites from a clean checkout, and prepare the demonstration and the oral defense.",
    "completed": [
        "Consolidated twelve weeks into one final deck: the 3x3 result, the experiment, the scaling collapse, the fixes in order, self-play, and every negative result.",
        "Re-ran all three suites: test_search.py 5 of 5 checks; tests.py 34 of 34 against the deployed weights; wincheck.py on all four boards. wincheck.py crashed on 6x6 because it predated the week 10 encoding; fixed to read the encoding from the model meta file, then 100% wins, blocks, forks and anti-forks on 4x4 to 6x6.",
        "Restructured the repository by week: docs/week-NN holds each week's presentation (HTML and PDF) and progress form; the README links every one.",
        "Wrote the AI-use disclosure and the defense answers, including the live modifications I can make without assistance.",
    ],
    "evidence": [
        "Week 12 final presentation submitted with this form.",
        "README.md: one row per week with links to the deck, the PDF and the form; docs/evidence/ for every measurement cited; docs/evidence/week12/test_run.txt for the final test run.",
        wf.repo_line(),
    ],
    "decision": "The final deck leads with the claims I can prove (3x3 unbeatable, exhaustively) and separates them from the claims I can only sample (everything above 3x3), and it keeps the withdrawn and negative results in rather than leaving them out.",
    "blocker": "None.",
    "next": "Oral defense and live modification without AI assistance.",
    "score_n": 4,
    "score": "Every claim in the final deck traces to a file in the repository, and the limits of each claim are written next to it.",
}


def all_weeks():
    out = {w["week"]: w for w in wf.WEEKS}
    out[7] = week7_form.W7
    for w in (W8, W9, W10, W11, W12):
        out[w["week"]] = w
    return out


def render_page(week):
    w = all_weeks()[week]
    wf.DATE = DATES[week]
    return ("<!doctype html><html><head><meta charset='utf-8'><title>Week %d progress form</title>"
            "<style>%s</style></head><body>%s</body></html>" % (week, wf.CSS, wf.render(w)))
