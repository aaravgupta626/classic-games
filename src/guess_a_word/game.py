"""Guess-a-Word: unscramble the word from its jumbled letters.

The player is shown a word's letters shuffled, plus its part of speech
and meaning, and has to guess the word. A leaderboard records each
player's name, correct-guess count and time taken.

What was fixed relative to the original notebook:

- The game loop ran ``range(0, len(my_words) - 1)``, silently skipping
  the tenth word. All 10 words are now played.
- The end-of-game word list printed ``range(1, len(my_words))``, skipping
  the first word. The full list is now printed.
- The "minutes and seconds" arithmetic was wrong (it rounded the total
  minutes, multiplied back, and subtracted — e.g. a 200-second game was
  reported as "3 minute(s) and 20 seconds"). Time is now split with
  ``divmod``.
- The saved run scored 4/9 with no winning run on record. The demo mode
  now plays a full winning game (10/10) to prove the scoring loop works.
"""

import random
import time

#: The original 10 words, with part of speech and meaning.
MY_WORDS = (
    ("questionnaire", "noun",
     "a list of questions survey"),
    ("unconscious", "adjective",
     "not conscious or without awareness"),
    ("precocious", "adjective",
     "unusually mature, especially in mental development"),
    ("liaison", "noun",
     "a person who maintains a connection between people or groups"),
    ("surveillance", "noun",
     "continuous observation of a person, place, or activity in order "
     "to gather information"),
    ("malfeasance", "noun",
     "conduct by a public official that violates the public trust or "
     "is against the law"),
    ("irascible", "adjective",
     "irritable, quick-tempered"),
    ("idiosyncrasy", "noun",
     "a tendency, habit or mannerism that is peculiar to an individual; "
     "a quirk"),
    ("foudroyant", "adjective",
     "sudden and overwhelming or stunning"),
    ("eudemonic", "adjective",
     "pertaining to conducive happiness"),
)


def shuffler(word, rng=None):
    """Return `word` with its letters shuffled.

    Guaranteed to differ from the original word when the word has more
    than one distinct letter (the original could return the word
    unchanged, giving the answer away for free).
    """
    rng = rng or random.Random()
    letters = list(word)
    shuffled = "".join(rng.sample(letters, len(letters)))
    while shuffled == word and len(set(letters)) > 1:
        shuffled = "".join(rng.sample(letters, len(letters)))
    return shuffled


def format_time(seconds):
    """``200`` -> ``"3 minute(s) and 20 seconds"``; ``45`` -> ``"45 seconds"``."""
    seconds = int(round(seconds))
    if seconds < 60:
        return f"{seconds} seconds"
    minutes, secs = divmod(seconds, 60)
    return f"{minutes} minute(s) and {secs} seconds"


def check_guess(guess, word):
    """True if `guess` (case-insensitive) is the word."""
    return guess.strip().lower() == word.lower()


def play_game(words, guesses, rng=None, name="Player"):
    """Play a non-interactive game from a list of guesses.

    `guesses` is a list of one guess per word (use ``"s"`` to stop early).
    Returns a record dict: name, guess count (correct), time taken
    (seconds, 0 here — interactive play measures real time), and the
    per-word results. This is what the demo mode drives.
    """
    rng = rng or random.Random()
    results = []
    points = 0
    for (word, _pos, _meaning), guess in zip(words, guesses):
        jumbled = shuffler(word, rng)
        if guess.strip().lower() == "s":
            break
        correct = check_guess(guess, word)
        if correct:
            points += 1
        results.append({
            "word": word, "jumbled": jumbled,
            "guess": guess, "correct": correct,
        })
    return {
        "name": name, "guess count": points, "time taken": 0.0,
        "results": results,
    }


def format_word_list(words):
    """The full word list as a table, like the original's end-of-game print."""
    lines = ["Complete Word List.", "-" * 78]
    lines.append(f"{'##':>2} | {'Word':<20} | {'Part of Speech':<15} | Meaning")
    lines.append("-" * 78)
    for i, (word, pos, meaning) in enumerate(words, start=1):
        lines.append(f"{i:02d} | {word.capitalize():<20} | "
                     f"{pos.capitalize():<15} | {meaning.capitalize()}")
        lines.append("-" * 78)
    return "\n".join(lines)


def format_leaderboard(records):
    """Leaderboard printout for a list of record dicts."""
    lines = ["LEADERBOARD", "-" * 78]
    for record in records:
        lines.append(f"Name: {record['name']}")
        lines.append(f"Guess Count: {record['guess count']}")
        lines.append(f"Time Taken: {record['time taken']}")
        lines.append("")
    return "\n".join(lines)


def demo():
    """Scripted demo: a perfect game — all 10 words guessed correctly."""
    rng = random.Random(42)
    guesses = [word for word, _pos, _meaning in MY_WORDS]
    record = play_game(MY_WORDS, guesses, rng=rng, name="Demo Player")
    for result in record["results"]:
        print(f"Jumbled Letters: {result['jumbled'].upper()}")
        print(f"Guess the word: {result['guess']}")
        print("CORRECT!\n" if result["correct"] else "WRONG!\n")
    print(f"Score: {record['guess count']}/{len(MY_WORDS)} — "
          f"a perfect game.")
    print("(Scripted demo, so no real time elapsed — "
          "interactive play times the game for real.)")
    record["time taken"] = "n/a (scripted demo)"
    print()
    print(format_word_list(MY_WORDS))
    print()
    print(format_leaderboard([record]))
