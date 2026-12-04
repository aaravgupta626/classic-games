"""Guess-a-Word: unscramble the word; demo proves a 10/10 winning run."""

from .game import (MY_WORDS, check_guess, demo, format_leaderboard,
                   format_time, format_word_list, play_game, shuffler)

__all__ = [
    "MY_WORDS", "check_guess", "demo", "format_leaderboard", "format_time",
    "format_word_list", "play_game", "shuffler",
]
