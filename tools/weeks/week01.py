"""Week 1 - proposal, scope and the measurement plan. No implementation."""
from ng import *  # noqa: F401,F403

deck = Deck(1, "Proposal")
A = deck.add

A(cover(1, "Can a<br>network<br>play perfect?", "Proposal &amp;<br>canvas"), "lemon",
  say("Cover", "My project is number thirty-six from the project bank: a tic-tac-toe AI. This week is the proposal: what I will build, how I will measure it, and what is out of scope.", "8s"))

A(headline("One player.<br>One <mark>measurable</mark> capability.", [
    ("", "Most programs are", "A search", "Minimax always draws. Correct, but nothing is learned."),
    ("ink", "Or they are", "Random", "An 'easy' level that is just a dice roll pretending to be weak."),
    ("lemon", "I will build", "A learned<br>opponent", "Provably perfect at the top level, honestly beatable below it."),
]), "", say("Why this project", "Most tic-tac-toe programs are either a search that always draws, or a random generator pretending to be easy. Neither is a learned model, and neither is measurable. I want an opponent that is provably perfect at the top level and measurably weaker below it.", "15s"))

A(split("Problem definition", "A full<br>match,<br>every move<br>chosen by<br>the model",
        "A player opens the game, picks a difficulty and plays a complete match.",
        table(["", "Definition"], [
            ["Situation", "One board, one human, one model opponent, one difficulty per game"],
            ["Minimum success", "Playable end to end; <b>hard never loses</b>; easy is measurably weaker"],
            ["Out of scope", "Reinforcement learning, larger boards, accounts, opening book"],
            ["Why feasible", "Only <b>4,520</b> reachable positions &mdash; I can solve every one exactly"],
        ]), "", "", 5), "invert",
  say("Problem", "The situation is one board, one player, one model. The minimum success is a playable game where hard never loses and easy is measurably weaker. It is feasible because the whole game has four thousand five hundred and twenty positions, so I can measure against ground truth instead of estimating.", "18s"))

A(split("Input &rarr; output", "Board in.<br>Nine<br>probabilities<br>out.", None,
        table(["Input", "Processing", "Output"], [
            ["Nine cells", "27 features from the mover's view", "#9 probabilities"],
            ["Difficulty", "Temperature on the logits", "One legal cell"],
            ["Taken cells", "Masked before the softmax", "#0% on each"],
            ["Analyse", "Exact minimax per move", "Score table"],
        ], key_col=True), "ink", "", 5), "",
  say("I/O", "The input is the nine cells, encoded as twenty-seven features from the point of view of the player to move, so one model plays both X and O. The output is nine probabilities. Taken cells are masked out, and difficulty is a temperature on the same output.", "15s"))

A(headline("Three mechanisms.<br>Only <mark>one</mark> is the AI.", [
    ("", "Labels the data", "Minimax", "Exact value of every move. Used for training only, never while playing."),
    ("lemon", "The AI component", "Classifier", "Maps a board straight to a move distribution. Must be verified."),
    ("ink", "Makes difficulty", "Temperature", "One knob on one model turns into three levels."),
]), "invert",
  say("Mechanisms", "Three mechanisms. Minimax labels the training data and is the baseline. The classifier is the AI: it maps the board to a move with no search at play time. And temperature turns that one model into three difficulty levels.", "15s"))

A(split("Proposed KPIs &mdash; targets, not results", "How I<br>will know<br>it works", "No measured values exist yet. These are written before any code.",
        table(["KPI", "Target", "Method"], [
            ["Optimal-move accuracy", "#&ge; 99%", "argmax vs minimax optimal set, all 4,520"],
            ["Losing lines at hard", "#0", "Walk every opponent line, as X and as O"],
            ["Blunder rate by level", "#&ge; 10 pts apart", "Sample at each temperature"],
            ["Hard vs perfect play", "#100% draw", "2,000 games, sides alternate"],
            ["Inference time", "#&lt; 5 ms", "Time the forward pass"],
        ], tight=True), "", "", 4), "",
  say("KPIs", "These are targets, not results. The one that matters most is losing lines at hard: zero, checked by walking every possible opponent game. Accuracy alone can hide a model that loses, and I want a test that cannot.", "18s"))

A(headline("Risks I can<br>see from here", [
    ("", "Risk", "Almost right", "A model that is 'almost right' still loses games. Measure: exhaustive check, not accuracy."),
    ("", "Risk", "Fake difficulty", "Easy that feels random. Measure: derive levels from the model's own distribution."),
    ("ink", "Not a claim", "Generalising", "The goal is exact imitation of a solved game. I will say that openly."),
]), "",
  say("Risks", "The main risk is a model that is almost right, which still loses games. The second is an easy level that feels random instead of weak. And I will not claim generalisation: on a solved game the goal is exact imitation.", "15s"))

A(close(1, "Project defined, scoped and reduced to one measurable capability. Nothing implemented yet.",
        "Canvas &middot; problem &middot; KPI plan",
        "Ten-field canvas, scope boundary, five KPIs each with a measurement method.<br><br><em>No code, no results, no screenshots this week.</em>",
        "Every<br>position,<br>solved", "Week 2: enumerate every reachable position, label each with exact minimax, and demonstrate the non-AI baseline."),
  "lemon", say("Completed / Evidence / Next", "Completed: the project is defined and scoped. Evidence: the canvas and the KPI plan. Next week: enumerate every reachable position, solve each one exactly, and show the non-AI baseline.", "12s"))
