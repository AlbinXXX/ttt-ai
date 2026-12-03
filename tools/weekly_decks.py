#!/usr/bin/env python3
"""The six weekly decks for ECS-609, in the style of the course examples."""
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
SHOT = "../figures/"
AUTHOR = "Albin Rushiti"
BYLINE = "Individual project - ECS-609 - Tetovo group"

REPORT_TO_CLASS = lambda completed, evidence, nxt: {
    "h": "My report to the class",
    "rows": [["COMPLETED", completed], ["EVIDENCE", evidence], ["NEXT STEP", nxt]],
}

# ===================================================================== W1
W1 = {
    "week": 1, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 1 - Project proposal and canvas",
    "lead": "One player, one problem and one measurable AI capability",
    "footer": "Project Canvas - %s" % AUTHOR,
    "slides": [
        {"title_slide": True},
        {"h": "Why I chose this project",
         "lead": "I want an opponent that is provably perfect at the top level and honestly beatable below it.",
         "rows": [
             ["My motivation", "Most small tic-tac-toe programs are either a search that always draws or a random generator pretending to be easy. Neither is a learned model and neither is measurable."],
             ["Value for the player", "Three difficulty levels that differ in a way I can quantify, not just a label on a button."],
             ["Why it is feasible", "The whole game has 4,520 reachable non-terminal positions. I can enumerate every one of them and solve each exactly, so I can measure the model against ground truth instead of estimating."],
         ]},
        {"h": "Strict problem definition",
         "lead": "A player opens the game, selects a difficulty and plays a complete match against a model that chooses every move.",
         "rows": [
             ["The situation I address", "One board, one human player, one model opponent, one difficulty setting per game."],
             ["Minimum version success", "The game is playable end to end, the hard level never loses a single game, and the easy level is measurably weaker."],
             ["Out of scope", "Reinforcement learning and self-play, larger boards, Connect-Four, accounts, matchmaking, persistence between sessions and an opening book."],
         ]},
        {"h": "Users and responsibilities",
         "cols": ["Role", "Need", "Prototype responsibility"],
         "rows": [
             ["Player", "An opponent that matches their level", "Selects difficulty and side, plays through the browser or terminal"],
             ["Me as developer", "A model I can measure and defend", "Dataset, training, evaluation, client and model host"],
             ["Model host", "Serve a move on request", "Loads the trained weights and answers one position per request"],
             ["Examiner", "Verifiable claims", "Runs the test suite and the exhaustive check without my help"],
         ]},
        {"h": "System input and output",
         "cols": ["Planned input", "Processing", "Expected output"],
         "rows": [
             ["Board of nine cells", "Encode to 27 features from the mover's point of view", "Probability for each of the nine cells"],
             ["Chosen difficulty", "Apply a temperature to the model's logits", "A single legal cell to play"],
             ["Occupied cells", "Mask illegal moves before the softmax", "Zero probability on every taken cell"],
             ["Request for analysis", "Exact minimax score per legal move", "Score table plus the model's view at each difficulty"],
         ]},
        {"h": "My objectives and limits",
         "rows": [
             ["Functional objective", "A playable game in a browser and in a terminal, with three difficulty levels served by one trained model."],
             ["Measurable AI capability", "A feed-forward classifier that reproduces optimal play from the board alone, with no game-tree search at play time."],
             ["Implementation limit", "About 40 hours over six weeks. One supervised model, trained once, no retraining during play and no claim that the model generalises beyond tic-tac-toe."],
         ]},
        {"h": "Methodology and week 1 work",
         "cols": ["Step", "Work I will do", "Proposed time"],
         "rows": [
             ["Definition", "Canvas, problem statement, scope boundary", "2 hours"],
             ["Requirements", "Inputs, outputs, encoding and difficulty definition", "2 hours"],
             ["Test plan", "KPIs, the exhaustive check and the test groups", "2 hours"],
             ["Review", "Feedback, decision log and this weekly report", "2 hours"],
         ],
         "note": "I work in a short cycle: define, build, measure, write down what the measurement actually said."},
        {"h": "Baseline and measurement plan",
         "rows": [
             ["Current situation", "Minimax solves this game exactly and is the standard solution. Any learned model has to be compared against it, not against nothing."],
             ["Technical baseline without AI", "The minimax oracle itself, plus a random legal-move player as the lower bound. Both play under identical test conditions."],
             ["The comparison I will make", "The same 4,520 positions and the same opponents for every method, with the move chosen by each method recorded and scored against the oracle."],
         ]},
        {"h": "Proposed KPIs",
         "compact": True,
         "cols": ["KPI", "Initial target", "Planned method"],
         "rows": [
             ["Optimal-move accuracy", "at least 99% of 4,520 positions", "Compare the model's argmax with the exact minimax optimal set"],
             ["Losing lines at hard", "exactly 0", "Walk every possible opponent line against the model, as X and as O"],
             ["Blunder rate by level", "separated by at least 10 points", "Sample moves at each temperature and score them against the oracle"],
             ["Result against perfect play", "hard draws 100%", "2,000 games per matchup, alternating sides"],
             ["Inference time", "under 5 ms per move", "Time the forward pass on the host"],
         ],
         "note": "Targets for discussion with the professor. No measured values yet."},
        {"h": "Game states, minimax and the classifier",
         "cols": ["Mechanism", "Its task", "Limitation"],
         "rows": [
             ["Game state enumeration", "Produces every position the game can reach", "Only valid because tic-tac-toe is small enough to enumerate"],
             ["Minimax", "Labels each position with the exact value of every move", "Used for labelling only; it is not consulted while the game is being played"],
             ["Neural classifier", "Maps a board directly to a move distribution", "Must be verified, because a near-correct policy still loses games"],
             ["Temperature", "Turns one model into three difficulty levels", "Has no effect on a position where every move is equally good"],
         ]},
        {"h": "Risks and limitations",
         "compact": True,
         "cols": ["Risk", "Proposed measure", "What remains open"],
         "rows": [
             ["A model that is almost right still loses", "Verify by exhaustive search, not by accuracy alone", "How much capacity is actually required"],
             ["Difficulty that feels random rather than weak", "Derive all levels from the model's own distribution", "Whether players perceive the difference"],
             ["Overfitting the enumerated states", "State openly that exact imitation, not generalisation, is the goal", "The model says nothing about unseen games"],
             ["Hidden dependency on my own test code", "Fixed expected values written before training", "Independent re-run by the examiner"],
         ]},
        {"h": "What this project is not",
         "rows": [
             ["Not a search engine", "The deployed system performs no game-tree search when it plays. The network alone selects the move."],
             ["Not reinforcement learning", "There is no self-play and no reward signal. This is supervised imitation of an exact oracle."],
             ["Not a general game player", "The model is trained on tic-tac-toe states only and makes no claim beyond them."],
         ]},
        {"h": "Week 1 deliverables and evidence",
         "cols": ["Target artifact", "Required contents", "Status presented today"],
         "rows": [
             ["Project Canvas", "Ten fields and a 60-second pitch", "Submitted"],
             ["Problem and scope", "User, minimum version, exclusions", "Submitted"],
             ["Test plan and KPIs", "Targets and the measurement method", "Proposed targets only"],
             ["Decision and AI log", "Decisions, tools used, verification", "Started, to be completed with real actions"],
         ],
         "note": "I present no implementation, no results and no screenshots this week."},
        REPORT_TO_CLASS(
            "The project is defined, scoped and reduced to one measurable capability. Nothing is implemented yet.",
            "Canvas, problem statement, KPI table and the planned test method.",
            "By week 2 I will enumerate every reachable position, label it with exact minimax, and demonstrate the non-AI baseline."),
    ],
}

