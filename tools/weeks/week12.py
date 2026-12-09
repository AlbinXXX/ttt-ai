"""Week 12 - final presentation: the whole project in one deck."""
from ng import *  # noqa: F401,F403

deck = Deck(12, "Final")
A = deck.add

A(cover(12, "Twelve<br>weeks,<br>one board", "Final<br>presentation"), "lemon",
  say("Cover", "This is the final presentation: twelve weeks on one question, can a neural network play tic-tac-toe, and how far does that go.", "8s"))

A(card(1, 12, 1, 3, '<h1 class="title">The route</h1>'
       '<p class="body" style="margin-top:18px">Prove it on the solved game, then take the board away and break it on purpose.</p>')
  + card(1, 12, 4, 5, weekstrip(12), "ink"), "",
  say("Route", "Weeks one to six: build it and prove it on three-by-three. Weeks seven to eleven: take the board away, find where the method breaks, and fix it one cause at a time.", "12s"))

A(headline("3&times;3: <mark>proven</mark>, not sampled", [
    ("", "Positions, all solved", "=4,520", "Every reachable position, exact minimax labels."),
    ("ink", "Network", "=21,257", "Parameters. 100% optimal moves, no search at play time."),
    ("lemon", "Losses, exhaustive", "=0", "Every opponent game walked: 2,250 positions."),
]), "", say("3x3", "On the real game: every position solved, a twenty-one-thousand parameter network that picks the optimal move everywhere, and zero losses over every game an opponent could play. Proven, not sampled.", "12s"))

A(split("The finding from week 5", "96% accurate<br>still loses<br><mark>29%</mark>", "A game is a chain: one wrong move in a critical position is not averaged away.",
        table(["Model", "Accuracy", "Losing lines", "vs perfect"], [
            ["Linear", "#64.6%", "#484", "#0 / 0 / 100"],
            ["MLP 16", "#96.0%", "#35", "#0 / 70.7 / 29.3"],
            ["MLP 128-128", "#100%", "#0", "#0 / 100 / 0"],
        ]) + '<p class="body sm" style="margin-top:22px">So the acceptance test is the exhaustive losing-line count, not accuracy.</p>',
        "ink", "", 4), "invert",
  say("Finding", "The most useful finding: ninety-six percent accuracy still loses twenty-nine percent of games. That is why my acceptance test is losing lines, not accuracy.", "12s"))

A(split("Weeks 7&ndash;11 on 6&times;6: losses to a 2-ply search", "Six causes,<br>fixed one<br>at a time", None,
        bars([("Start", 100, "100%"), ("Labels W7", 96.7, "96.7%"), ("Symmetry", 81.7, "81.7%"),
              ("Opp. data", 75.8, "75.8%"), ("DAgger W9", 69.4, "69.4%"),
              ("Structure", 49.4, "49.4%"), ("Self-play", 30.0, "30.0%")])
        + '<p class="body sm" style="margin-top:12px">The last bar is network + search (week 11); the rest are the network alone.</p>',
        "", "", 5), "",
  say("Journey", "On six-by-six, losses to a two-ply search went from a hundred percent to thirty. Fixing the labels, using the board's symmetries, training on the right positions, adding line structure, and finally self-play. The last step uses search at play time, and I mark it.", "18s"))

A(unverified([("The classifier alone never beats alpha-beta above 3&times;3", "Measured with a corrected clock, week 8. I withdrew the result that said otherwise."),
              ("Minimax ties it on 3&times;3", "Same strength, faster warm, and wins more vs a weak player (91.0 vs 86.2%)."),
              ("Above 3&times;3 it is all samples", "80&ndash;240 games per number. The big-board oracle is depth-limited, so I say 'agreement', not 'optimal'."),
              ("Self-play wins only with search at play time", "Raw policy alone still loses to depth 2: 36.7 / 6.7 / 56.7.")],
             title="What did <em>not</em> work"), "invert",
  say("Negatives", "What did not work, stated up front. Above three-by-three the classifier alone never beats the search. On three-by-three minimax is just as strong. Everything above three-by-three is sampled. And the self-play win needs search at play time.", "16s"))

A(split("What I would defend", "Three<br>claims", None,
        bullets([
            "<b>Proven:</b> on 3&times;3 the hard level cannot lose &mdash; every game walked.",
            "<b>Measured:</b> one temperature on one model gives three separated difficulty levels.",
            "<b>Measured:</b> on 6&times;6, structure + self-play take losses to a 2-ply search from 100% to 30%.",
            "Everything else is written down as a limit, next to the number it limits.",
        ]), "lemon", "", 5), "lemon",
  say("Claims", "Three claims I will defend: proven unbeatable on three-by-three; three difficulty levels from one knob; and on six-by-six, from losing every game to winning most.", "12s"))

A(split("AI use and the defense", "What was<br>mine", None,
        table(["", ""], [
            ["Claude Code", "Scaffolding, refactors, slide and form drafting"],
            ["Mine", "Labelling rule, acceptance test, every diagnosis and decision"],
            ["Verified by", "Running every number myself; tests independent of any text"],
            ["At the defense", "No AI. Live changes: a temperature, a hidden size, a new level"],
        ]), "ink", "", 5), "invert",
  say("AI use", "I used Claude Code for scaffolding and drafting. The decisions and the diagnoses are mine, every number was produced by running the code, and at the defense I modify it live without any AI.", "12s"))

A(close(12, "Twelve weeks: built, proven on 3&times;3, broken on bigger boards, then fixed one measured cause at a time.",
        "Everything in the repository",
        "README links every week's deck, PDF and form. docs/evidence/ holds the raw output behind every number.",
        "Questions", "Live demo: the browser client against the hosted model, any board size, any difficulty."),
  "lemon", say("Close", "That is the project. Everything is in the repository, linked week by week from the README. I am happy to take questions, or to play it live.", "10s"))
