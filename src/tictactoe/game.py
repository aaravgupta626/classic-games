"""Tic-Tac-Toe: board, win/draw detection and a computer opponent.

What was fixed relative to the original notebook:

- ``win_check()`` lived in a *markdown* cell, so it was never code and was
  never called. It is now :func:`win_check` / :meth:`Board.winner` and is
  checked after every move.
- ``comp()`` picked ``random.randint(0, 9)`` — 9 has no branch, so the
  computer could spin forever — and recorded the square it took as
  ``position + 1``, so the "taken" list disagreed with the board by one.
  The computer now picks uniformly from the free squares.
- The game loop defined local ``board``/``completed`` variables that
  shadowed the globals ``add_choice``/``comp`` wrote to, so the win checks
  in the loop read an always-empty board and could never fire (the saved
  session ends with X holding the diagonal and no winner announced).
- There was no draw condition: a full board just ended the loop silently.
  A draw is now detected and announced.
"""

import random

#: All eight winning lines, as board indices (row-major, 0-8).
WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
)

EMPTY = "-"


def win_check(board):
    """Return ``'X'`` or ``'O'`` if that player has three in a row, else None.

    `board` is a list of 9 cells (``'X'``, ``'O'`` or ``'-'``). This is the
    function that used to live, unreachable, in a markdown cell.
    """
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


class Board:
    """A 3x3 Tic-Tac-Toe board."""

    def __init__(self):
        self.cells = [EMPTY] * 9

    def __str__(self):
        rows = ["|".join(self.cells[i:i + 3]) for i in range(0, 9, 3)]
        return "\n".join(rows)

    def place(self, position, mark):
        """Place `mark` ('X' or 'O') at `position` (0-8).

        Raises ValueError if the square is taken or out of range.
        """
        if not 0 <= position <= 8:
            raise ValueError(f"position {position} is out of range (0-8)")
        if self.cells[position] != EMPTY:
            raise ValueError(f"position {position + 1} is already taken")
        self.cells[position] = mark

    def available(self):
        """Indices of the free squares."""
        return [i for i, cell in enumerate(self.cells) if cell == EMPTY]

    def winner(self):
        """'X' or 'O' if someone has won, else None."""
        return win_check(self.cells)

    def is_draw(self):
        """True when the board is full and nobody has won."""
        return not self.available() and self.winner() is None

    def is_over(self):
        """True when the game has a winner or a draw."""
        return self.winner() is not None or self.is_draw()


def computer_move(board, rng=None):
    """Pick a free square at random and return its index.

    The original ``comp()`` chose ``randint(0, 9)`` and re-rolled while the
    number was taken — but 9 is not a square, and the taken-list was
    off by one, so it could loop forever and mark the wrong square.
    """
    rng = rng or random.Random()
    return rng.choice(board.available())


def play_moves(moves):
    """Play a scripted game: `moves` is a list of (position, mark) pairs.

    Returns ``(board, winner)`` where winner is 'X', 'O', 'draw' or None
    (game unfinished). Raises ValueError on an illegal move.
    """
    board = Board()
    for position, mark in moves:
        board.place(position, mark)
        winner = board.winner()
        if winner:
            return board, winner
        if board.is_draw():
            return board, "draw"
    return board, board.winner() or ("draw" if board.is_draw() else None)