# ===================================================================== W2
W2 = {
    "week": 2, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 2 - Game states and the non-AI baseline",
    "lead": "Every reachable position, solved exactly, before any model exists",
    "footer": BYLINE,
    "slides": [
        {"title_slide": True},
        {"h": "My commitment for week 2",
         "rows": [
             ["Weekly objective", "Build the data structure, generate the complete dataset of game states and demonstrate a working non-AI baseline whose output I can check by hand."],
             ["Dependency on week 1", "The scope from week 1 holds: tic-tac-toe only, supervised imitation, no self-play."],
             ["The 8-hour plan", "3 hours for the rules and the state enumeration, 3 for the minimax labeller, 2 for tests and documentation."],
         ]},
        {"h": "The data model",
         "cols": ["Entity", "Key fields", "Constraint"],
         "rows": [
             ["Position", "Nine cells, each 0 empty, 1 for X, 2 for O", "Must be reachable from the empty board by legal alternating play"],
             ["Player to move", "Derived, not stored", "X moves on even plies, O on odd plies, so the board alone determines it"],
             ["Move score", "One exact minimax value per legal cell", "Scored from the point of view of the player to move"],
             ["Target row", "Nine probabilities", "Sums to 1; exactly 0 on every occupied cell"],
         ]},
        {"h": "How the dataset is generated",
         "lead": "There is no sampling and no collection step. The population is finite, so I take all of it.",
         "rows": [
             ["Method", "Depth-first walk from the empty board, following every legal move, keeping each distinct non-terminal position once."],
             ["Result", "4,520 positions. Terminal boards are excluded because no move is required in them."],
             ["Data card", "Fully synthetic, generated by my own code, deterministic and reproducible. No personal data of any kind is involved."],
             ["Why no train/test split", "The dataset is the complete population of positions the game can present. The goal is exact imitation of a known oracle, not generalisation to unseen data, and I report this openly rather than inventing a held-out set."],
         ]},
        {"h": "The labelling rule",
         "lead": "Each move is scored by exact minimax, with faster wins and slower losses preferred.",
         "rows": [
             ["Score of a move", "Plus (10 minus plies) for a forced win, minus (10 minus plies) for a forced loss, 0 for a draw."],
             ["Why the ply term", "Without it the oracle treats a win in one move and a win in five as equal, and the opponent looks careless."],
             ["Feature encoding", "27 values: empty, mine, theirs for each of the nine cells, always from the mover's point of view, so one model plays both X and O."],
         ]},
        {"h": "From scores to a target distribution",
         "lead": "The label is not a single best move. It is a distribution over all legal moves, weighted by how good each one is.",
         "rows": [
             ["Rule", "Softmax over 0.6 times the minimax score of each legal move."],
             ["Worked example - empty board", "All nine opening moves draw with perfect play, so all nine score 0 and each receives 11.1%. Verified by hand against the oracle."],
             ["Worked example - forced block", "When one move prevents an immediate loss and the others lose, the mass collapses onto that move."],
             ["Why this matters later", "The argmax stays optimal, while weaker moves keep probability in proportion to how weak they are. That single property is what will produce three difficulty levels from one model."],
         ]},
        {"h": "The non-AI baseline",
         "cols": ["Baseline", "What it does", "Role in the comparison"],
         "rows": [
             ["Minimax oracle", "Searches the game tree and returns an exact optimal move", "Upper bound and the labelling source"],
             ["Random legal move", "Picks uniformly among empty cells", "Lower bound, to show any measured skill is real"],
             ["Manual calculation", "Hand-checked positions with a known answer", "Confirms the oracle itself is correct"],
         ],
         "note": "Both baselines run under identical test conditions and are reported in every later comparison."},
        {"h": "Tests I ran this week",
         "compact": True,
         "cols": ["Case", "Expected", "Actual", "Result"],
         "rows": [
             ["Reachable non-terminal positions", "4,520", "4,520", "PASS"],
             ["No duplicate positions in the dataset", "0 duplicates", "0 duplicates", "PASS"],
             ["No terminal board present", "0", "0", "PASS"],
             ["Every target row sums to 1", "true", "true", "PASS"],
             ["Zero probability on occupied cells", "true", "true", "PASS"],
             ["Oracle takes an immediate win", "cell 3 only", "cell 3 only", "PASS"],
             ["Oracle blocks a forced loss", "cell 3 only", "cell 3 only", "PASS"],
             ["Empty board is a draw", "0", "0", "PASS"],
         ],
         "note": "One case failed first: I had expected a block in a position where an immediate win existed. The code was right and my expectation was wrong; the case was corrected and recorded."},
        {"h": "Week 2 deliverables and evidence",
         "cols": ["Artifact", "Content", "Status"],
         "rows": [
             ["ttt.py", "Rules, minimax oracle, encoding, dataset generation", "Working"],
             ["Dataset", "4,520 labelled positions, regenerated deterministically on every run", "Working"],
             ["Data card", "Synthetic, self-generated, no personal data", "Written"],
             ["Test log", "Expected against actual for every case", "Recorded as CSV"],
         ]},
        REPORT_TO_CLASS(
            "The complete state space is enumerated and exactly labelled, and both non-AI baselines run. No learned model exists yet.",
            "ttt.py, the 4,520-position dataset, the hand-checked worked examples and the week 2 test log.",
            "By week 3 I will train the classifier and demonstrate a playable game in which the network, not the search, chooses every move."),
    ],
}

