#!/usr/bin/env python3
"""Launcher for the classic-games collection.

Usage:
    python run.py blackjack advisor
    python run.py blackjack simulate --hands 10000 --seed 42
    python run.py tictactoe [--mode computer|two-player|demo]
    python run.py hangman [--mode play|demo]
    python run.py guess-a-word [--mode play|demo]
    python run.py maze [FILE] [--algo bfs|dfs|both]
    python run.py bank [--mode play|demo]
    python run.py demo            # scripted demo of every game

Each game is also runnable directly, e.g.:
    python -m src.blackjack.cli simulate --hands 1000
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.bank.cli import main as bank_main
from src.blackjack.cli import main as blackjack_main
from src.guess_a_word.cli import main as guess_main
from src.hangman.cli import main as hangman_main
from src.maze.cli import main as maze_main
from src.tictactoe.cli import main as tictactoe_main


def demo_all():
    """Run every game's scripted demo, one after another."""
    from src.bank.bank import demo as bank_demo
    from src.guess_a_word.game import demo as guess_demo
    from src.hangman.game import demo as hangman_demo
    from src.maze.cli import solve_file, DEFAULT_MAZE
    from src.tictactoe.cli import demo as tictactoe_demo

    print("=" * 70)
    print("BLACKJACK — simulated 10,000 hands")
    print("=" * 70)
    blackjack_main(["simulate", "--hands", "10000", "--seed", "42"])
    print("\n" + "=" * 70)
    print("TIC-TAC-TOE — scripted games")
    print("=" * 70)
    tictactoe_demo()
    print("\n" + "=" * 70)
    print("HANGMAN — scripted games")
    print("=" * 70)
    hangman_demo()
    print("\n" + "=" * 70)
    print("GUESS-A-WORD — perfect game")
    print("=" * 70)
    guess_demo()
    print("\n" + "=" * 70)
    print("MAZE — BFS vs DFS on the sample maze")
    print("=" * 70)
    solve_file(DEFAULT_MAZE, ("bfs", "dfs"))
    print("\n" + "=" * 70)
    print("HORIZON BANK — all three menu paths")
    print("=" * 70)
    bank_demo()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 0
    game, rest = argv[0], argv[1:]
    dispatch = {
        "blackjack": blackjack_main,
        "tictactoe": tictactoe_main,
        "hangman": hangman_main,
        "guess-a-word": guess_main,
        "maze": maze_main,
        "bank": bank_main,
    }
    if game == "demo":
        demo_all()
        return 0
    if game not in dispatch:
        print(f"Unknown game: {game!r}")
        print("Games: " + ", ".join(dispatch) + ", demo")
        return 2
    return dispatch[game](rest)


if __name__ == "__main__":
    sys.exit(main())
