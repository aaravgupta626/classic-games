"""Interactive blackjack advisor CLI.

Two modes:

- ``advisor`` — the original notebook's use case, rebuilt: type in the
  cards you see at a real table and get the basic-strategy move plus the
  Hi-Lo running and true counts after every hand.
- ``simulate`` — non-interactive: play N hands of basic strategy against
  a shuffled shoe and report the outcome distribution.
"""

import argparse
import sys

from .cards import format_hand, hand_value, is_blackjack, parse_cards
from .counting import true_count, update_running_count
from .game import simulate
from .strategy import basic_strategy


def _prompt_cards(prompt):
    while True:
        try:
            return parse_cards(input(prompt))
        except ValueError as exc:
            print(f"  {exc}")


def advisor():
    """Interactive advisor: enter cards as you see them, get the move."""
    print("Blackjack advisor — Hi-Lo counting + basic strategy")
    print("Enter cards as letters: 2-9, t (10), j, q, k, a.  'q' quits.\n")
    try:
        n_players = int(input("Number of players (including you): "))
    except ValueError:
        n_players = 1
    decks = 6
    running_count = 0

    while True:
        hands = []
        for i in range(n_players):
            hand = _prompt_cards(f"Player {i + 1}, enter your two cards: ")
            hands.append(hand)
            running_count = update_running_count(running_count, hand)

        dealer_upcard = _prompt_cards("Dealer's face-up card: ")[0]
        running_count = update_running_count(running_count, [dealer_upcard])

        for i, hand in enumerate(hands):
            while True:
                total = hand_value(hand)
                if total > 21:
                    print(f"Player {i + 1}: {format_hand(hand)} -> BUSTED!")
                    break
                if is_blackjack(hand):
                    print(f"Player {i + 1}: {format_hand(hand)} -> BLACKJACK!")
                    break
                move = basic_strategy(hand, dealer_upcard)
                print(f"Player {i + 1}: {format_hand(hand)} ({total}) "
                      f"vs dealer {dealer_upcard.upper()} -> {move}")
                if move == "Hit":
                    new_card = _prompt_cards("Card drawn: ")
                    hand.extend(new_card)
                    running_count = update_running_count(
                        running_count, new_card)
                elif move == "Double":
                    new_card = _prompt_cards("Card drawn (double down): ")
                    hand.extend(new_card)
                    running_count = update_running_count(
                        running_count, new_card)
                    print(f"Player {i + 1}: {format_hand(hand)} "
                          f"({hand_value(hand)}) — doubled, done.")
                    break
                elif move == "Split":
                    print("Split the pair and play each hand separately; "
                          "enter the cards of each new hand as they come.")
                    new_card = _prompt_cards(
                        "Card drawn on the first split hand: ")
                    hand.extend(new_card)
                    running_count = update_running_count(
                        running_count, new_card)
                else:  # Stand
                    break

        dealer_final = _prompt_cards("Dealer's final hand: ")
        extra = [c for c in dealer_final if c != dealer_upcard]
        running_count = update_running_count(running_count, extra)

        tc = true_count(running_count, decks)
        print(f"\nRunning count: {running_count}, true count: {tc} "
              f"(assuming a {decks}-deck shoe)")
        if tc >= 2:
            print("True count is high — the shoe favours the player. "
                  "Consider raising your bet.")
        if input("\nPress 'q' to quit, anything else to continue: "
                 ).strip().lower() == "q":
            break


def run_simulation(n_hands, seed):
    stats = simulate(n_hands=n_hands, seed=seed)
    h = stats["hands"]
    print(f"\nSimulated {h:,} hands of basic-strategy blackjack "
          f"(6-deck shoe, dealer stands on soft 17, blackjack pays 3:2, "
          f"seed {seed})")
    print(f"  Player wins:      {stats['player_wins']:>7,} "
          f"({100 * stats['player_wins'] / h:5.2f}%)")
    print(f"  Dealer wins:      {stats['dealer_wins']:>7,} "
          f"({100 * stats['dealer_wins'] / h:5.2f}%)")
    print(f"  Pushes:           {stats['pushes']:>7,} "
          f"({100 * stats['pushes'] / h:5.2f}%)")
    print(f"  Player blackjacks: {stats['player_blackjacks']:>6,} "
          f"({100 * stats['player_blackjacks'] / h:5.2f}%)")
    print(f"  Dealer blackjacks: {stats['dealer_blackjacks']:>6,} "
          f"({100 * stats['dealer_blackjacks'] / h:5.2f}%)")
    print(f"  Player busts:     {stats['player_busts']:>7,} "
          f"({100 * stats['player_busts'] / h:5.2f}%)")
    print(f"  Dealer busts:     {stats['dealer_busts']:>7,} "
          f"({100 * stats['dealer_busts'] / h:5.2f}%)")
    print(f"  Doubles:          {stats['doubles']:>7,}")
    print(f"  Flat 1-unit bets: net {stats['flat_net_units']:+,.2f} units "
          f"on {stats['flat_wagered_units']:,.0f} wagered "
          f"({stats['flat_return_pct']:+.2f}% return)")
    print(f"  Hi-Lo bet spread: net {stats['spread_net_units']:+,.2f} units "
          f"on {stats['spread_wagered_units']:,.0f} wagered "
          f"({stats['spread_return_pct']:+.2f}% return)")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="blackjack", description="Blackjack advisor and simulator")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("advisor", help="interactive card-counting advisor")
    sim = sub.add_parser("simulate", help="simulate N hands")
    sim.add_argument("--hands", type=int, default=10_000)
    sim.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    if args.command == "advisor":
        advisor()
    else:
        run_simulation(args.hands, args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