# ===================================================================== W3
W3 = {
    "week": 3, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 3 - Functional prototype",
    "lead": "A playable game in which a trained network chooses every move",
    "footer": BYLINE,
    "slides": [
        {"title_slide": True},
        {"h": "My commitment for week 3",
         "rows": [
             ["Objective", "Train the classifier on the week 2 dataset and demonstrate a complete workflow from a clicked cell to a model-chosen reply."],
             ["Prerequisite", "The labelled dataset and the baselines from week 2, which are working."],
             ["The 8-hour plan", "3 hours for training, 3 for the model host and the game clients, 2 for validation and error handling."],
         ]},
        {"h": "The trained model",
         "kpi": [["27-128-128-9", "fully connected, ReLU"],
                 ["21,257", "parameters"],
                 ["13.5 s", "to train on the host"],
                 ["100%", "optimal-move accuracy"]],
         "rows": [
             ["Training", "Masked softmax cross-entropy against the week 2 target distributions, full-batch Adam, learning rate 0.003, 4,000 epochs, fixed seed."],
             ["Masking", "Occupied cells are removed before the softmax, so the network can never propose an illegal move."],
             ["Accuracy", "On all 4,520 positions the model's highest-probability move is a minimax-optimal move. This is a training-set figure by construction, as explained in week 2."],
         ]},
        {"h": "System architecture",
         "lead": "The model is hosted on a separate machine. The game client never loads the weights.",
         "cols": ["Component", "Where it runs", "Responsibility"],
         "rows": [
             ["Browser or terminal client", "My laptop", "Draws the board, enforces the rules of the game, shows the model's reasoning"],
             ["Local HTTP server", "My laptop", "Serves the page and forwards each position to the model host"],
             ["Model host", "Mac mini, Apple M4", "Loads the trained weights once and answers one position per request"],
             ["Transport", "One long-lived SSH process", "A single JSON line in, a single JSON line out, per move"],
         ]},
        {"h": "The request protocol",
         "compact": True,
         "cols": ["Request", "Input", "Response"],
         "rows": [
             ["ping", "none", "Model architecture, parameter count, accuracy and host name"],
             ["move", "Board of nine digits and a difficulty", "Chosen cell, full probability vector, confidence, temperature, and whether the move was optimal"],
             ["analyze", "Board of nine digits", "Exact minimax score per legal move and the model's distribution at each difficulty"],
         ],
         "note": "Every response states whether the move it just made was optimal, so the client can label the model's own mistakes in front of the player."},
        {"h": "Input validation and error handling",
         "compact": True,
         "cols": ["Condition", "Handling", "Verified"],
         "rows": [
             ["Board that is not nine characters of 0, 1 or 2", "Rejected before it reaches the model", "PASS"],
             ["Cell value outside the allowed set", "Rejected with an explicit error", "PASS"],
             ["Unknown difficulty name", "Rejected, no move returned", "PASS"],
             ["Position that is already won", "Rejected; no move exists in a finished game", "PASS"],
             ["Full board", "Rejected for the same reason", "PASS"],
             ["SSH pipe lost mid-game", "Reported in the interface as unreachable, the game is not left silently frozen", "PASS"],
         ]},
        {"h": "The prototype",
         "image": (SHOT + "02_hard_probs.png",
                   "The browser client. The model has replied to the opening move; each empty cell shows the probability the network assigned to it before the move was played."),
         },
        {"h": "What the interface shows",
         "rows": [
             ["Move provenance", "Every model move is logged with its confidence, its temperature, whether it was optimal, the inference time and the SSH round trip."],
             ["Probability map", "The distribution is drawn on the board for the position the model actually reasoned about, not the position after its move."],
             ["Position analysis", "A player can ask for the exact minimax score of every legal move beside the model's own view, which makes the model's errors visible rather than hidden."],
         ]},
        {"h": "Measured latency",
         "kpi": [["0.0099 ms", "the forward pass alone"],
                 ["0.2-0.5 ms", "a full request on the host"],
                 ["~90 ms", "SSH round trip, end to end"]],
         "note": "A one-off 1.3 s connection setup is paid once per session, not per move. The network cost dominates the model cost by four orders of magnitude, which is the practical argument for one persistent connection instead of one SSH call per move."},
        {"h": "Week 3 deliverables and evidence",
         "cols": ["Artifact", "Content", "Status"],
         "rows": [
             ["train.py and model weights", "Reproducible training with a fixed seed", "Working"],
             ["serve.py", "Model host with the three-command protocol", "Working"],
             ["Browser and terminal clients", "Complete playable game, three difficulties", "Working"],
             ["Validation tests", "Six rejection cases, all passing", "Recorded"],
         ]},
        REPORT_TO_CLASS(
            "The prototype plays a complete game. The network selects every move it makes, with no search at play time.",
            "Live demonstration, the screenshot above, the protocol transcripts and the validation cases.",
            "By week 4 I will report measured results: accuracy, difficulty separation, and the outcome of 2,000 games per matchup against both baselines."),
    ],
}

