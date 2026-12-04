"""Hangman: guess the word one letter at a time.

What was fixed relative to the original notebook:

- The original split the secret phrase into a *list of words* and tested
  each guess with ``if current in word`` - a guessed letter was compared
  against whole words (``'s' in ['spy', 'kids']`` is False), so a correct
  letter could never fill a blank, and nothing was ever revealed. Guesses
  are now matched letter-by-letter against the word, and every occurrence
  of a correct letter is revealed at once.
- There was no win/lose state at all - the loop just ran 7 times and
  stopped. The game now ends on a win (all letters revealed) or a loss
  (lives run out), and shows the blanks, the wrong letters and the lives
  left after every guess.
- The word list is built in, so the game no longer depends on a single
  hardcoded phrase.
"""

import random

#: Words to guess, with a hint shown to the player.
WORDS = [
    ("python", "a programming language"),
    ("guitar", "a musical instrument with strings"),
    ("planet", "Earth is one"),
    ("bridge", "it spans a river"),
    ("garden", "where flowers grow"),
    ("rocket", "it launches into space"),
    ("puzzle", "a game that makes you think"),
    ("banana", "a yellow fruit"),
    ("castle", "a king lives here"),
    ("ocean", "a very large body of water"),
    ("bicycle", "two wheels and pedals"),
    ("library", "a quiet place full of books"),
    ("volcano", "a mountain that can erupt"),
    ("penguin", "a flightless bird that swims"),
    ("rainbow", "colours in the sky after rain"),
]

MAX_LIVES = 6


class HangmanGame:
    """One game of Hangman."""

    def __init__(self, word, hint="", lives=MAX_LIVES):
        self.word = word.lower()
        self.hint = hint
        self.lives = lives
        self.guessed = set()       # all letters guessed so far
        self.wrong = []            # wrong letters, in guess order

    @property
    def display(self):
        """The word with unguessed letters as blanks, e.g. ``p _ t _ o n``."""
        return " ".join(c if c in self.guessed else "_" for c in self.word)

    @property
    def won(self):
        return all(c in self.guessed for c in self.word)

    @property
    def lost(self):
        return self.lives <= 0 and not self.won

    @property
    def over(self):
        return self.won or self.lost

    def guess(self, letter):
        """Guess one letter.

        Returns ``"correct"``, ``"wrong"`` or ``"repeat"`` (already
        guessed - no life lost). Raises ValueError for non-letters.
        """
        letter = letter.lower().strip()
        if len(letter) != 1 or not letter.isalpha():
            raise ValueError("guess a single letter (a-z)")
        if letter in self.guessed:
            return "repeat"
        self.guessed.add(letter)
        if letter in self.word:
            return "correct"
        self.wrong.append(letter)
        self.lives -= 1
        return "wrong"

    def status(self):
        """One-line status: blanks, wrong letters and lives left."""
        wrong = ", ".join(self.wrong) if self.wrong else "none yet"
        return (f"{self.display}   |   wrong letters: {wrong}   |   "
                f"lives left: {self.lives}")


def pick_word(rng=None):
    """Pick a random (word, hint) pair from the built-in list."""
    rng = rng or random.Random()
    return rng.choice(WORDS)


def demo():
    """Scripted demo: a winning game and a losing game, no input needed."""
    game = HangmanGame("python", "a programming language")
    print(f"Demo 1 - winning game. Hint: {game.hint}")
    print(game.status())
    for letter in ["p", "x", "y", "t", "h", "o", "n"]:
        result = game.guess(letter)
        print(f"  guess {letter!r}: {result} -> {game.status()}")
    print(f"Result: {'YOU WIN!' if game.won else 'you lose'} "
          f"(word was {game.word!r})\n")

    game = HangmanGame("ocean", "a very large body of water")
    print(f"Demo 2 - losing game. Hint: {game.hint}")
    print(game.status())
    for letter in ["x", "z", "q", "j", "k", "w"]:
        result = game.guess(letter)
        print(f"  guess {letter!r}: {result} -> {game.status()}")
    print(f"Result: {'YOU WIN!' if game.won else 'you lose'} "
          f"(word was {game.word!r})")
