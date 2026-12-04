"""Tests for Tic-Tac-Toe: win detection, draws, computer moves."""

import pytest

from src.tictactoe.game import Board, computer_move, play_moves, win_check


class TestWinCheck:
    def test_all_eight_lines(self):
        lines = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
                 (0, 3, 6), (1, 4, 7), (2, 5, 8),
                 (0, 4, 8), (2, 4, 6)]
        for line in lines:
            board = ["-"] * 9
            for i in line:
                board[i] = "X"
            assert win_check(board) == "X"
            board = ["-"] * 9
            for i in line:
                board[i] = "O"
            assert win_check(board) == "O"

    def test_no_winner(self):
        assert win_check(["-"] * 9) is None
        board = ["X", "O", "X", "O", "X", "O", "O", "X", "-"]
        assert win_check(board) is None


class TestBoard:
    def test_place_and_reject_taken(self):
        board = Board()
        board.place(0, "X")
        assert board.cells[0] == "X"
        with pytest.raises(ValueError):
            board.place(0, "O")

    def test_place_rejects_out_of_range(self):
        with pytest.raises(ValueError):
            Board().place(9, "X")

    def test_draw_detection(self):
        # The classic drawn board: X O X / O X O / O X O... no wait,
        # that has no line. X O X / X O O / O X X is a draw.
        board = Board()
        for pos, mark in [(0, "X"), (1, "O"), (2, "X"),
                          (3, "X"), (4, "O"), (5, "O"),
                          (6, "O"), (7, "X"), (8, "X")]:
            board.place(pos, mark)
        assert board.winner() is None
        assert board.is_draw() is True
        assert board.is_over() is True

    def test_display(self):
        board = Board()
        board.place(0, "X")
        board.place(4, "O")
        assert str(board) == "X|-|-\n-|O|-\n-|-|-"


class TestPlayMoves:
    def test_x_wins_diagonal(self):
        # The saved session's ending: X on 1, 5, 9 - but the original
        # never announced it. Here the win is detected.
        board, result = play_moves(
            [(0, "X"), (1, "O"), (4, "X"), (2, "O"), (8, "X")])
        assert result == "X"
        assert board.winner() == "X"

    def test_o_wins(self):
        board, result = play_moves(
            [(0, "X"), (3, "O"), (1, "X"), (4, "O"), (8, "X"), (5, "O")])
        assert result == "O"

    def test_draw_game(self):
        board, result = play_moves([
            (0, "X"), (1, "O"), (2, "X"),
            (4, "O"), (3, "X"), (5, "O"),
            (7, "X"), (6, "O"), (8, "X"),
        ])
        assert result == "draw"

    def test_illegal_move_rejected(self):
        with pytest.raises(ValueError):
            play_moves([(0, "X"), (0, "O")])


class TestComputerMove:
    def test_picks_free_square(self):
        import random
        board = Board()
        for i in range(8):
            board.place(i, "X" if i % 2 == 0 else "O")
        move = computer_move(board, random.Random(0))
        assert move == 8  # the only free square

    def test_never_picks_taken_square(self):
        import random
        rng = random.Random(123)
        for _ in range(50):
            board = Board()
            for i in range(0, 9, 2):
                board.place(i, "X")
            assert computer_move(board, rng) in board.available()
