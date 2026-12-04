"""Guess-a-Word CLI: play interactively or watch a perfect demo game."""

import argparse
import random
import sys
import time

from .game import (MY_WORDS, check_guess, demo, format_leaderboard,
                   format_time, format_word_list, shuffler)


def play():
    rng = random.Random()
    records = []
    print("GUESS A WORD GAME".center(80, "-"))
    print("Enter 's' to stop the game midway.\n")
    name = input("Enter your name: ").strip() or "Player"
    points = 0
    start = time.time()
    for word, pos, meaning in MY_WORDS:
        print(f"Jumbled Letters: {shuffler(word, rng).upper()}")
        print(f"Part of Speech: {pos.upper()}")
        print(f"Meaning: {meaning.upper()}")
        guess = input("\nGuess the word:\n").strip()
        if guess.lower() == "s":
            break
        if check_guess(guess, word):
            print("\nCORRECT!\n")
            points += 1
        else:
            print(f"\nWRONG!\nCorrect word is {word.upper()}\n")
    elapsed = time.time() - start
    print(f"You took {format_time(elapsed)} to guess {points} words "
          f"correctly.")
    records.append({"name": name, "guess count": points,
                    "time taken": round(elapsed, 2)})
    print()
    print(format_word_list(MY_WORDS))
    print()
    print(format_leaderboard(records))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="guess-a-word", description="Guess-a-Word")
    parser.add_argument("--mode", choices=["play", "demo"], default="play")
    args = parser.parse_args(argv)
    if args.mode == "demo":
        demo()
    else:
        play()
    return 0


if __name__ == "__main__":
    sys.exit(main())
