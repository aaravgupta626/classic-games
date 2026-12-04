"""Tests for Guess-a-Word: shuffler, scoring, time formatting, demo."""

import random

from src.guess_a_word.game import (MY_WORDS, check_guess, format_time,
                                   format_word_list, play_game, shuffler)


class TestShuffler:
    def test_is_a_permutation(self):
        rng = random.Random(0)
        for word, _pos, _meaning in MY_WORDS:
            jumbled = shuffler(word, rng)
            assert sorted(jumbled) == sorted(word)
            assert len(jumbled) == len(word)

    def test_never_returns_the_word_unchanged(self):
        rng = random.Random(1)
        for word, _pos, _meaning in MY_WORDS:
            assert shuffler(word, rng) != word


class TestCheckGuess:
    def test_case_insensitive(self):
        assert check_guess("Liaison", "liaison") is True
        assert check_guess("LIAISON", "liaison") is True
        assert check_guess("wrong", "liaison") is False


class TestFormatTime:
    def test_seconds_only(self):
        assert format_time(45) == "45 seconds"
        assert format_time(3.0) == "3 seconds"

    def test_minutes_and_seconds(self):
        # The original's arithmetic reported 200s as "3 minute(s) and
        # 20 seconds" by luck of its rounding; divmod gets it right
        # for every value, e.g. 200 -> 3m 20s, 61 -> 1m 1s.
        assert format_time(200) == "3 minute(s) and 20 seconds"
        assert format_time(61) == "1 minute(s) and 1 seconds"
        assert format_time(60) == "1 minute(s) and 0 seconds"


class TestPlayGame:
    def test_perfect_game_scores_ten(self):
        # The winning run the original notebook never saved.
        rng = random.Random(42)
        guesses = [w for w, _p, _m in MY_WORDS]
        record = play_game(MY_WORDS, guesses, rng=rng)
        assert record["guess count"] == 10
        assert all(r["correct"] for r in record["results"])
        assert len(record["results"]) == 10  # all ten words, not nine

    def test_all_wrong_scores_zero(self):
        rng = random.Random(42)
        record = play_game(MY_WORDS, ["nope"] * 10, rng=rng)
        assert record["guess count"] == 0

    def test_stop_early(self):
        rng = random.Random(42)
        record = play_game(MY_WORDS, ["questionnaire", "s"], rng=rng)
        assert len(record["results"]) == 1
        assert record["guess count"] == 1

    def test_word_list_covers_all_words(self):
        table = format_word_list(MY_WORDS)
        # The original printed words 2-10 only; all ten must appear.
        for word, _pos, _meaning in MY_WORDS:
            assert word.capitalize() in table
        assert "01 |" in table and "10 |" in table
