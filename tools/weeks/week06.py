"""Week 6 - exhaustive verification, defects, KPIs, defense."""
from ng import *  # noqa: F401,F403

deck = Deck(6, "Proof")
A = deck.add

A(cover(6, "Prove it.<br>Don't<br>sample it.", "Verification<br>&amp; defense"), "lemon",
  say("Cover", "Week six: proving the claim instead of sampling it.", "5s"))

A(split("Every game an opponent could play", "0 losses.<br>Walked,<br>not sampled.",
        "Hard is deterministic, so the set of games against it is finite and can be enumerated.",
        table(["Model plays", "Wins", "Draws", "Losses", "Positions"], [
            ["As X", "#133", "#18", "#0", "#414"],
            ["As O", "#366", "#227", "#0", "#1,836"],
            ["Total", "#499", "#245", "#0", "#2,250"],
        ]) + '<p class="body sm" style="margin-top:24px">Zero here is a <b>proof</b> for this policy, not a statistic.</p>',
        "lemon", "", 5), "lemon",
  say("Exhaustive", "Hard is deterministic, so I can walk every game an opponent could possibly play against it, as X and as O. Two thousand two hundred and fifty positions, zero losses. That is a proof, not a sample.", "15s"))

A(split("Full test suite", "34 of 34", "Expected values written before training, stored as CSV.",
        table(["Group", "Cases", "Covers", ""], [
            ["Rules", "#6", "Wins, draws, turn order", pill("yes", "pass")],
            ["Oracle", "#5", "Values, wins, blocks", pill("yes", "pass")],
            ["Dataset", "#8", "Size, duplicates, masking", pill("yes", "pass")],
            ["Model", "#5", "Accuracy, determinism", pill("yes", "pass")],
            ["Protocol", "#8", "Every rejection path", pill("yes", "pass")],
            ["Latency", "#2", "Inference under load", pill("yes", "pass")],
        ], tight=True), "", "", 4), "",
  say("Tests", "Thirty-four test cases in six groups, all passing, with the expected values written down before the model was trained.", "10s"))

A(split("Defects, and the retest", "Three<br>defects.<br>One was <mark>mine.</mark>", None,
        table(["Defect", "Fix and retest"], [
            ["Numerical warnings in training", "Mask used a huge value; replaced with a finite sentinel. Accuracy still 100%."],
            ["Map showed a dash on the model's move", "Drawn against the post-move board; now the pre-move position."],
            ["A test case failed", "My expected value was wrong. The code was right."],
        ]), "ink", "", 5), "invert",
  say("Defects", "Three defects. A numerical warning from the illegal-move mask, a display bug in the probability map, and one failed test where the mistake was mine, not the code's. I report that one because honesty is part of the grade.", "15s"))

A(split("Week 1 targets vs final", "Every<br>KPI met", None,
        table(["KPI", "Target", "Measured", ""], [
            ["Optimal-move accuracy", "&ge; 99%", "#100% (4,520)", pill("yes", "met")],
            ["Losing lines at hard", "0", "#0 / 2,250", pill("yes", "met")],
            ["Difficulty separation", "&ge; 10 pts", "#45.5 / 12.2 / 0", pill("yes", "met")],
            ["Hard vs perfect", "100% draw", "#100%", pill("yes", "met")],
            ["Inference", "&lt; 5 ms", "#0.0099 ms", pill("yes", "met")],
        ], tight=True), "", "", 4), "",
  say("KPIs", "Every KPI set in week one is met, and each one with a measured number next to it.", "8s"))

A(unverified([("Easy &amp; medium are sampled", "They draw from a distribution: reported over 2,000 games, not proven."),
              ("No human playtest", "I know how often each level loses, not how it feels."),
              ("Only 3&times;3", "Every claim is about one solved game of 4,520 positions."),
              ("So next I take the board away", "If the result only holds on a game small enough to enumerate, it says nothing about the method.")]), "invert",
  say("Not verified", "What is not verified: easy and medium are sampled, not proven. Nobody has playtested it. And everything is about one tiny solved game, which is exactly what I attack next week.", "14s"))

A(split("AI use disclosure", "What I used,<br>and how I<br>checked it", None,
        table(["Tool", "Used for", "Verified by"], [
            ["Claude Code", "Scaffolding training loop, host, clients; drafting slides and forms", "Every number from running the code myself; tests independent of the text"],
            ["Mine", "Labelling rule, acceptance criterion, scope decisions", "&mdash;"],
            ["At the defense", "No AI", "Live modification done unassisted"],
        ], tight=True), "", "", 4), "",
  say("AI use", "I used Claude Code for scaffolding and drafting. The labelling rule, the acceptance test and the scope decisions are mine, and every number comes from running the code myself.", "12s"))

A(split("Defense preparation", "Questions<br>I expect", None,
        table(["Question", "Answer in one line"], [
            ["Where is the AI?", "A 21,257-parameter network that picks every move, no search"],
            ["Is minimax running?", "No. It labelled the data and powers Analyse"],
            ["Why temperatures?", "Quality-weighted targets: flattening gives graded weakness"],
            ["How do you know hard can't lose?", "Walked every opponent game: 2,250 positions, 0 losses"],
            ["Modify it live", "Change a temperature, a hidden size, add a level"],
        ], tight=True), "ink", "", 4), "invert",
  say("Defense", "These are the questions I expect, each with a one-line answer, and the live modifications I can make without help.", "10s"))

A(close(6, "Verified exhaustively, defects fixed and retested, limits written down.",
        "34 / 34 &middot; 0 losing lines",
        "Final KPI table, exhaustive walk over 2,250 positions, repository history.",
        "Take the<br>board away", "Week 7: generalise to bigger boards and find out whether the method, or the tiny game, was doing the work."),
  "lemon", say("Completed / Evidence / Next", "Completed: verified. Evidence: thirty-four tests and zero losing lines. Next: take the board away, and see whether it was the method or the tiny game.", "10s"))
