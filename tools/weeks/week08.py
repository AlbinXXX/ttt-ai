"""Week 8 - auditing my own week 7 measurements: the broken clock, the
ordering race, and the battle replay bug. Evidence: docs/evidence/week08/."""
from ng import *  # noqa: F401,F403

deck = Deck(8, "Audit")
A = deck.add

A(cover(8, "I checked<br>my own<br>clock", "Auditing my<br>own results"), "lemon",
  say("Cover", "Week eight is an audit. Before building anything new, I went back and checked whether my own week seven numbers were true. One of them was not.", "8s"))

A(headline("The claim I was<br>about to <mark>keep</mark>", [
    ("", "Week 7, equal time", "=60 / 0 / 0", "5&times;5 classifier vs alpha-beta at 10&times; its thinking time. A clean sweep."),
    ("ink", "The tell", "Flat", "6&times;6 scored the same at 1&times;, 10&times; and 100&times; the budget. More time changed nothing."),
    ("lemon", "Which is impossible", "So I<br>doubted it", "A search given 100 times longer must play differently. Mine did not."),
]), "", say("The claim", "Week seven had a lovely result: at equal thinking time my classifier swept alpha-beta sixty to nothing on five-by-five. The tell was that six-by-six scored identically at one, ten and a hundred times the budget. A search with a hundred times more time cannot play the same, so something was wrong.", "20s"))

A(split("The bug", "One unbounded<br>search,<br>aimed at a<br>deadline", None,
        steps([
            ("What I wrote", "best_move_ab(time_budget=X) started a full-depth search and checked the clock."),
            ("What happened", "When time ran out it had looked at only the <b>first</b> root move &mdash; and returned it."),
            ("So the opponent", "Was effectively playing the first legal move. That is what my model 'beat'."),
            ("The fix", "Real iterative deepening: finish depth 1, 2, 3&hellip; keep the last <b>completed</b> depth, search the previous best first."),
        ]), "ink", "", 5), "invert",
  say("The bug", "My timed search started one unbounded search and checked the clock. When the time ran out it had examined only the first root move, and returned it. So the opponent my model was beating was basically playing the first legal move. The fix is real iterative deepening, which always keeps the last depth it finished.", "22s"))

A(split("Same games, re-run with the corrected clock", "Corrected,<br>it <mark>loses</mark>",
        "60 games per row. Win / draw / loss for the classifier. The 'old' column is withdrawn.",
        table(["Board, budget", "Old (withdrawn)", "Corrected", "Search depth"], [
            ["5&times;5 at 10&times;", "#60 / 0 / 0", "#43 / 3 / 14", "#1.0 ply"],
            ["5&times;5 at 100&times;", "#58 / 0 / 2", "#4 / 5 / 51", "#3.2 ply"],
            ["6&times;6 at 100&times;", "#36 / 0 / 24", "#6 / 0 / 54", "#1.6 ply"],
            ["6&times;6 at 1000&times;", "#34 / 0 / 26", "#0 / 0 / 60", "#2.6 ply"],
        ]) + '<p class="body sm" style="margin-top:22px">Once the search gets about one real ply, the classifier stops winning. All five search checks still pass after the change.</p>',
        "lemon", "", 4), "lemon",
  say("Corrected", "With the corrected clock, the sixty-nothing becomes four wins and fifty-one losses at a hundred times the budget, and six-by-six loses every game. So above three-by-three the honest answer is: no, the classifier does not beat the search. I withdrew the old result.", "18s"))

A(headline("Then: can the policy just<br><mark>help</mark> the search instead?", [
    ("", "Policy as move ordering", "Prunes<br>nothing", "Searches every move, best-guess first. It cannot change the answer: 0 of 60 values altered."),
    ("ink", "6&times;6 nodes to depth 3", "=&minus;47%", "2,186 &rarr; 1,156. Real, and sound."),
    ("lemon", "A 22&times; smaller net", "=4,676", "Parameters. Orders as well as the big one: 41.33% vs 41.56%."),
]), "invert", say("Ordering", "Next question: if the network cannot beat the search, can it help it? I used it only to order moves, which can never change the answer, and verified that. It cuts the nodes by forty-seven percent, and a network twenty-two times smaller orders just as well.", "18s"))

A(split("Ordered search vs plain, same 20 ms per move, 6&times;6", "A whole<br>extra ply.<br>No extra<br>wins.", None,
        bars([("Plain", 2.62 / 4 * 100, "2.62 ply"), ("Ordered", 3.60 / 4 * 100, "3.60 ply")], big=True)
        + '<div class="ba"><div class="bacol"><div class="bahead">Ordered wins</div><div class="bav">117</div></div>'
          '<div class="bacol"><div class="bahead">Draws</div><div class="bav">14</div></div>'
          '<div class="bacol"><div class="bahead">Plain wins</div><div class="bav">109</div></div></div>'
        + '<p class="body sm" style="margin-top:18px">240 games: inside the noise. The bottleneck is the <b>leaf evaluation</b>, not the policy.</p>',
        "", "", 5), "",
  say("The race", "At the same twenty milliseconds the ordered search reaches a full ply deeper. And it still does not win: a hundred and seventeen to a hundred and nine, which is noise. So a bigger policy is the wrong lever. What limits the search is how it judges the leaves.", "18s"))

A(split("One more bug, in the browser", "'Battle 10'<br>was one game,<br>ten times", None,
        bullets([
            "Both players are deterministic, and every battle started from an empty board.",
            "So ten games were the same two scripts replayed: tallies read 0&ndash;10 or 10&ndash;0.",
            "The evaluation scripts always used 2 random opening plies; the browser did not.",
            "Fix: each <b>pair</b> of games shares a seeded random opening and swaps sides.",
            "The browser now shows about a 27% win rate &mdash; matching the measured numbers.",
        ]), "ink", "", 5), "invert",
  say("Battle bug", "And one more bug, this time in the interface. The battle mode replayed the same deterministic game ten times, so it showed ten-nothing wipeouts. Now each pair of games gets a seeded random opening, and the display matches the measured win rate.", "15s"))

A(close(8, "Audited week 7. Withdrew a favourable result of my own, replaced the clock, re-ran every timed match.",
        "Old vs corrected, side by side",
        "docs/evidence/week08/ timedresults_*.json and raceresults_*.json. test_search.py: 5 of 5 pass.",
        "Why does a<br>human still<br>win?", "Week 9: reproduce a human win against 6&times;6 exactly, and find which tactic failed."),
  "lemon", say("Completed / Evidence / Next", "Completed: I audited my own results and withdrew one. Evidence: old and corrected numbers side by side. Next: I can still beat the six-by-six model myself, so I want to know exactly why.", "12s"))
