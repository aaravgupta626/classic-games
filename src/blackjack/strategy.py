"""Basic strategy for blackjack (multi-deck, dealer stands on soft 17).

Returns one of ``"Hit"``, ``"Stand"``, ``"Double"`` or ``"Split"``.

This replaces the original notebook's hard-totals-only table, which had two
problems:

1. It compared the dealer's upcard (a string like ``'2'``) against a list
   of integers, so the comparison was always False and the wrong branch was
   taken - e.g. a hard 13 vs a dealer 2 was played as "Hit" instead of
   "Stand" (in the saved session this accidentally gave the right answer
   for a *soft* 13, which really is a hit).
2. It had no soft-hand or pair handling at all, so an ace was always
   treated as part of a hard total.

The tables below are the standard multi-deck basic-strategy chart
(dealer stands on soft 17, double after split allowed, no surrender).
"""

from .cards import PIP_VALUES, hand_value, is_soft

# Dealer upcard value: 2-9 as-is, ten-value cards as 10, ace as 11.
UPCARD_VALUES = {**{str(n): n for n in range(2, 10)}, "t": 10, "j": 10,
                 "q": 10, "k": 10, "a": 11}


def _upcard_value(dealer_card):
    return UPCARD_VALUES[dealer_card]


def _hard_strategy(total, dealer_value):
    if total <= 8:
        return "Hit"
    if total == 9:
        return "Double" if dealer_value in (3, 4, 5, 6) else "Hit"
    if total == 10:
        return "Double" if dealer_value <= 9 else "Hit"
    if total == 11:
        return "Double" if dealer_value <= 10 else "Hit"
    if total == 12:
        return "Stand" if dealer_value in (4, 5, 6) else "Hit"
    if 13 <= total <= 16:
        return "Stand" if dealer_value <= 6 else "Hit"
    return "Stand"


def _soft_strategy(total, dealer_value):
    # total here is the soft total, e.g. A+6 = 17.
    if total in (13, 14):  # A+2, A+3
        return "Double" if dealer_value in (5, 6) else "Hit"
    if total in (15, 16):  # A+4, A+5
        return "Double" if dealer_value in (4, 5, 6) else "Hit"
    if total == 17:  # A+6
        return "Double" if dealer_value in (3, 4, 5, 6) else "Hit"
    if total == 18:  # A+7
        if dealer_value in (3, 4, 5, 6):
            return "Double"
        if dealer_value in (2, 7, 8):
            return "Stand"
        return "Hit"
    return "Stand"  # A+8 and above


#: Pairs worth splitting, keyed by rank, with the dealer upcards to split
#: against. Aces and 8s are always split; 10s and 5s never are.
_SPLIT_VS = {
    "a": {2, 3, 4, 5, 6, 7, 8, 9, 10, 11},
    "8": {2, 3, 4, 5, 6, 7, 8, 9, 10, 11},
    "9": {2, 3, 4, 5, 6, 8, 9},
    "7": {2, 3, 4, 5, 6, 7},
    "6": {2, 3, 4, 5, 6},
    "4": {5, 6},
    "3": {2, 3, 4, 5, 6, 7},
    "2": {2, 3, 4, 5, 6, 7},
}


def basic_strategy(player_hand, dealer_card):
    """Best move for `player_hand` against the dealer's upcard.

    `player_hand` is a list of rank characters, `dealer_card` a single rank
    character. Returns "Hit", "Stand", "Double" or "Split".
    """
    dealer_value = _upcard_value(dealer_card)
    total = hand_value(player_hand)

    if len(player_hand) == 2 and player_hand[0] == player_hand[1]:
        if dealer_value in _SPLIT_VS.get(player_hand[0], set()):
            return "Split"

    if is_soft(player_hand) and total != 21:
        return _soft_strategy(total, dealer_value)
    return _hard_strategy(total, dealer_value)


def strategy_for_total(total, dealer_card, soft=False):
    """Basic strategy for a bare total (convenience wrapper for tests)."""
    dealer_value = _upcard_value(dealer_card)
    if soft:
        return _soft_strategy(total, dealer_value)
    return _hard_strategy(total, dealer_value)
