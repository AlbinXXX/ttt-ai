#!/usr/bin/env python3
"""Week 7 deck for ECS-609, in the style of the course examples.

Week 7 is the first week that tests the method instead of the model: the
engine is generalised to m,n,k games, the classifier is retrained for 3x3,
4x4, 5x5 and 6x6, and the question is whether imitation of a search survives
a board that cannot be enumerated.

Every number on these slides comes from a file in docs/evidence/week7/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck import to_pdf

HERE = os.path.dirname(os.path.abspath(__file__))

# Deliverables live under docs/; this file is a tool that writes them.
DOCS = os.path.join(HERE, os.pardir, "docs")
DOCS_SLIDES = os.path.join(DOCS, "slides")
DOCS_REPORTS = os.path.join(DOCS, "reports")
OUT = DOCS_SLIDES
AUTHOR = "Albin Rushiti"
BYLINE = "Individual project - ECS-609 - Tetovo group"

REPORT_TO_CLASS = lambda completed, evidence, nxt: {
    "h": "My report to the class",
    "rows": [["COMPLETED", completed], ["EVIDENCE", evidence], ["NEXT STEP", nxt]],
}

W7 = {
    "week": 7, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 7 - Does the method survive a bigger board?",
    "lead": "Four boards, one pipeline, and the point where imitation stops working",
    "footer": BYLINE,
    "slides": [
        {"title_slide": True},

        {"h": "The limit week 6 left behind",
         "lead": "Week 6 ended with a proof and an admission: every claim was about one game with 4,520 positions.",
         "rows": [
             ["What was proven", "On 3x3 the classifier reproduced optimal play on all 4,520 reachable positions and lost no game out of 2,250 walked lines. That result stands."],
             ["Why it proves little", "3x3 is solved. The oracle is exact, the dataset is the entire game, and there is no held-out set because there is nothing left to hold out."],
             ["The question for this week", "Was the result a property of my method, or a property of a game small enough to memorise? The only way to find out is to take the board away from it."],
         ],
         "note": "This week deliberately looks for the failure point rather than another success."},

        {"h": "What I changed this week",
         "cols": ["Component", "Week 6", "Week 7"],
         "rows": [
             ["Game engine", "Tic-tac-toe only, hard-coded 3x3", "Generic m,n,k: an n x n board where k in a row wins, so 3x3 is one instance of a family"],
             ["Baseline search", "Plain minimax", "Plain minimax and alpha-beta with a transposition table, plus a depth-limited variant with a heuristic evaluation"],
             ["Training data", "All 4,520 positions enumerated", "Positions sampled by semi-random play, split 85 / 15, so there is a genuine held-out set for the first time"],
             ["Model", "27-128-128-9, 21,257 parameters", "One 256-256 network per board: 27-256-256-9 up to 108-256-256-36, 75,273 to 102,948 parameters"],
             ["Move selection", "The network alone", "The network alone, and a hybrid that uses the network to guide the search instead of replacing it"],
         ],
         "note": "The deployed 3x3 game is unchanged. This week is an experiment beside it, not a replacement for it."},

        {"h": "Verifying the new engine before trusting any result",
         "lead": "A rewritten search that is wrong would make every number this week meaningless, so the engine is checked against the code it replaces.",
         "compact": True,
         "cols": ["Check", "Why it must hold", "Measured"],
         "rows": [
             ["Alpha-beta equals plain minimax", "Pruning removes only branches that cannot change the result, so the value and the best-move set must be identical", "392 random 3x3 positions, same value and same best move in every one"],
             ["New engine equals the old oracle", "ttt.py was written independently in week 2, so agreement is a real cross-check", "365 of 365 positions agree on the optimal set"],
             ["Pruning is sound on 4x4 too", "The 3x3 agreement could hide a bug that only a larger tree reaches", "12 4x4 endgames, same value in every one"],
             ["Fast win check equals full board scan", "The incremental check answers a different question than the scan and could silently disagree", "3,000 random 4x4 positions, 0 disagreements"],
             ["Pruning is actually cheaper", "Otherwise there is no reason to have written it", "Empty 3x3: 549,945 nodes down to 3,262, which is 169x fewer"],
         ],
         "note": "Run with python3 server/test_search.py. All five checks pass; the output is in the evidence folder."},

        {"h": "Why the dataset had to change",
         "lead": "Enumeration does not scale, and the cost that stops it is labelling, not storage.",
         "cols": ["Board", "Oracle used to label", "Positions labelled", "Labelling time"],
         "rows": [
             ["3x3, k=3", "Exact, depth 9", "4,515 (the board ran out)", "2 seconds"],
             ["4x4, k=4", "Alpha-beta depth 6", "12,000 sampled", "995 seconds"],
             ["5x5, k=4", "Alpha-beta depth 4", "10,000 sampled", "2,078 seconds"],
             ["6x6, k=4", "Alpha-beta depth 3", "3,000 sampled", "900 seconds"],
         ],
         "note": "Labelling one 6x6 position costs about 0.3 s, so the 6x6 model has only 2,550 training rows. That is a budget limit I chose, and it matters when reading its score."},

        {"h": "The honest weakening of the ground truth",
         "lead": "On 3x3 the labels were the truth. On the larger boards they are only the opinion of a depth-limited search.",
         "rows": [
             ["What changed", "The oracle for 4x4, 5x5 and 6x6 is alpha-beta cut off at depth 6, 4 and 3 with a heuristic evaluation at the leaves. It is not exact."],
             ["What that means for the word optimal", "On the larger boards optimal means agrees with what that depth of search believes, not provably best. I use the phrase oracle agreement for these boards and keep optimal for 3x3 only."],
             ["Why this is still a valid experiment", "The same oracle labels the training set and scores the test set, and the same oracle plays the comparison games. The teacher may be imperfect, but the question is whether the network can copy its teacher, and that question is unaffected."],
         ],
         "note": "This is the main methodological weakness of the week and I am stating it before the results rather than after them."},

        {"h": "Oracle agreement falls as the board grows",
         "lead": "Each model was trained to imitate its own oracle and scored on positions it never saw.",
         "kpi": [["95.3%", "3x3, k=3 - 678 held-out positions"],
                 ["80.3%", "4x4, k=4 - 1,800 held-out positions"],
                 ["47.5%", "5x5, k=4 - 1,500 held-out positions"],
                 ["41.6%", "6x6, k=4 - 450 held-out positions"]],
         "compact": True,
         "cols": ["Board", "Network", "Parameters", "Train / held out", "Held-out agreement"],
         "rows": [
             ["3x3, k=3", "27-256-256-9", "75,273", "3,837 / 678", "95.28%"],
             ["4x4, k=4", "48-256-256-16", "82,448", "10,200 / 1,800", "80.33%"],
             ["5x5, k=4", "75-256-256-25", "91,673", "8,500 / 1,500", "47.47%"],
             ["6x6, k=4", "108-256-256-36", "102,948", "2,550 / 450", "41.56%"],
         ],
         "note": "A tie counts as correct: many positions have several equally good moves, so the model is scored against the oracle's whole best set, not one argmax."},

        {"h": "Strength falls faster than agreement",
         "lead": "Week 4 already showed that accuracy is the wrong acceptance test. On larger boards the gap becomes severe.",
         "compact": True,
         "cols": ["Board", "Games", "vs alpha-beta d1", "vs alpha-beta d2", "vs random"],
         "rows": [
             ["3x3, k=3", "240", "95 / 134 / 11", "102 / 103 / 35", "215 / 19 / 6"],
             ["4x4, k=4", "240", "3 / 232 / 5", "0 / 205 / 35", "141 / 85 / 14"],
             ["5x5, k=4", "120", "40 / 55 / 25", "1 / 11 / 108", "115 / 2 / 3"],
             ["6x6, k=4", "80", "43 / 5 / 32", "0 / 0 / 80", "66 / 0 / 14"],
         ],
         "note": "Win / draw / loss for the classifier, sides alternating, each opening played once from each side. On 6x6 the network with 41.6% agreement loses every single game to a two-ply search."},

        {"h": "The result I did not want",
         "lead": "The new pipeline made the 3x3 model worse, and that is the correct outcome to report.",
         "rows": [
             ["Week 6 model, enumerated data", "100% optimal on all 4,520 positions, 0 losing lines over 2,250 walked positions, unbeatable exhaustively."],
             ["Week 7 model, sampled data", "95.28% held-out agreement, and it loses 35 of 240 games to a two-ply search and 72 of 240 to a six-ply search."],
             ["Why", "Sampling trained it on 3,837 of the 4,520 positions instead of all of them. On a game you can enumerate, enumerating is simply better, and the sampled pipeline is a worse tool for 3x3."],
             ["What I conclude", "The week 6 model stays the deployed 3x3 opponent. The week 7 pipeline exists to study boards that cannot be enumerated, and on 3x3 it is only a control that tells me the pipeline works."],
         ],
         "note": "Reported because the rubric asks for results that go against my own method, and because it also validates the 3x3 claim: exhaustive labelling was doing real work, not decoration."},

        {"h": "Where the classifier is still ahead: cost",
         "lead": "The network answers in one forward pass and visits no nodes at all, and the gap widens with every board size.",
         "compact": True,
         "cols": ["Board", "Classifier", "Alpha-beta d2", "Alpha-beta d4", "Deepest measured"],
         "rows": [
             ["3x3, k=3", "0.0241 ms, 0 nodes", "0.0609 ms, 9 nodes", "0.1235 ms, 22 nodes", "d8: 0.1257 ms, 25 nodes"],
             ["4x4, k=4", "0.0624 ms, 0 nodes", "0.7192 ms, 35 nodes", "9.80 ms, 559 nodes", "d8: 201.1 ms, 12,153 nodes"],
             ["5x5, k=4", "0.0696 ms, 0 nodes", "3.40 ms, 81 nodes", "88.58 ms, 2,292 nodes", "d4 is the deepest affordable"],
             ["6x6, k=4", "0.1216 ms, 0 nodes", "14.08 ms, 170 nodes", "698.3 ms, 8,946 nodes", "d4 is the deepest affordable"],
         ],
         "note": "Mean per move over identical held-out positions. On 6x6 one depth-4 move costs 5,740 forward passes of the network."},

        {"h": "What pruning buys, measured on the same positions",
         "lead": "Minimax and alpha-beta are both exact, so this is a pure cost comparison with the answer held fixed.",
         "cols": ["Board", "Plain minimax", "Alpha-beta, exact, same positions", "Saving"],
         "rows": [
             ["3x3, empty board", "549,945 nodes", "3,262 nodes", "169x fewer nodes"],
             ["4x4, up to 8 empty cells", "136.30 ms, 10,076 nodes", "4.38 ms, 312 nodes", "31x faster, 32x fewer nodes"],
             ["5x5, up to 8 empty cells", "336.06 ms, 11,709 nodes", "10.84 ms, 330 nodes", "31x faster, 35x fewer nodes"],
             ["6x6, any open position", "Does not finish", "Not exact at this size", "Pruning is necessary, not an optimisation"],
         ],
         "note": "Plain minimax is timed only on positions with at most 8 empty cells, because on an open larger board an unpruned search does not finish at all."},

        {"h": "The ceiling, stated plainly",
         "lead": "Imitation cannot exceed its teacher, and on these boards it does not even reach it.",
         "rows": [
             ["The finding", "At equal search depth the classifier never beat its oracle on any board larger than 3x3. Its best result against a two-ply search on 4x4 is 205 draws and 35 losses out of 240, with no wins."],
             ["Why this is structural, not a training bug", "The targets are the oracle's own move distribution. A perfect student reproduces the teacher exactly, so the best achievable outcome is to draw it. More data and more parameters move the model toward the ceiling, never through it."],
             ["The consequence for the design", "If the network cannot beat the search by replacing it, the only remaining option is to stop using it as the player and start using it as the thing that tells the search where to look."],
         ]},

        {"h": "Policy-guided search",
         "lead": "The network ranks the legal moves; alpha-beta searches only the few it likes, in that order.",
         "cols": ["Step", "What happens", "Why it helps"],
         "rows": [
             ["1. One forward pass", "The network scores every legal move on the current board", "Costs what one classifier move costs, which is almost nothing"],
             ["2. Order", "The root moves are sorted by that score", "Alpha-beta prunes far more when the best move is tried first, so a good guess is worth depth"],
             ["3. Prune", "Only the top 4 or 5 moves are searched at all", "The branching factor at the root drops from 16 or 25 to 4 or 5"],
             ["4. Search", "Depth-2 alpha-beta on that short list", "The saved nodes pay for a real search instead of a single guess"],
         ],
         "note": "The network supplies judgement about which moves are worth considering; the search supplies the verification the network cannot do. Neither part alone is as strong as the pair."},

        {"h": "Policy-guided search on 4x4",
         "lead": "The hybrid draws every matchup it was given, including a search thirteen times deeper than its own.",
         "compact": True,
         "cols": ["Matchup, 120 games each", "Classifier alone", "Policy + search"],
         "rows": [
             ["vs alpha-beta depth 2", "0 / 85.0 / 15.0", "0 / 100.0 / 0"],
             ["vs alpha-beta depth 4", "0 / 83.3 / 16.7", "0 / 100.0 / 0"],
             ["vs alpha-beta depth 6", "0 / 85.8 / 14.2", "0 / 100.0 / 0"],
             ["Policy + search vs classifier alone", "-", "15.8 / 84.2 / 0"],
         ],
         "kpi": [["0", "losses for the hybrid in 360 games"],
                 ["129x", "cheaper than the depth-6 search it draws"],
                 ["205x", "fewer nodes than that search"]],
         "note": "Win / draw / loss for the column named. 4x4 with k=4 is a drawn game under correct play, so 100% draws against a deeper search is the best available result."},

        {"h": "Policy-guided search on 5x5",
         "lead": "Here the hybrid cannot reach a draw, but it converts a collapse into a contest.",
         "compact": True,
         "cols": ["Matchup, 100 games each", "Classifier alone", "Policy + search"],
         "rows": [
             ["vs alpha-beta depth 2", "1 / 9 / 90", "17 / 36 / 47"],
             ["vs alpha-beta depth 4", "6 / 11 / 83", "26 / 27 / 47"],
             ["vs alpha-beta depth 6", "19 / 4 / 77", "29 / 26 / 45"],
             ["Policy + search vs classifier alone", "-", "83 / 10 / 7"],
         ],
         "note": "Win / draw / loss for the column named. Losses against a two-ply search fall from 90 to 47 out of 100, and the hybrid beats the bare classifier 83 to 7. It narrows the gap; it does not close it."},

        {"h": "The hybrid is stronger and cheaper at the same time",
         "lead": "This is the result that matters, because usually one is traded for the other.",
         "compact": True,
         "cols": ["Board", "Method", "Time per move", "Nodes per move", "Score vs alpha-beta d6"],
         "rows": [
             ["4x4", "Classifier alone", "0.0634 ms", "0", "0 / 85.8 / 14.2"],
             ["4x4", "Policy + search", "0.5003 ms", "17", "0 / 100.0 / 0"],
             ["4x4", "Plain alpha-beta d2", "0.7494 ms", "32", "-"],
             ["4x4", "Plain alpha-beta d6", "64.56 ms", "3,485", "-"],
             ["5x5", "Policy + search", "1.7286 ms", "37", "29 / 26 / 45"],
             ["5x5", "Plain alpha-beta d6", "1,733.06 ms", "39,564", "-"],
         ],
         "note": "On 4x4 the hybrid uses fewer nodes and less time than a plain two-ply search while drawing a six-ply one. On 5x5 it is 1,003x faster than the depth-6 search it takes 26 draws from."},

        {"h": "Week 7 objectives against what was measured",
         "compact": True,
         "cols": ["Objective set for this week", "Target", "Measured", "Met"],
         "rows": [
             ["Generalise the engine to larger boards", "3x3, 4x4, 5x5 and at least one 6x6 run", "All four trained and evaluated", "Yes"],
             ["Prove the new search is correct", "Alpha-beta identical to minimax", "392 positions, same value and best move; 365 of 365 agree with the week 2 oracle", "Yes"],
             ["Report a true held-out score", "A split never trained on", "85 / 15 split on all four boards", "Yes"],
             ["Find where imitation breaks", "Locate it rather than assume it", "Between 4x4 and 5x5: agreement 80.3% to 47.5%, losses 15% to 90%", "Yes"],
             ["Beat the teacher, not just copy it", "Any method that exceeds the oracle", "Partly: the hybrid draws d6 on 4x4 and beats the bare classifier 83 to 7 on 5x5, but never beats the search at equal depth", "Partly"],
         ]},

        {"h": "What is not verified this week",
         "rows": [
             ["Nothing here is exhaustive", "Weeks 2 to 6 could enumerate and prove. Every claim on 4x4 and larger is a sample: 80 to 240 games per matchup, with no confidence intervals computed. Treat the differences of a few percent as noise and only the large gaps as real."],
             ["The 6x6 model is under-trained, not just weak", "It saw 2,550 training rows because labelling cost 0.3 s per position. Its 41.6% agreement is a joint statement about my method and my compute budget, and I cannot presently separate the two."],
             ["The larger-board oracle is not ground truth", "It is depth-limited heuristic alpha-beta, so on 4x4 and above oracle agreement is not the same claim as optimality."],
             ["The hybrid is tested at one setting", "Top 4 or 5 moves at depth 2, on two boards. I have not swept the top-k or the depth, so I do not know where its own limit is."],
         ]},

        {"h": "Decisions I made this week",
         "compact": True,
         "cols": ["Decision", "Reason", "Alternative I rejected"],
         "rows": [
             ["Keep the week 6 model as the deployed 3x3 opponent", "Enumerated labelling measurably beats sampling on a game that can be enumerated", "Replacing it with the new 3x3 model, which loses games the old one cannot lose"],
             ["Use one 256-256 network for every board", "Holding the architecture fixed makes the board size the only variable that changes", "Tuning each board separately, which would confound capacity with board size"],
             ["Report strength at equal depth only", "My time-budgeted opponent aimed one unbounded search at a deadline, so it returned its first move rather than its best. The equal-time figures it produced are withdrawn", "Keeping those figures, which flattered the classifier against a baseline that was not really searching"],
             ["Use the network to guide search rather than replace it", "Imitation is capped by its teacher, so no amount of training breaks the ceiling", "More data or more parameters, which move toward the ceiling but not through it"],
         ]},

        {"h": "AI use disclosure",
         "tight": True,
         "cols": ["Tool", "Purpose", "What I accepted or changed", "How I verified it"],
         "rows": [
             ["Claude Code (Anthropic)", "Generalising the engine to m,n,k, the alpha-beta implementation, the sampling and evaluation harness, and drafting these slides", "Kept the structure. The experiment design, the hybrid idea and every conclusion on these slides are mine", "Every number was produced by running the code myself on my own hardware, and the search is checked against the independently written week 2 oracle by server/test_search.py"],
             ["No AI at the defense", "Not used", "Not used", "The oral defense and any live modification are done without assistance, as required"],
         ],
         "note": "To be completed with the exact dates and prompts before submission, in the format required by the course."},

        {"h": "Defense preparation",
         "compact": True,
         "cols": ["Question I expect", "My answer in one line"],
         "rows": [
             ["What is new this week?", "The engine now plays any n x n board with k in a row, and the same classifier pipeline was run on four board sizes to find where it fails."],
             ["Where does the method break?", "Between 4x4 and 5x5: oracle agreement drops from 80.3% to 47.5% and losses to a two-ply search rise from 15% to 90%."],
             ["Why can the network never beat the search?", "It is trained on the search's own move distribution, so a perfect student draws its teacher. The ceiling is the teacher, not the capacity."],
             ["Then what is the network good for?", "Judgement at almost no cost. Guiding alpha-beta with it draws a depth-6 search on 4x4 using 205x fewer nodes than that search."],
             ["Is your 6x6 result a fair test?", "No, and I say so: 2,550 training rows is too few. It bounds the method from below, nothing more."],
             ["Modify it live", "Change the top-k or the search depth in the hybrid, run a different n and k, or re-label with a deeper oracle; each is a one-line change I can run."],
         ]},

        REPORT_TO_CLASS(
            "Generalised the engine to any n x n board with k in a row, verified the new search against the week 2 oracle, retrained on four board sizes with a real held-out split, and found both where imitation breaks and one way past it.",
            "Oracle agreement 95.3% / 80.3% / 47.5% / 41.6% from 3x3 to 6x6; losses to a two-ply search rise from 15% on 4x4 to 100% on 6x6; policy-guided search draws alpha-beta depth 6 on 4x4 in 120 games using 205x fewer nodes.",
            "Sweep the hybrid's top-k and depth to find its own limit, and re-label 6x6 with a larger budget to separate the method from the compute."),
    ],
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    name = "AlbinRushiti_Week7_Presentation.pdf"
    to_pdf(W7, os.path.join(OUT, name))
    print("  %-46s %2d slides" % (name, len(W7["slides"])))
    print("\nwrote %s" % os.path.join(OUT, name))