# ===================================================================== W4
W4 = {
    "week": 4, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 4 - Results, metrics and evaluation",
    "lead": "What the model actually does, measured against an exact oracle",
    "footer": BYLINE,
    "slides": [
        {"title_slide": True},
        {"h": "My commitment for week 4",
         "rows": [
             ["Objective", "Select metrics that suit a solved game, measure the model against both baselines and report the numbers that came out, including the ones I did not want."],
             ["Prerequisite", "The working prototype from week 3."],
             ["The 8-hour plan", "2 hours to choose and justify the metrics, 4 to run the measurements, 2 for the error analysis."],
         ]},
        {"h": "The metrics I selected, and why",
         "compact": True,
         "cols": ["Metric", "Why it suits this project", "Limitation"],
         "rows": [
             ["Optimal-move accuracy", "The oracle gives a correct answer for every position, so accuracy is exact rather than estimated", "Measured on the full population, so it cannot be read as generalisation"],
             ["Losing lines, exhaustive", "The only metric that can prove a claim of unbeatability", "Only tractable because the game is small"],
             ["Blunder rate per level", "Quantifies difficulty instead of labelling it", "Depends on the sample of positions used"],
             ["Win / draw / loss", "The outcome a player actually experiences", "Needs many games to be stable; I use 2,000 per matchup"],
             ["Inference time", "Shows the cost of replacing search with a model", "Dominated by the network round trip in deployment"],
         ],
         "note": "Precision, recall and F1 are not reported: this is not a detection task, and a single wrong move can lose a game that accuracy alone would call 96% correct."},
        {"h": "Headline results",
         "kpi": [["4,520 / 4,520", "positions where the model's choice is minimax-optimal"],
                 ["0", "losing lines at hard, over every possible opponent game"],
                 ["100%", "of games against perfect play end in a draw"]],
         "note": "Measured on the deployed 27-128-128-9 model. Every figure on this slide is reproducible with the scripts in the repository."},
        {"h": "Strength by difficulty",
         "lead": "2,000 games per matchup, sides alternating, reported as win / draw / loss for the model.",
         "cols": ["Level", "Against a random player", "Against perfect play"],
         "rows": [
             ["Easy", "49.9 / 12.9 / 37.1", "0.0 / 15.7 / 84.3"],
             ["Medium", "81.9 / 10.0 / 8.1", "0.0 / 56.9 / 43.1"],
             ["Hard", "86.2 / 13.8 / 0.0", "0.0 / 100.0 / 0.0"],
             ["Minimax baseline", "91.0 / 9.0 / 0.0", "0.0 / 100.0 / 0.0"],
             ["Random baseline", "44.1 / 11.9 / 44.0", "0.0 / 14.2 / 85.8"],
         ]},
        {"h": "Difficulty is one knob, and it is separated",
         "cols": ["Level", "Temperature", "Blunder rate", "Share of games lost to a random player"],
         "rows": [
             ["Easy", "6.0, sampled", "45.5%", "37.1%"],
             ["Medium", "0.75, sampled", "12.2%", "8.1%"],
             ["Hard", "0, argmax", "0.0%", "0.0%"],
         ],
         "note": "All three levels are the same weights. Nothing is handicapped, no random move is ever injected: a weak move at easy is a move the model itself ranked highly enough to sample."},
        {"h": "Confidence behaves the way it should",
         "images": [(SHOT + "02_hard_probs.png", "Opening reply: 43.0% on the centre, because every opening move draws."),
                    (SHOT + "04_easy_blunder.png", "The same position at easy: the distribution is deliberately flat.")],
         "note": "The model is least certain where the oracle says all moves are equal, and most certain where one move is forced. Confidence tracks the structure of the game rather than the model's mood."},
        {"h": "Error analysis",
         "compact": True,
         "cols": ["Observation", "Explanation", "Consequence"],
         "rows": [
             ["Hard wins 86.2% against a random player, minimax wins 91.0%", "Among moves that all draw against perfect play, the two methods break ties differently; minimax happens to pick lines that punish a weak opponent more often", "Neither ever loses, but optimal play is not the same as maximally exploiting a bad opponent"],
             ["Temperature does nothing on the first move", "All nine openings score 0, so the distribution is near-uniform at every temperature", "Difficulty only becomes visible once the position has a right answer"],
             ["Easy still wins half its games against a random player", "Sampling from a good distribution is not the same as playing randomly", "Easy is weak, not broken"],
         ]},
        {"h": "Limitations of these results",
         "rows": [
             ["No held-out set", "The dataset is the entire population of reachable positions. Accuracy here measures faithfulness to the oracle, not generalisation, and I will not present it as the latter."],
             ["Opponent models are synthetic", "A random player and a perfect player are the two extremes. Neither behaves like a human, so these numbers do not predict how the levels feel to play."],
             ["Single seed per matchup", "Each matchup is 2,000 games under one seed. The figures are stable to about a percentage point, not to the decimal."],
         ]},
        {"h": "Week 4 deliverables and evidence",
         "cols": ["Artifact", "Content", "Status"],
         "rows": [
             ["evaluate.py", "Strength suite and the exhaustive check", "Working"],
             ["Results tables", "Every figure on these slides", "Recorded"],
             ["Screenshots", "Confidence behaviour at two difficulties", "Captured from the running prototype"],
         ]},
        REPORT_TO_CLASS(
            "The model is measured against both baselines under identical conditions, and the difficulty levels are separated by a number rather than a label.",
            "The results tables above, evaluate.py and the recorded game outcomes.",
            "By week 5 I will run the controlled experiment: how much network capacity is actually required, and whether the classifier adds measurable value over the minimax baseline."),
    ],
}

