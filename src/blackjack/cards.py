"""Cards, shoes and hand valuation for blackjack.

Cards are represented by a single lowercase character, the same convention
used in the original notebook:

    '2'..'9'  - pip cards
    't'       - ten
    'j', 'q', 'k' - face cards (worth 10)
    'a'       - ace (worth 11, or 1 if 11 would bust the hand)
"""

import random

RANKS = "23456789tjqka"

#: Display label for each rank character.
RANK_LABELS = {
    "2": "2", "3": "3", "4": "4", "5": "5", "6": "6", "7": "7",
    "8": "8", "9": "9", "t": "10", "j": "J", "q": "Q", "k": "K", "a": "A",
}

#: Hard pip value of each rank (ace counted as 11 here; see hand_value).
PIP_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9,
    "t": 10, "j": 10, "q": 10, "k": 10, "a": 11,
}


def parse_cards(text):
    """Parse a string of card characters (e.g. ``"A2"`` or ``"akq"``).

    Whitespace is ignored, letters are lower-cased. Raises ValueError on
    any character that is not a rank.
    """
    cards = [c for c in text.lower() if not c.isspace()]
    for card in cards:
        if card not in RANKS:
            raise ValueError(f"not a card: {card!r} (use 2-9, t, j, q, k, a)")
    return cards


def format_hand(hand):
    """Human-readable hand, e.g. ``['a', '2']`` -> ``"A 2"``."""
    return " ".join(RANK_LABELS[c] for c in hand)


def hand_value(hand):
    """Best blackjack total for a hand.

    Aces count as 11 unless that busts the hand, in which case they count
    as 1 one at a time. Returns a value over 21 for a bust.
    """
    total = 0
    aces = 0
    for card in hand:
        if card == "a":
            aces += 1
            total += 11
        else:
            total += PIP_VALUES[card]
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


def is_soft(hand):
    """True if the hand's best total uses an ace as 11."""
    total = 0
    aces = 0
    for card in hand:
        if card == "a":
            aces += 1
            total += 11
        else:
            total += PIP_VALUES[card]
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return aces > 0 and total <= 21


def is_blackjack(hand):
    """True for a two-card 21 (ace + ten-value card)."""
    return len(hand) == 2 and hand_value(hand) == 21


def is_bust(hand):
    """True if the hand's best total is over 21."""
    return hand_value(hand) > 21


class Shoe:
    """A multi-deck shoe of cards, shuffled, with a cut card.

    Cards are dealt from the front of the list. When fewer than
    ``cut_fraction`` of the shoe remains, :meth:`needs_reshuffle` is True
    and the shoe should be replaced before the next hand.
    """

    def __init__(self, decks=6, seed=None, cut_fraction=0.25):
        self.decks = decks
        self.cut_fraction = cut_fraction
        self.rng = random.Random(seed)
        self._fresh_shoe()

    def _fresh_shoe(self):
        self.cards = list(RANKS) * 4 * self.decks
        self.rng.shuffle(self.cards)
        self._cut_card_at = int(len(self.cards) * self.cut_fraction)

    def deal(self):
        """Deal one card from the shoe."""
        if not self.cards:
            raise IndexError("shoe is empty")
        return self.cards.pop(0)

    def remaining(self):
        """Number of cards left in the shoe."""
        return len(self.cards)

    def decks_remaining(self):
        """Decks remaining, as a float (used for the true count)."""
        return self.remaining() / 52.0

    def needs_reshuffle(self):
        """True once the shoe has passed the cut card."""
        return self.remaining() <= self._cut_card_at

    def reshuffle(self):
        """Replace the shoe with a freshly shuffled one."""
        self._fresh_shoe()
