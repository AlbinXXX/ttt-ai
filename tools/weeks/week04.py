"""Week 4 - results, metrics and error analysis."""
from ng import *  # noqa: F401,F403

deck = Deck(4, "Results")
A = deck.add

A(cover(4, "What it<br>actually<br>does", "Results &amp;<br>metrics"), "lemon",
  say("Cover", "Week four: what the model actually does, measured against an exact oracle.", "5s"))

A(split("Metrics, and why these", "Metrics<br>that suit a<br>solved game",
        "No precision or recall: this is not detection, and one wrong move can lose a game that accuracy calls 96% correct.",
        table(["Metric", "Why it fits"], [
            ["Optimal-move accuracy", "The oracle answers every position exactly"],
            ["Losing lines (exhaustive)", "The only metric that can <b>prove</b> unbeatable"],
            ["Blunder rate per level", "Quantifies difficulty instead of naming it"],
            ["Win / draw / loss", "What a player actually experiences"],
            ["Inference time", "The cost of replacing search"],
        ]), "", "", 5), "",
  say("Metrics", "I picked metrics for a solved game. The key one is losing lines, counted exhaustively, because it is the only metric that can prove the model cannot lose.", "14s"))

A(headline("Headline results", [
    ("", "Optimal choices", "=4,520<br>/ 4,520", ""),
    ("ink", "Losing lines at hard", "=0", "Over every opponent game."),
    ("lemon", "vs perfect play", "=100%", "Draws, 2,000 games."),
]), "invert", say("Headline", "All four thousand five hundred and twenty choices optimal, zero losing lines, and every game against perfect play is a draw.", "10s"))

A(split("2,000 games per matchup, sides alternate", "Strength by<br>difficulty", "Win / draw / loss for the model.",
        table(["Level", "vs random", "vs perfect"], [
            ["Easy", "#49.9 / 12.9 / 37.1", "#0 / 15.7 / 84.3"],
            ["Medium", "#81.9 / 10.0 / 8.1", "#0 / 56.9 / 43.1"],
            ["Hard", "#86.2 / 13.8 / 0.0", "#0 / 100 / 0"],
            ["Minimax", "#91.0 / 9.0 / 0.0", "#0 / 100 / 0"],
            ["Random", "#44.1 / 11.9 / 44.0", "#0 / 14.2 / 85.8"],
        ]), "", "", 4), "",
  say("Strength", "Two thousand games per matchup. Hard never loses to anyone. Medium and easy lose more and more, and easy is close to random against a perfect player.", "15s"))

A(split("One knob", "Difficulty<br>is one<br><mark>temperature</mark>",
        "Same weights at every level. Nothing is handicapped and no random move is ever injected.",
        bars([("Easy T6", 45.5 / 50 * 100, "45.5%"), ("Med T0.75", 12.2 / 50 * 100, "12.2%"),
              ("Hard T0", 0.5, "0.0%")], big=True)
        + '<p class="body sm" style="margin-top:12px">Blunder rate: how often the chosen move is not optimal.</p>',
        "", "", 5), "invert",
  say("Difficulty", "All three levels are the same weights. Only the temperature changes, and the blunder rate falls from forty-five percent to twelve to zero. A weak move at easy is one the model itself ranked high enough to sample.", "15s"))

A(figure("Confidence<br>tracks the<br>game", "04_easy_blunder.png",
         "The same opening at easy: the distribution is deliberately flat.",
         "At hard the reply puts 43% on the centre &mdash; least certain where every move draws, most certain where one is forced."), "",
  say("Confidence", "The model is least confident exactly where the oracle says all moves are equal, and most confident where one move is forced. Its confidence follows the structure of the game.", "12s"))

A(split("Error analysis", "What I did<br>not expect", None,
        table(["Observation", "Explanation"], [
            ["Hard wins 86.2%, minimax 91.0% vs random", "They break ties between drawing moves differently. Optimal is not maximally exploitative."],
            ["Temperature does nothing on move one", "All openings score 0, so nothing to separate"],
            ["Easy still wins half vs random", "Sampling a good distribution is not playing randomly"],
        ]), "ink", "", 4), "",
  say("Errors", "The surprise: minimax beats my model against a random player, ninety-one to eighty-six. Both are perfect, but they choose differently between moves that all draw, and minimax happens to punish weak play more.", "15s"))

A(unverified([("No held-out set", "The data is the whole game. Accuracy measures faithfulness to the oracle, not generalisation."),
              ("Synthetic opponents", "Random and perfect are the extremes. Neither plays like a human."),
              ("One seed", "Stable to about a point, not to the decimal.")]), "invert",
  say("Limits", "Three limits. There is no held-out set because the data is the whole game. The opponents are synthetic. And each matchup is one seed.", "12s"))

A(close(4, "The model is measured against both baselines under the same conditions; difficulty is a number, not a label.",
        "evaluate.py &middot; 2,000 games",
        "Strength suite, exhaustive check, recorded outcomes, screenshots at two temperatures.",
        "How much<br>model?", "Week 5: the controlled experiment &mdash; how much capacity is needed, and is the classifier worth anything over minimax?"),
  "lemon", say("Completed / Evidence / Next", "Completed: measured against both baselines. Evidence: evaluate.py and the tables. Next: a controlled experiment on capacity and on whether the classifier is worth it at all.", "10s"))