# ===================================================================== W5
W5 = {
    "week": 5, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 5 - Experiment and model comparison",
    "lead": "How much model is needed, and what the model is actually worth",
    "footer": BYLINE,
    "slides": [
        {"title_slide": True},
        {"h": "Experimental question and hypothesis",
         "rows": [
             ["Question", "Can a feed-forward classifier with no search reproduce optimal play, how much capacity does that require, and does it add measurable value over the minimax baseline?"],
             ["Hypothesis A", "A small network will be enough, because the mapping from board to best move is simple."],
             ["Hypothesis B", "High optimal-move accuracy will imply strong play."],
             ["Why it is worth testing", "Both are the assumptions a reader would make by default, and the experiment can falsify them exactly."],
         ]},
        {"h": "Controlled setup",
         "compact": True,
         "cols": ["Held constant", "Value"],
         "rows": [
             ["Dataset", "The same 4,520 labelled positions for every model"],
             ["Targets", "The same minimax-derived distributions"],
             ["Training", "Same optimiser, learning rate, epochs and seed"],
             ["Test conditions", "Same opponents, same number of games, same seeds"],
             ["Varied", "Only the hidden layers of the network"],
         ]},
        {"h": "Capacity comparison",
         "cols": ["Model", "Parameters", "Optimal-move accuracy", "Losing lines", "Against perfect play"],
         "rows": [
             ["Linear, no hidden layer", "252", "64.6%", "484", "0 / 0 / 100"],
             ["MLP with 16 hidden units", "601", "96.0%", "35", "0 / 70.7 / 29.3"],
             ["MLP 128-128 (deployed)", "21,257", "100.0%", "0", "0 / 100 / 0"],
             ["Minimax baseline", "none", "100% by definition", "0", "0 / 100 / 0"],
             ["Random baseline", "none", "12.5%", "many", "0 / 14.2 / 85.8"],
         ],
         "note": "Losing lines counts every distinct game a perfect opponent could force against that model, walking all possibilities as X and as O."},
        {"h": "The finding that matters",
         "lead": "96% optimal-move accuracy still loses 29.3% of its games.",
         "rows": [
             ["What happened", "The 16-unit network is wrong on roughly one position in twenty-five. In a game of five moves those errors compound, and 35 distinct losing lines exist against it."],
             ["Why hypothesis B is false", "Accuracy averages over positions. A game is a chain, so a single error in a critical position is not averaged away, it ends the game."],
             ["What I changed", "I stopped treating accuracy as the acceptance criterion and made the exhaustive losing-line count the decisive KPI. Only the 128-128 model passes it."],
         ]},
        {"h": "Classifier against the baseline",
         "compact": True,
         "cols": ["Measure", "Classifier", "Minimax baseline", "Verdict"],
         "rows": [
             ["Losing lines", "0", "0", "Equal"],
             ["Against perfect play", "100% draw", "100% draw", "Equal"],
             ["Against a random player", "86.2% wins", "91.0% wins", "Baseline is better"],
             ["Time per move, warm", "0.0099 ms", "0.0030 ms", "Baseline is faster"],
             ["Time per move, cold solve", "0.0099 ms", "9.76 ms", "Classifier is faster"],
             ["Graded difficulty", "One temperature knob", "Requires a second mechanism", "Classifier only"],
         ]},
        {"h": "Temperature sweep",
         "lead": "One trained model, nine settings of a single parameter.",
         "tight": True,
         "cols": ["Temperature", "Blunder rate", "Games lost to a random player"],
         "rows": [
             ["0.00 (argmax)", "0.0%", "0.0%"], ["0.25", "1.1%", "0.3%"],
             ["0.50", "6.7%", "2.7%"], ["0.75 (medium)", "12.9%", "7.3%"],
             ["1.00", "19.2%", "11.7%"], ["2.00", "32.7%", "23.0%"],
             ["4.00", "42.0%", "35.8%"], ["6.00 (easy)", "45.5%", "36.2%"],
             ["10.00", "47.5%", "38.5%"],
         ],
         "note": "Difficulty is continuous and monotonic, and it saturates near 47% because even a flat distribution still cannot propose an illegal move. The three shipped levels are chosen points on this curve."},
        {"h": "Does the AI component add measurable value?",
         "rows": [
             ["Honest answer for strength", "No. For a solved game this size, minimax equals the classifier in strength and beats it slightly in speed and in exploitation of weak opponents. I will not claim an improvement that the measurements do not show."],
             ["Where the value is real", "One model produces a calibrated distribution over moves. From it I get three verified difficulty levels, a confidence number per move and a self-reported blunder flag, with one mechanism rather than three."],
             ["What the experiment taught me", "That the right acceptance test for a game policy is exhaustive verification, and that a plausible-sounding accuracy figure can hide a model that loses."],
         ]},
        {"h": "Failure cases and experimental limits",
         "compact": True,
         "cols": ["Case", "What happens", "Status"],
         "rows": [
             ["Linear model", "Loses to perfect play in every game", "Expected; kept as evidence of the capacity floor"],
             ["16-unit model", "Draws most games but has 35 losing lines", "Rejected by the acceptance criterion"],
             ["Easy level", "Loses to a random player 37% of the time", "Intended behaviour, not a defect"],
             ["Conclusions beyond tic-tac-toe", "Not supported", "The experiment varies one factor in one solved game"],
         ]},
        {"h": "Week 5 deliverables and evidence",
         "cols": ["Artifact", "Content", "Status"],
         "rows": [
             ["experiment.py", "Trains all three models and runs every comparison", "Working"],
             ["experiment_results.json", "Raw output behind every table here", "Recorded"],
             ["Comparison tables", "Capacity, baseline and temperature sweep", "On these slides"],
         ]},
        REPORT_TO_CLASS(
            "The experiment ran and falsified one of my two hypotheses. Capacity matters more than I expected, and accuracy is the wrong acceptance test.",
            "experiment.py, the raw results file and the three tables above, all reproducible from a clean checkout.",
            "By week 6 I will verify the final system exhaustively, retest after the defects I found, and prepare the demonstration and defense."),
    ],
}

