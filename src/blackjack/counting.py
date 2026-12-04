"""Hi-Lo card counting.

The Hi-Lo system assigns a point value to every card rank:

    +1  2, 3, 4, 5, 6   (low cards: good for the player when gone)
     0  7, 8, 9         (neutral)
    -1  10, J, Q, K, A (high cards: good for the player when plentiful)

The **running count** is the sum of the values of all cards seen since the
shuffle. The **true count** normalises it by the number of decks left in
the shoe:

    true count = running count / decks remaining

A positive true count means the shoe is rich in tens and aces, which favours
the player (more blackjacks, and the dealer's stiff hands bust more often).
A common rule of thumb is to raise the bet when the true count is +2 or
higher. See the README for the full explanation.
"""

#: Hi-Lo value of each rank character.
HI_LO_VALUES = {
    "2": 1, "3": 1, "4": 1, "5": 1, "6": 1,
    "7": 0, "8": 0, "9": 0,
    "t": -1, "j": -1, "q": -1, "k": -1, "a": -1,
}


def hi_lo_value(card):
    """Hi-Lo value (+1 / 0 / -1) of a single card."""
    return HI_LO_VALUES[card]


def update_running_count(running_count, cards):
    """Add the Hi-Lo values of `cards` to a running count."""
    return running_count + sum(HI_LO_VALUES[c] for c in cards)


def true_count(running_count, decks_remaining):
    """Running count divided by decks remaining, rounded to 2 decimals.

    Decks remaining is clamped to at least 1 so the count never explodes
    as the shoe runs out (the original notebook did the same).
    """
    return round(running_count / max(decks_remaining, 1), 2)


def bet_units(true_count_value, base=1):
    """Suggested bet size (in units) for a true count.

    Flat at 1 unit for neutral/negative counts, ramping up as the count
    rises: 2 units at +2, 4 units at +4, 8 units at +6 and above. This is
    the spread used by the simulator; it is a betting guideline, not a
    guarantee - the house edge is only overturned on average, and the
    variance is large.
    """
    if true_count_value >= 6:
        return base * 8
    if true_count_value >= 4:
        return base * 4
    if true_count_value >= 2:
        return base * 2
    return base
