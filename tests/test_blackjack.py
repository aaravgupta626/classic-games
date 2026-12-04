"""Tests for the blackjack package: cards, counting, strategy, simulation."""

import pytest

from src.blackjack.cards import (Shoe, format_hand, hand_value, is_blackjack,
                                 is_bust, is_soft, parse_cards)
from src.blackjack.counting import (bet_units, hi_lo_value, true_count,
                                    update_running_count)
from src.blackjack.game import play_hand, simulate
from src.blackjack.strategy import basic_strategy


class TestHandValue:
    def test_plain_total(self):
        assert hand_value(["2", "5"]) == 7
        assert hand_value(["t", "7"]) == 17
        assert hand_value(["k", "q"]) == 20

    def test_ace_as_eleven(self):
        assert hand_value(["a", "9"]) == 20
        assert hand_value(["a", "a", "9"]) == 21  # 11 + 1 + 9

    def test_ace_drops_to_one(self):
        assert hand_value(["a", "9", "5"]) == 15  # 1 + 9 + 5
        assert hand_value(["a", "a", "a", "9"]) == 12  # 1+1+1+9

    def test_bust_stays_over_21(self):
        assert hand_value(["k", "q", "5"]) == 25

    def test_soft_detection(self):
        assert is_soft(["a", "6"]) is True
        assert is_soft(["a", "6", "5"]) is False  # ace forced to 1
        assert is_soft(["k", "7"]) is False

    def test_blackjack(self):
        assert is_blackjack(["a", "k"]) is True
        assert is_blackjack(["a", "9", "a"]) is False  # 21, but 3 cards
        assert is_bust(["k", "q", "5"]) is True
        assert is_bust(["a", "k"]) is False


class TestParseCards:
    def test_uppercase_and_spaces(self):
        assert parse_cards("A2") == ["a", "2"]
        assert parse_cards("a k q ") == ["a", "k", "q"]

    def test_invalid_card(self):
        with pytest.raises(ValueError):
            parse_cards("1")


class TestHiLo:
    def test_values(self):
        assert [hi_lo_value(c) for c in "23456"] == [1] * 5
        assert [hi_lo_value(c) for c in "789"] == [0] * 3
        assert [hi_lo_value(c) for c in "tjqka"] == [-1] * 5

    def test_running_count(self):
        # The saved session from the original notebook: A2 vs dealer 2,
        # hit 5, dealer finishes A K Q -> running count -1.
        count = 0
        count = update_running_count(count, ["a", "2"])   # -1 + 1 = 0
        count = update_running_count(count, ["2"])        # +1
        count = update_running_count(count, ["5"])        # +1
        count = update_running_count(count, ["a", "k", "q"])  # -3
        assert count == -1

    def test_true_count(self):
        assert true_count(-1, 6) == -0.17
        assert true_count(6, 3) == 2.0
        # Decks remaining never drops below 1 (no division blow-up).
        assert true_count(6, 0.25) == 6.0

    def test_bet_spread(self):
        assert bet_units(-1) == 1
        assert bet_units(0) == 1
        assert bet_units(2) == 2
        assert bet_units(4) == 4
        assert bet_units(6) == 8


class TestBasicStrategy:
    def test_hard_totals(self):
        assert basic_strategy(["8", "8"], "6") == "Split"
        assert basic_strategy(["9", "7"], "6") == "Stand"  # hard 16 vs 6
        assert basic_strategy(["9", "7"], "9") == "Hit"    # hard 16 vs 9
        assert basic_strategy(["7", "5"], "4") == "Stand"  # hard 12 vs 4
        assert basic_strategy(["7", "5"], "2") == "Hit"    # hard 12 vs 2
        assert basic_strategy(["6", "5"], "9") == "Double"  # hard 11 vs 9
        assert basic_strategy(["6", "3"], "5") == "Double"  # hard 9 vs 5
        assert basic_strategy(["6", "3"], "2") == "Hit"     # hard 9 vs 2

    def test_soft_totals(self):
        # The original notebook's saved session: A2 vs dealer 2 -> Hit.
        # (The original got this right by accident: a str/int comparison
        # bug. Here it is right because soft 13 is a hit.)
        assert basic_strategy(["a", "2"], "2") == "Hit"
        assert basic_strategy(["a", "7"], "6") == "Double"  # soft 18 vs 6
        assert basic_strategy(["a", "7"], "9") == "Hit"     # soft 18 vs 9
        assert basic_strategy(["a", "8"], "6") == "Stand"   # soft 19 vs 6
        assert basic_strategy(["a", "8"], "9") == "Stand"   # soft 19 vs 9

    def test_pairs(self):
        assert basic_strategy(["a", "a"], "5") == "Split"
        assert basic_strategy(["8", "8"], "a") == "Split"
        assert basic_strategy(["t", "t"], "6") == "Stand"  # never split 10s
        assert basic_strategy(["5", "5"], "6") == "Double"  # hard 10 vs 6

    def test_does_not_mutate_hand(self):
        hand = ["a", "2"]
        basic_strategy(hand, "2")
        assert hand == ["a", "2"]  # the original sorted the hand in place


class TestShoe:
    def test_composition(self):
        shoe = Shoe(decks=1, seed=1)
        assert shoe.remaining() == 52
        assert sorted(shoe.cards) == sorted("23456789tjqka" * 4)

    def test_deal_reduces_count(self):
        shoe = Shoe(decks=6, seed=1)
        shoe.deal()
        assert shoe.remaining() == 6 * 52 - 1

    def test_reshuffle_flag(self):
        shoe = Shoe(decks=1, seed=1)
        for _ in range(40):
            shoe.deal()
        assert shoe.needs_reshuffle() is True  # 12 left <= 25% of 52


class TestSimulation:
    def test_hand_outcome_shape(self):
        shoe = Shoe(decks=6, seed=42)
        result = play_hand(shoe, 0)
        assert result["outcome"] in ("player", "dealer", "push")
        assert result["bet_multiplier"] in (1, 2)

    def test_simulation_deterministic(self):
        a = simulate(n_hands=500, seed=42)
        b = simulate(n_hands=500, seed=42)
        assert a == b

    def test_simulation_counts_add_up(self):
        stats = simulate(n_hands=1000, seed=42)
        assert (stats["player_wins"] + stats["dealer_wins"]
                + stats["pushes"]) == 1000
        # Basic strategy loses less than 1% flat-betting over 1000 hands
        # in this run; the spread should not be dramatically worse.
        assert stats["flat_return_pct"] > -5.0
        assert stats["spread_return_pct"] > -5.0

    def test_blackjack_rate_sane(self):
        stats = simulate(n_hands=10000, seed=42)
        # Player blackjack should occur ~4.7% of hands.
        rate = stats["player_blackjacks"] / stats["hands"]
        assert 0.03 < rate < 0.07
