"""Week 3 - the trained model and a playable prototype."""
from ng import *  # noqa: F401,F403

deck = Deck(3, "Prototype")
A = deck.add

A(cover(3, "It<br>plays", "Functional<br>prototype"), "lemon",
  say("Cover", "Week three: the network is trained and you can play against it.", "5s"))

A(headline("The trained model", [
    ("ink", "Architecture", "27&middot;128<br>&middot;128&middot;9", "Fully connected, ReLU."),
    ("", "Parameters", "=21,257", "Trained in 13.5 s on the host."),
    ("lemon", "Optimal-move accuracy", "=100%", "On all 4,520 positions. A training-set figure by construction."),
]), "", say("Model", "Twenty-seven inputs, two hidden layers of a hundred and twenty-eight, nine outputs. Twenty-one thousand parameters, trained in under fourteen seconds. Its top move is optimal on every position, which on a fully enumerated game is a training-set figure, and I say so.", "15s"))

A(split("Training", "Masked,<br>so it cannot<br>cheat", None,
        bullets([
            "Masked softmax cross-entropy against the week 2 target distributions.",
            "Full-batch Adam, learning rate 0.003, 4,000 epochs, fixed seed.",
            "Occupied cells are removed <b>before</b> the softmax, so an illegal move has probability zero.",
            "No search at play time: the network alone picks the move.",
        ]), "ink", "", 5), "invert",
  say("Training", "Training is a masked softmax cross-entropy: taken cells are removed before the softmax, so the network can never propose an illegal move.", "12s"))

A(split("Architecture", "The client<br>never loads<br>the weights",
        "The model is hosted on a Mac mini and reached over one long-lived SSH pipe.",
        table(["Component", "Runs on", "Job"], [
            ["Browser / terminal", "Laptop", "Board, rules, shows the model's reasoning"],
            ["Local HTTP server", "Laptop", "Forwards each position"],
            ["Model host", "Mac mini M4", "Loads weights once, answers per move"],
            ["Transport", "One SSH process", "One JSON line in, one out"],
        ]), "", "", 5), "",
  say("Architecture", "The game client holds the rules. The model lives on a separate machine, the Mac mini, and the laptop talks to it over one persistent SSH connection, one JSON line per move.", "14s"))

A(figure("Board in,<br>probabilities<br>out", "02_hard_probs.png",
         "The model has replied to the opening move. Each empty cell shows the probability the network gave it.",
         "Every move is logged with confidence, temperature, whether it was optimal, and the round-trip time."), "",
  say("Prototype", "This is the browser client. Every empty cell shows the probability the model assigned to it, and every move is logged with its confidence and whether it was optimal, so the model's mistakes are visible.", "15s"))

A(split("Input validation", "Bad input<br>never reaches<br>the model", None,
        table(["Condition", "Handling", ""], [
            ["Not nine digits of 0/1/2", "Rejected", pill("yes", "pass")],
            ["Unknown difficulty", "Rejected, no move", pill("yes", "pass")],
            ["Board already won", "Rejected", pill("yes", "pass")],
            ["Board full", "Rejected", pill("yes", "pass")],
            ["SSH pipe lost", "Shown as unreachable", pill("yes", "pass")],
        ]), "", "", 5), "invert",
  say("Validation", "Every malformed request is rejected before it reaches the model, and a dropped connection is shown in the interface rather than leaving the game frozen.", "10s"))

A(headline("Where the time goes", [
    ("lemon", "Forward pass", "=0.0099 ms", "The model itself."),
    ("", "Full request on host", "=0.3 ms", "Parse, encode, infer, reply (0.2&ndash;0.5)."),
    ("ink", "SSH round trip", "=~90 ms", "The network dominates by four orders of magnitude."),
]), "", say("Latency", "The model takes a hundredth of a millisecond. The SSH round trip takes ninety. The network cost dominates the model by four orders of magnitude, which is why I keep one connection open instead of one per move.", "12s"))

A(close(3, "A complete game. The network selects every move it makes, with no search at play time.",
        "Live demo &middot; 6 validation passes",
        "train.py, serve.py, play.py and web.py; the protocol transcripts; the screenshot shown.",
        "Measure<br>it", "Week 4: accuracy, difficulty separation, and 2,000 games per matchup against both baselines."),
  "lemon", say("Completed / Evidence / Next", "Completed: a playable game. Evidence: the live demo and the validation cases. Next: measure it properly against both baselines.", "10s"))
