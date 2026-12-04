"""Hangman: letter-level matching, blank-filling display, win/lose states."""

from .game import MAX_LIVES, WORDS, HangmanGame, demo, pick_word

__all__ = ["MAX_LIVES", "WORDS", "HangmanGame", "demo", "pick_word"]
