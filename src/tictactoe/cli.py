"""Tic-Tac-Toe CLI: human vs computer, two-player, or scripted demo."""

import argparse
import random
import sys

from .game import Board, computer_move, play_moves


def _read_move(board, player):
    while True:
        raw = input(f"Player {player}, enter a square (1-9): ").strip()
        if raw.lower() in ("q", "quit"):
            return None
        try:
            position = int(raw) - 1
            board.place(position, player)
            return position
        except (ValueError, IndexError):
            print("  Invalid move — pick a free square numbered 1-9.")


def _announce(board):
    print()
    print(board)
    winner = board.winner()
    if winner:
        print(f"\n{winner} wins!")
        return True
    if board.is_draw():
        print("\nIt's a draw!")
        return True
    return False


def play_human_vs_computer(seed=None):
    rng = random.Random(seed)
    board = Board()
    print("You are X, the computer is O. Squares are numbered:")
    print("1|2|3\n4|5|6\n7|8|9  (or 'q' to quit)\n")
    while True:
        if _read_move(board, "X") is None:
            print("Game abandoned.")
            return
        if _announce(board):
            return
        board.place(computer_move(board, rng), "O")
        print("\nComputer plays:")
        if _announce(board):
            return


def play_two_player():
    board = Board()
    print("Two-player game. X goes first. Squares are numbered:")
    print("1|2|3\n4|5|6\n7|8|9  (or 'q' to quit)\n")
    turn = "X"
    while True:
        if _read_move(board, turn) is None:
            print("Game abandoned.")
            return
        if _announce(board):
            return
        turn = "O" if turn == "X" else "X"


def demo():
    print("Demo 1 — X wins down the diagonal (1, 5, 9):")
    board, result = play_moves(
        [(0, "X"), (1, "O"), (4, "X"), (2, "O"), (8, "X")])
    print(board)
    print(f"Result: {result}\n")

    print("Demo 2 — a draw (a full board with no line):")
    board, result = play_moves([
        (0, "X"), (1, "O"), (2, "X"),
        (4, "O"), (3, "X"), (5, "O"),
        (7, "X"), (6, "O"), (8, "X"),
    ])
    print(board)
    print(f"Result: {result}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="tictactoe", description="Tic-Tac-Toe")
    parser.add_argument("--mode", choices=["computer", "two-player", "demo"],
                        default="computer",
                        help="computer: you (X) vs the computer; "
                             "two-player: two humans; demo: scripted games")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed for the computer's random moves")
    args = parser.parse_args(argv)
    if args.mode == "demo":
        demo()
    elif args.mode == "two-player":
        play_two_player()
    else:
        play_human_vs_computer(seed=args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
