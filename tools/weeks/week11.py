"""Week 11 - self-play (AlphaZero-shaped). Evidence: docs/evidence/week11/."""
from ng import *  # noqa: F401,F403

deck = Deck(11, "Self-play")
A = deck.add

A(cover(11, "No<br>teacher", "Self-play<br>beats search"), "lemon",
  say("Cover", "Week eleven. Every model so far copied a search, so the best it could ever do was draw that search. This week I removed the teacher.", "7s"))

A(headline("A perfect student<br>only <mark>draws</mark> its teacher", [
    ("", "Weeks 2&ndash;10", "Imitation", "Targets are the search's own choices. Matching them perfectly = playing exactly like it."),
    ("ink", "So the ceiling is", "The search", "Measured in week 8: above 3&times;3 it never beats alpha-beta."),
    ("lemon", "To go past it", "Own games", "Learn from the results of its own play, not from someone's labels."),
]), "", say("The ceiling", "If your targets are the teacher's moves, a perfect score means you play exactly like the teacher, which means you draw it. To beat it, the model has to learn from the results of its own games.", "14s"))

A(split("server/zero.py", "One net,<br>two heads,<br>a tree search", "Alpha-beta is only a yardstick at evaluation time. It never produces a label.",
        steps([
            ("Policy head", "Which moves look good. Starts the tree search in the right place."),
            ("Value head", "Who is winning from here. Replaces rollouts at the leaves."),
            ("PUCT search", "Explores the tree guided by both heads."),
            ("Self-play", "Visit counts become the policy target; the game result becomes the value target."),
        ]), "ink", "", 5), "invert",
  say("Design", "The design is the AlphaZero shape. One network with two heads: a policy that says which moves look good, and a value that says who is winning. A tree search uses both, and the games it plays against itself become the training data.", "16s"))

A(split("First attempt: from scratch, 100 simulations", "Completely<br><mark>flat</mark>", "62 iterations, 8,000 games. Still losing 60% to depth 2.",
        table(["Symptom", "What it meant"], [
            ["Value loss pinned near 0", "Nothing left to learn from the results"],
            ["Empty-board value 0.999", "Certain the first player wins"],
            ["Zero draws, 9-ply games", "Both sides blundering into quick wins"],
            ["100 sims / 36 moves", "<b>2.8 visits per root move</b>: search no better than the policy"],
        ]), "", "", 5), "",
  say("Failure", "The first attempt was completely flat, even after eight thousand games. The symptoms told me why: a hundred simulations spread over thirty-six legal moves is under three visits per move, so the search was no better than the raw policy and there was nothing to learn from.", "18s"))

A(headline("The fix: start smart,<br>search <mark>deeper</mark>", [
    ("", "Warm start", "From<br>week 10", "Trunk copied from the structural supervised net. Only the value head is new."),
    ("ink", "Simulations", "=320", "8.9 visits per root move instead of 2.8."),
    ("lemon", "Self-play games", "=700", "14 iterations &times; 50 games, about 16 s each on the Mac mini."),
]), "invert", say("Fix", "Two changes. Start from the week ten network instead of from nothing, and use three hundred and twenty simulations, almost nine visits per move. Then only seven hundred self-play games were needed.", "12s"))

A(split("Confirmation run: 6&times;6, 90 games each, randomised openings", "It <mark>beats</mark><br>the search<br>it learned<br>from", None,
        table(["Opponent", "Won", "Drawn", "Lost"], [
            ["Alpha-beta depth 2", "#59", "#4", "#27"],
            ["Alpha-beta depth 4", "#61", "#2", "#27"],
        ]) + bars([("vs d2", 59 / 90 * 100, "65.6% won"), ("vs d4", 61 / 90 * 100, "67.8% won")], big=True),
        "lemon", "", 5), "lemon",
  say("Result", "The confirmation run: ninety games each with random openings. Against depth two it wins fifty-nine and loses twenty-seven. Against depth four, sixty-one to twenty-seven. It now beats every opponent it was measured against.", "14s"))

A(split("Honest framing", "This is<br>network<br><mark>+ search</mark>", None,
        table(["", "vs depth 2 (W / D / L)"], [
            ["Raw policy, no search", "#36.7 / 6.7 / 56.7"],
            ["Policy + MCTS, 320 sims", "#53.3 / 16.7 / 30.0"],
        ]) + bullets([
            "The win belongs to network + search at play time, the AlphaZero design.",
            "The 'no search while you play' claim stays with the supervised model only.",
            "The game still serves the supervised model.",
        ], sm=True), "ink", "", 5), "invert",
  say("Framing", "I want to be precise about what won. It is the network plus a tree search at play time. The raw policy alone still loses. So 'no search at play time' remains true only for the supervised model, and that is what the game serves.", "15s"))

A(unverified([("90 games per opponent", "No confidence intervals. The margin is large, but it is a sample."),
              ("6&times;6 only", "Not run on 4&times;4 or 5&times;5."),
              ("Opening randomised", "Fair across sides, but not every opening is covered.")]), "",
  say("Limits", "Limits: ninety games, no confidence intervals, six-by-six only.", "8s"))

A(close(11, "Self-play with a policy+value net and MCTS. Diagnosed the from-scratch failure; warm start + 320 sims fixed it.",
        "59 / 4 / 27 &middot; 61 / 2 / 27",
        "vs alpha-beta depth 2 and depth 4. docs/evidence/week11/ zero*.log, confirm.log, zerometa_*.json.",
        "Put it all<br>together", "Week 12: the final presentation and the defense."),
  "lemon", say("Completed / Evidence / Next", "Completed: self-play that beats the search. Evidence: fifty-nine and sixty-one wins out of ninety. Next: the final presentation.", "10s"))