# ===================================================================== W6
W6 = {
    "week": 6, "title": "Tic-Tac-Toe AI",
    "subtitle": "Week 6 - Final verification and defense",
    "lead": "Proving the claim instead of sampling it",
    "footer": BYLINE,
    "slides": [
        {"title_slide": True},
        {"h": "My commitment for week 6",
         "rows": [
             ["Objective", "Verify every claim in the project exhaustively, retest after the corrections I made, and state openly what is not verified."],
             ["Prerequisite", "The experiment from week 5 and the acceptance criterion it produced."],
             ["The 8-hour plan", "3 hours for the exhaustive verification, 2 for the defect retest, 3 for documentation and the defense script."],
         ]},
        {"h": "Exhaustive verification",
         "lead": "Not a sample of games. Every game the opponent could possibly play.",
         "cols": ["Model plays", "Wins", "Draws", "Losses", "Game positions walked"],
         "rows": [["As X", "133", "18", "0", "414"],
                  ["As O", "366", "227", "0", "1,836"],
                  ["Total", "499", "245", "0", "2,250"]],
         "note": "The hard level is deterministic, so the complete set of games against it is finite and can be enumerated. Zero losses here is a proof for this policy, not a statistic."},
        {"h": "Full test suite",
         "cols": ["Group", "Cases", "What it covers", "Result"],
         "rows": [
             ["Rules", "6", "Win detection, draw detection, whose turn it is", "6 pass"],
             ["Oracle", "5", "Minimax values, immediate wins, forced blocks", "5 pass"],
             ["Dataset", "8", "Size, duplicates, valid distributions, legal masking", "8 pass"],
             ["Model", "5", "Accuracy, determinism at hard, exploration at easy", "5 pass"],
             ["Protocol", "8", "Validation and every rejection path", "8 pass"],
             ["Latency", "2", "Inference time under load", "2 pass"],
         ],
         "note": "34 of 34 cases pass. Expected values were written before the model was trained and are stored in the repository as a CSV log."},
        {"h": "Defects I found, and the retest",
         "compact": True,
         "cols": ["Defect", "Cause", "Fix and retest"],
         "rows": [
             ["Numerical warnings during training", "The illegal-move mask used a value so large it produced invalid arithmetic in the host's linear algebra library", "Replaced with a finite sentinel, retrained, warnings gone, accuracy unchanged at 100%"],
             ["Probability map showed a dash on the model's own move", "The map was drawn against the board after the move instead of the position the model reasoned about", "Now drawn against the pre-move position; the chosen cell shows its own probability"],
             ["A test case failed", "My expected value was wrong: I expected a block in a position that contained an immediate win", "Expectation corrected; the code was right and the case now passes"],
         ],
         "note": "I report the third item because the course asks for honest evidence, including the times the error was mine."},
        {"h": "Final KPI results",
         "compact": True,
         "cols": ["KPI", "Week 1 target", "Final measured", "Met"],
         "rows": [
             ["Optimal-move accuracy", "at least 99%", "100.0%, 4,520 of 4,520", "Yes"],
             ["Losing lines at hard", "0", "0, over 2,250 positions walked", "Yes"],
             ["Difficulty separation", "at least 10 points", "45.5%, 12.2%, 0.0% blunder rate", "Yes"],
             ["Hard against perfect play", "100% draws", "100% draws over 2,000 games", "Yes"],
             ["Inference time", "under 5 ms", "0.0099 ms forward pass, 0.2-0.5 ms per request", "Yes"],
         ]},
        {"h": "What is not verified",
         "rows": [
             ["Easy and medium are sampled, not proven", "They draw from a distribution, so their behaviour is reported statistically over 2,000 games, not proven exhaustively. Only the deterministic hard level admits a proof."],
             ["No human playtesting", "I have no evidence about how the difficulty levels feel to a real player, only about how often they lose."],
             ["Nothing beyond tic-tac-toe", "Every claim in this project is about one solved game with 4,520 positions."],
         ]},
        {"h": "Privacy, ethics and human oversight",
         "rows": [
             ["Data", "Entirely synthetic game states generated by my own code. No personal, institutional or third-party data is used anywhere in the project."],
             ["Decisions", "The system decides nothing outside a game of tic-tac-toe. It makes no real-world judgement and stores nothing about the player."],
             ["Oversight", "Every model move is shown with its confidence and is labelled as optimal or not, checked against the exact oracle, so the player can see when the model is wrong rather than take its word."],
         ]},
        {"h": "AI use disclosure",
         "tight": True,
         "cols": ["Tool", "Purpose", "What I accepted or changed", "How I verified it"],
         "rows": [
             ["Claude Code (Anthropic)", "Scaffolding the training loop, the model host and the clients; drafting these slides and the weekly forms", "Reviewed and kept the structure; the labelling rule, the acceptance criterion and the scope decisions are mine", "Every number in this project comes from running the code myself on my own hardware; the test suite and the exhaustive check are independent of the generated text"],
             ["No AI at the defense", "Not used", "Not used", "The oral defense and any live modification are done without assistance, as required"],
         ],
         "note": "This log is to be completed by me with the exact dates and prompts before submission, in the format required by the course."},
        {"h": "Defense preparation",
         "compact": True,
         "cols": ["Question I expect", "My answer in one line"],
         "rows": [
             ["Where is the AI, exactly?", "A 21,257-parameter network that maps 27 board features to nine move probabilities; it chooses every move with no search."],
             ["Is minimax running while I play?", "No. It labelled the training data and it scores the analysis view. The playing policy is the network alone."],
             ["Why three temperatures?", "Because the targets are quality-weighted, so flattening the distribution produces graded weakness instead of randomness."],
             ["How do you know hard cannot lose?", "Every possible opponent game against it was walked: 2,250 positions, zero losses, as X and as O."],
             ["Modify it live", "Change the temperature of a level, retrain with a different hidden size, or add a fourth difficulty; each is a one-line change I can run."],
         ]},
        REPORT_TO_CLASS(
            "The system is verified exhaustively, the defects I found are fixed and retested, and the limits of the work are written down.",
            "34 of 34 test cases, zero losing lines over 2,250 positions, the final KPI table and the repository history.",
            "Final report, demonstration video and the individual defense."),
    ],
}

DECKS = [W1, W2, W3, W4, W5, W6]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for d in DECKS:
        name = "AlbinRushiti_Week%d_Presentation.pdf" % d["week"]
        path = to_pdf(d, os.path.join(OUT, name))
        print("  %-46s %2d slides" % (name, len(d["slides"])))
    print("\nwrote %d decks to %s" % (len(DECKS), OUT))
