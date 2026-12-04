"""Hangman CLI: play interactively or watch a scripted demo."""

import argparse
import sys

from .game import HangmanGame, demo, pick_word


def play(word=None, hint=None, seed=None):
    if word is None:
        import random
        word, hint = pick_word(random.Random(seed))
    game = HangmanGame(word, hint)
    print("H A N G M A N")
    if hint:
        print(f"Hint: {hint}")
    print(f"You have {game.lives} lives. Guess one letter at a time.\n")
    while not game.over:
        print(game.status())
        letter = input("Enter a letter: ").strip()
        try:
            result = game.guess(letter)
        except ValueError as exc:
            print(f"  {exc}")
            continue
        if result == "repeat":
            print(f"  You already guessed {letter!r}.")
        elif result == "correct":
            print(f"  Good guess! {letter!r} is in the word.")
        else:
            print(f"  Nope — {letter!r} is not in the word.")
    print()
    print(game.status())
    if game.won:
        print(f"\nYOU WIN! The word was {game.word!r}.")
    else:
        print(f"\nOut of lives — the word was {game.word!r}.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="hangman", description="Hangman")
    parser.add_argument("--mode", choices=["play", "demo"], default="play")
    parser.add_argument("--word", help="secret word (default: random)")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed for the random word pick")
    args = parser.parse_args(argv)
    if args.mode == "demo":
        demo()
    else:
        play(word=args.word, seed=args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
