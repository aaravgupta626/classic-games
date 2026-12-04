"""Tests for Hangman: letter-level matching, win/lose, repeats."""

import pytest

from src.hangman.game import HangmanGame


class TestHangman:
    def test_correct_letter_fills_all_blanks(self):
        # The original bug: a letter was tested against a list of words,
        # so it never filled anything. 'a' occurs twice in 'banana'.
        game = HangmanGame("banana")
        assert game.guess("a") == "correct"
        assert game.display == "_ a _ a _ a"

    def test_wrong_letter_costs_a_life(self):
        game = HangmanGame("python")
        assert game.guess("z") == "wrong"
        assert game.lives == 5
        assert game.display == "_ _ _ _ _ _"

    def test_repeat_guess_is_free(self):
        game = HangmanGame("python")
        game.guess("z")
        assert game.guess("z") == "repeat"
        assert game.lives == 5  # no extra life lost

    def test_win(self):
        game = HangmanGame("cat")
        for letter in "cat":
            game.guess(letter)
        assert game.won is True
        assert game.over is True
        assert game.display == "c a t"

    def test_loss_after_six_wrong(self):
        game = HangmanGame("cat")
        for letter in "zxqwjk":
            game.guess(letter)
        assert game.lives == 0
        assert game.lost is True
        assert game.over is True

    def test_invalid_guess(self):
        game = HangmanGame("cat")
        with pytest.raises(ValueError):
            game.guess("ab")
        with pytest.raises(ValueError):
            game.guess("1")

    def test_case_insensitive(self):
        game = HangmanGame("cat")
        assert game.guess("C") == "correct"
        assert game.display == "c _ _"

    def test_status_shows_wrong_letters(self):
        game = HangmanGame("cat")
        game.guess("z")
        assert "z" in game.status()
        assert "lives left: 5" in game.status()
