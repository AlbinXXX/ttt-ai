"""Week 9 - why a human still beats 6x6: coverage, and DAgger round 2.
Evidence: docs/evidence/week09/."""
from ng import *  # noqa: F401,F403

deck = Deck(9, "Coverage")
A = deck.add


def row6(marks):
    """The relevant row of the 6x6 board (cells 24-29) as a 1x6 strip."""
    out = []
    for c in range(24, 30):
        kind = marks.get(c, "")
        cls = {"x": "x", "hot": "hot", "threat": "threat"}.get(kind, "")
        glyph = {"x": "X", "hot": "X", "threat": "·"}.get(kind, "")
        out.append("<div class='%s'>%s</div>" % (cls, glyph))
    return ("<div class='fkgrid' style='grid-template-columns:repeat(6,112px); grid-auto-rows:112px'>%s</div>"
            "<div class='label sm' style='opacity:.6; margin-top:12px'>cells 24 &ndash; 29 &middot; fifth row of six</div>"
            % "".join(out))


A(cover(9, "I beat it.<br>Why?", "Coverage,<br>not rules"), "lemon",
  say("Cover", "Week nine. I could still beat my own six-by-six model in a handful of moves. I wanted to know exactly why.", "6s"))

A(card(1, 12, 1, 2, '<h1 class="title" style="font-size:72px">The exact position I won from</h1>', "ink")
  + card(1, 7, 3, 6,
         '<div class="label sm" style="opacity:.6">Before: X has two in a row, both ends open</div>'
         '<div style="margin-top:22px">%s</div>'
         '<div class="label sm" style="opacity:.6; margin-top:40px">After X plays 27: two open ends, one turn</div>'
         '<div style="margin-top:22px">%s</div>'
         % (row6({25: "x", 26: "x"}), row6({25: "x", 26: "x", 27: "hot", 24: "threat", 28: "threat"})))
  + card(8, 5, 3, 6,
         '<div class="label sm" style="opacity:.75">fork_cells(X) = [27]</div>'
         '<div class="ch" style="margin-top:18px">O must take 27.</div>'
         '<p class="body sm" style="margin-top:18px">The model played <b>20</b>, at 56.9% confidence.</p>'
         '<p class="body sm" style="margin-top:14px">X took 27, then completed 24&ndash;25&ndash;26&ndash;27.</p>',
         "lemon"), "invert",
  say("The position", "Here is the exact loss. X has two in a row with both ends open. Cell twenty-seven is a fork: if X gets it, there are two winning ends and O can only block one. So O must take twenty-seven. The model played twenty, at fifty-seven percent confidence, and lost.", "20s"))

A(split("The obvious explanation", "'It never<br>learned<br>anti-fork'?<br><mark>Wrong.</mark>",
        "My own tactical audit, tests/wincheck.py, on the training distribution:",
        table(["Board", "Anti-fork taken"], [
            ["4&times;4", "#100%"], ["5&times;5", "#100%"], ["6&times;6", "#100%"],
        ]) + '<p class="body sm" style="margin-top:24px">The rule <b>was</b> learned. The position I played was simply <b>off-distribution</b>.</p>',
        "", "", 5), "",
  say("Not the rule", "The obvious story is that it never learned to stop forks. My audit says it takes the anti-fork move a hundred percent of the time on positions like the ones it trained on. So it learned the rule. The position I played just looked like nothing it had seen.", "16s"))

A(headline("The real cause:<br><mark>coverage</mark>", [
    ("ink", "6&times;6 states", "=~1.5&times;10<sup>17</sup>", "Every legal position on the board."),
    ("", "Positions I had", "=~3,700", "Real positions, labelled at 0.3 s each."),
    ("lemon", "Held-out agreement", "=74%", "About one unseen position in four answered wrongly."),
]), "invert", say("Coverage", "The board has around ten to the seventeen positions. I had about three thousand seven hundred real ones. With seventy-four percent held-out agreement, roughly one unseen position in four gets the wrong answer, and a human finds those quickly.", "15s"))

A(split("DAgger, round 2", "Collect the<br>positions it<br>actually<br>reaches", None,
        steps([
            ("Play", "320 games of the <b>improved</b> model against alpha-beta depth 2."),
            ("Collect", "2,388 new distinct positions from those games."),
            ("Label", "At depth 4 &mdash; deeper than the depth-2 opponent can see."),
            ("Merge", "2,550 + 2,388 = 4,938 rows; 36,144 after the 8 symmetries. Held-out 450 untouched."),
        ]), "ink", "", 5), "",
  say("DAgger", "So the fix is data from the right place. I played three hundred and twenty games with the improved model, collected two thousand four hundred new positions from them, labelled them deeper than the opponent searches, and merged them in. The held-out set was not touched.", "18s"))

A(split("6&times;6, before vs after round 2", "Every number<br>moved the<br>right way", "160 games per matchup, sides alternating.",
        table(["Measure", "Round 1", "Round 2"], [
            ["Held-out agreement", "#74.0%", "#80.0%"],
            ["Losses to depth 2", "#75.8%", "#69.4%"],
            ["Wins vs depth 2", "#23.3%", "#27.5%"],
            ["Losses to depth 4", "#69.2%", "#65.0%"],
            ["vs random", "#100&ndash;0", "#100&ndash;0"],
        ]), "lemon", "", 5), "lemon",
  say("Result", "Held-out agreement goes from seventy-four to eighty percent, and losses to the depth-two search fall from seventy-six to sixty-nine. Better. But not close to solved.", "12s"))

A(unverified([("Still loses most games", "69.4% losses to a 2-ply search. More data helped; it did not fix it."),
              ("Opponent-specific", "Positions come from games against depth 2. Partly tuned to that opponent."),
              ("Supersedes, not adds", "Each round re-merges onto the same base, so round N must use more games than N&minus;1."),
              ("The arithmetic is against me", "4,938 positions is 3&times;10<sup>&minus;14</sup> of the board. Collecting harder cannot close that gap.")]), "invert",
  say("Limits", "The limits: it still loses most games, the data is partly tuned to one opponent, and the arithmetic is against me. I will never collect enough of a ten-to-the-seventeen board. Something else has to change.", "14s"))

A(close(9, "Reproduced a human win to one cell, ruled out the obvious cause with my own audit, ran DAgger round 2.",
        "74 &rarr; 80% held out",
        "Losses to depth 2: 75.8 &rarr; 69.4%. docs/evidence/week09/opp.log, opp2.log; tests/wincheck.py.",
        "Change what<br>it sees", "Week 10: stop making it learn each of the 54 lines separately. Give it the line structure."),
  "lemon", say("Completed / Evidence / Next", "Completed: diagnosed my own win and ran another round of data. Evidence: the logs and the audit. Next: change what the network sees, not how much it sees.", "10s"))
