"""Week 10 - structural encoding. Evidence: docs/evidence/week10/."""
from ng import *  # noqa: F401,F403

deck = Deck(10, "Structure")
A = deck.add

A(cover(10, "Strategy,<br>not<br>positions", "Structural<br>encoding"), "lemon",
  say("Cover", "Week ten. The network was learning positions. I wanted it to learn strategy.", "6s"))

A(headline("It had to learn every line<br><mark>54 times</mark>", [
    ("", "The input", "3 planes", "Empty, mine, theirs, per cell: 108 numbers on 6&times;6."),
    ("ink", "Fully connected", "No sharing", "Nothing tells it that row 1 and row 5 obey the same rule."),
    ("lemon", "So", "54 lessons", "Every line on the board is learned separately, from too little data."),
]), "", say("Diagnosis", "The input was three one-hot planes into a fully connected network. Nothing tells it that a three-in-a-row on row one means the same as on row five. So it had to learn each of the fifty-four lines separately, from a tiny dataset.", "16s"))

A(split("The new feature", "Per cell:<br>how many<br>lines need<br>me?",
        "For every cell and each side: how many lines through that cell hold <b>j</b> of that side's stones and none of the other's, for j = 1&hellip;k&minus;1.",
        bullets([
            "Scaled by 0.25. 6&times;6 input grows from <b>108 to 324</b> values.",
            "It gives the <b>structure</b>, never the answer: there is no win, block or fork flag.",
            "Computed from the board in Game.encode_feat; the network still decides.",
            "Same idea a human uses: 'this cell sits on two of my open threes'.",
        ]), "ink", "", 5), "invert",
  say("Feature", "The new feature asks, for every cell: how many lines through here have one, two or three of my stones and none of yours. It hands the network the structure of the board, but never the answer. There is no win or fork flag.", "16s"))

A(headline("A controlled change:<br><mark>only</mark> the input", [
    ("", "Labels", "Same", "Not re-labelled. Rebuilt from the stored boards."),
    ("", "Positions", "Same", "Same 36,594 rows, same 450 held out."),
    ("ink", "Re-encode", "=3 s", "bigboard.py reencode --enc feat"),
    ("lemon", "Retrain", "=45 s", "Same network size."),
]), "invert", say("Controlled", "Everything else is held fixed: same labels, same positions, same held-out set, same network size. Re-encoding took three seconds and retraining forty-five. So whatever changes is the encoding.", "12s"))

A(split("6&times;6, changing only the input", "The biggest<br>single win<br>of the project", "160 games per matchup.",
        table(["Measure", "Plain", "Structural"], [
            ["Held-out agreement", "#80.0%", "#89.1%"],
            ["Losses to depth 2", "#69.4%", "#49.4%"],
            ["Wins vs depth 2", "#27.5%", "#41.2%"],
            ["Losses to depth 4", "#65.0%", "#51.9%"],
            ["Losses to depth 1", "#15.0%", "#4.4%"],
            ["vs random", "#100&ndash;0", "#100&ndash;0"],
        ]), "lemon", "", 5), "lemon",
  say("Result", "Changing only the input: held-out agreement goes from eighty to eighty-nine percent, and losses to the depth-two search drop by twenty points, from sixty-nine to forty-nine. That is the largest single gain in the whole project.", "15s"))

A(headline("And the position I beat it from?", [
    ("", "Week 9, plain input", "=20%", "On the blocking cell 27. It played cell 20 and lost."),
    ("lemon", "Week 10, structural", "=90%", "On cell 27. It blocks the fork."),
    ("ink", "Not trained on it", "Fixed by<br>structure", "That exact position was not added to the data."),
]), "", say("The position", "And the position I won from last week: the old model gave the blocking cell twenty percent. The new one gives it ninety, without that position ever being added to the data. That is the transfer between lines working.", "12s"))

A(split("Engineering", "A model<br>carries its<br>own encoding", None,
        bullets([
            "meta_*.json now records <b>\"encoding\"</b>, and serve.py reads it.",
            "A model trained with one encoding and served with the other gets the wrong input size &mdash; now impossible.",
            "The old plain model and dataset are kept, so the comparison can be re-run.",
            "<b>Applied to 6&times;6 only.</b> 3&times;3 to 5&times;5 still use the plain input.",
        ]), "ink", "", 5), "invert",
  say("Engineering", "Each model now carries its encoding in its metadata and the server reads it, so a mismatch cannot happen. The old model is kept so this comparison can be re-run. And I say plainly: so far this is only applied to six-by-six.", "12s"))

A(close(10, "Gave the network the board's line structure, changed nothing else, measured the effect.",
        "80 &rarr; 89.1% &middot; 69.4 &rarr; 49.4%",
        "docs/evidence/week10/feat.log; meta_6x6_k4.json (structural) and meta_6x6_k4.plain.json (old).",
        "Remove the<br>teacher", "Week 11: it still imitates a depth-limited search, so it can at best draw it. Self-play removes the ceiling."),
  "lemon", say("Completed / Evidence / Next", "Completed: the structural encoding, as a controlled change. Evidence: twenty points fewer losses. Next: it is still copying a teacher, and a student that copies perfectly only draws. So next week I remove the teacher.", "12s"))
