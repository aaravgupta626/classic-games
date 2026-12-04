"""Playing and simulating blackjack hands.

One hand, played with basic strategy:

- Player and dealer are each dealt two cards; the dealer's upcard is shown.
- Player blackjacks pay 3:2. Dealer blackjack beats everything except a
  player blackjack (push).
- The player follows basic strategy: Hit / Stand / Double (one card, bet
  doubled). Splitting is advised by :func:`strategy.basic_strategy` in the
  interactive advisor, but the simulator plays a pair as its hard/soft
  total instead of splitting — a documented simplification (see README).
- The dealer hits on 16 and stands on all 17s (including soft 17).

The simulator runs many hands from a shuffled shoe and reports the outcome
distribution for two betting schemes on the *same* hands: flat 1-unit bets,
and a Hi-Lo count-based spread (1 unit at true count < +2, 2 at +2, 4 at
+4, 8 at +6+).
"""

from .cards import Shoe, hand_value, is_blackjack, is_bust
from .counting import bet_units, true_count, update_running_count
from .strategy import basic_strategy


def _play_player_hand(shoe, hand, dealer_upcard, running_count):
    """Play one player hand through basic strategy.

    Returns ``(hand, bet_multiplier, running_count)`` where
    ``bet_multiplier`` is 2 if the player doubled, else 1.
    """
    bet_multiplier = 1
    while True:
        total = hand_value(hand)
        if total >= 21:
            break
        move = basic_strategy(hand, dealer_upcard)
        if move == "Hit":
            card = shoe.deal()
            hand.append(card)
            running_count = update_running_count(running_count, [card])
        elif move == "Double":
            card = shoe.deal()
            hand.append(card)
            running_count = update_running_count(running_count, [card])
            bet_multiplier = 2
            break
        else:  # Stand (or Split, played as a stand on the pair total)
            break
    return hand, bet_multiplier, running_count


def _play_dealer_hand(shoe, hand, running_count):
    """Dealer hits on 16, stands on all 17s. Returns updated hand/count."""
    while hand_value(hand) < 17:
        card = shoe.deal()
        hand.append(card)
        running_count = update_running_count(running_count, [card])
    return hand, running_count


def play_hand(shoe, running_count):
    """Play a single hand from `shoe`.

    Returns a dict with the hands, the outcome (``"player"``, ``"dealer"``
    or ``"push"``), the bet multiplier, whether either side had blackjack,
    and the updated running count.
    """
    player = [shoe.deal(), shoe.deal()]
    dealer = [shoe.deal(), shoe.deal()]
    upcard = dealer[0]
    running_count = update_running_count(
        running_count, player + [upcard])

    player_bj = is_blackjack(player)
    dealer_bj = is_blackjack(dealer)

    bet_multiplier = 1
    if not player_bj and not dealer_bj:
        player, bet_multiplier, running_count = _play_player_hand(
            shoe, player, upcard, running_count)
        if not is_bust(player):
            dealer, running_count = _play_dealer_hand(
                shoe, dealer, running_count)
    # The dealer's hole card is now known: count it.
    running_count = update_running_count(running_count, [dealer[1]])

    player_total = hand_value(player)
    dealer_total = hand_value(dealer)

    if player_bj and dealer_bj:
        outcome, blackjack_payout = "push", 0.0
    elif player_bj:
        outcome, blackjack_payout = "player", 1.5
    elif dealer_bj:
        outcome, blackjack_payout = "dealer", 0.0
    elif is_bust(player):
        outcome, blackjack_payout = "dealer", 0.0
    elif is_bust(dealer):
        outcome, blackjack_payout = "player", 0.0
    elif player_total > dealer_total:
        outcome, blackjack_payout = "player", 1.0
    elif dealer_total > player_total:
        outcome, blackjack_payout = "dealer", 0.0
    else:
        outcome, blackjack_payout = "push", 0.0

    return {
        "player_hand": player,
        "dealer_hand": dealer,
        "outcome": outcome,
        "bet_multiplier": bet_multiplier,
        "player_blackjack": player_bj,
        "dealer_blackjack": dealer_bj,
        "blackjack_payout": blackjack_payout,
        "running_count": running_count,
    }


def simulate(n_hands=10_000, decks=6, seed=42):
    """Simulate `n_hands` of basic-strategy blackjack.

    Returns a dict of counts and net results (in units) for flat betting
    and for the Hi-Lo count spread, both measured on the same hands.
    """
    shoe = Shoe(decks=decks, seed=seed)
    running_count = 0
    stats = {
        "hands": 0,
        "player_wins": 0,
        "dealer_wins": 0,
        "pushes": 0,
        "player_blackjacks": 0,
        "dealer_blackjacks": 0,
        "player_busts": 0,
        "dealer_busts": 0,
        "doubles": 0,
        "flat_net_units": 0.0,
        "spread_net_units": 0.0,
        "flat_wagered_units": 0.0,
        "spread_wagered_units": 0.0,
    }

    for _ in range(n_hands):
        if shoe.needs_reshuffle():
            shoe.reshuffle()
            running_count = 0

        tc = true_count(running_count, shoe.decks_remaining())
        flat_bet = 1
        spread_bet = bet_units(tc)

        result = play_hand(shoe, running_count)
        running_count = result["running_count"]
        stats["hands"] += 1

        mult = result["bet_multiplier"]
        if mult == 2:
            stats["doubles"] += 1

        if result["player_blackjack"]:
            stats["player_blackjacks"] += 1
        if result["dealer_blackjack"]:
            stats["dealer_blackjacks"] += 1
        if is_bust(result["player_hand"]):
            stats["player_busts"] += 1
        if is_bust(result["dealer_hand"]):
            stats["dealer_busts"] += 1

        outcome = result["outcome"]
        if outcome == "player":
            stats["player_wins"] += 1
            # Blackjack pays 3:2 on the base bet; other wins pay 1:1 on
            # the total amount staked (doubled hands included).
            if result["player_blackjack"]:
                flat_payoff = 1.5
                spread_payoff = 1.5 * spread_bet
            else:
                flat_payoff = float(mult)
                spread_payoff = float(mult * spread_bet)
            stats["flat_net_units"] += flat_payoff
            stats["spread_net_units"] += spread_payoff
        elif outcome == "dealer":
            stats["dealer_wins"] += 1
            stats["flat_net_units"] -= float(mult)
            stats["spread_net_units"] -= float(mult * spread_bet)
        else:
            stats["pushes"] += 1

        stats["flat_wagered_units"] += float(mult)
        stats["spread_wagered_units"] += float(mult * spread_bet)

    stats["flat_return_pct"] = (
        100.0 * stats["flat_net_units"] / stats["flat_wagered_units"])
    stats["spread_return_pct"] = (
        100.0 * stats["spread_net_units"] / stats["spread_wagered_units"])
    return stats
