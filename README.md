# Classic Games

A collection of small, well-tested Python games and utilities, rebuilt
from a set of 2020–2022 notebook prototypes: a blackjack advisor with
Hi-Lo card counting, Tic-Tac-Toe, Hangman, a Guess-a-Word spelling game,
a BFS/DFS maze solver, and a small banking CLI. Every game is playable
interactively and has a non-interactive demo mode, and the core logic is
covered by tests.

No third-party dependencies — everything runs on the Python standard
library. Python 3.10+.

## Quick start

```bash
python run.py demo            # scripted demo of every game
python run.py blackjack advisor
python run.py blackjack simulate --hands 10000 --seed 42
python run.py tictactoe                    # you (X) vs the computer
python run.py tictactoe --mode two-player
python run.py hangman
python run.py guess-a-word
python run.py maze                         # BFS vs DFS on the sample maze
python run.py bank
```

Each game is also runnable directly, e.g.
`python -m src.blackjack.cli simulate --hands 1000`.

Run the tests with:

```bash
pip install -r requirements.txt   # pytest only
python -m pytest tests/ -q
```

## What's in here

| Game | Module | The interesting bit |
|---|---|---|
| Blackjack | `src/blackjack/` | Hi-Lo counting + full basic strategy, simulator |
| Tic-Tac-Toe | `src/tictactoe/` | Win detection, draw handling, computer opponent |
| Hangman | `src/hangman/` | Letter-level matching, blank-filling display |
| Guess-a-Word | `src/guess_a_word/` | Jumbled-word guessing, scoring, leaderboard |
| Maze solver | `src/maze/` | BFS vs DFS on the same maze |
| Horizon Bank | `src/bank/` | Dict-backed accounts, validated transactions |

## Blackjack — Hi-Lo counting advisor and simulator

Type in the cards you see at a table and get the basic-strategy move,
plus the running and true counts. Cards are single letters:
`2`–`9`, `t` (10), `j`, `q`, `k`, `a`.

```
$ python run.py blackjack advisor
Player 1, enter your two cards: A2
Dealer's face-up card: 2
Player 1: A 2 (13) vs dealer 2 -> Hit
Card drawn: 5
Player 1: A 2 5 (18) vs dealer 2 -> Stand
Running count: -1, true count: -0.17
```

### How Hi-Lo counting works

Every rank gets a point value:

| Cards | Value | Why |
|---|---|---|
| 2, 3, 4, 5, 6 | **+1** | Low cards are gone — good for the player |
| 7, 8, 9 | **0** | Neutral |
| 10, J, Q, K, A | **−1** | High cards are gone — bad for the player |

The **running count** is the sum of the values of all cards seen since
the shuffle. The **true count** divides it by the decks remaining, so a
+6 running count means more in a 1-deck shoe than in a 6-deck shoe:

```
true count = running count / decks remaining
```

A positive true count means the shoe is rich in tens and aces. That
favours the player: blackjacks (which pay 3:2) come more often, and the
dealer's stiff hands bust more often. The usual rule of thumb is to
raise the bet once the true count reaches +2. The simulator uses a
1–2–4–8 spread: 1 unit below +2, 2 units at +2, 4 at +4, 8 at +6 and
above.

### Simulation results

`python run.py blackjack simulate --hands 10000 --seed 42` — 10,000
hands of basic strategy from a 6-deck shoe, dealer stands on soft 17,
blackjack pays 3:2:

| Outcome | Hands | Share |
|---|---|---|
| Player wins | 4,294 | 42.94% |
| Dealer wins | 4,840 | 48.40% |
| Pushes | 866 | 8.66% |
| Player blackjacks | 497 | 4.97% |
| Dealer blackjacks | 483 | 4.83% |
| Player busts | 1,621 | 16.21% |
| Dealer busts | 2,300 | 23.00% |
| Doubles | 1,093 | — |

- Flat 1-unit bets: **−91.50 units on 11,093 wagered (−0.82% return)**
- Hi-Lo bet spread: **−89.00 units on 13,503 wagered (−0.66% return)**

Read honestly: basic strategy alone still loses slowly (the house edge
is about 0.5%), and in this 10,000-hand sample the count spread
narrowed the loss but did not turn it into a win — 10,000 hands is
still a small sample for a game with this much variance, and counting
only flips the edge on average, over the long run. The simulator is a
demonstration of the mechanics, not a way to beat a casino.

Simplification to know about: the advisor advises splits for pairs
(always split aces and 8s), but the simulator plays a pair as its
hard/soft total instead of splitting — splitting would need a second
hand and a second bet, and the added complexity wasn't worth it for a
demo. The simulated edge is therefore very slightly worse than true
basic strategy.

## Tic-Tac-Toe

```bash
python run.py tictactoe                    # you (X) vs the computer
python run.py tictactoe --mode two-player  # two humans
python run.py tictactoe --mode demo        # scripted win + scripted draw
```

The demo plays the exact endgame from the original notebook — X
holding the 1–5–9 diagonal — and this time the win is actually
announced (see "What was fixed" below).

## Hangman

```bash
python run.py hangman
python run.py hangman --mode demo   # a winning game and a losing game
```

15 built-in words with hints, 6 lives. The demo shows both endings:
`python` guessed with one wrong letter (`x`) to win with 5 lives left,
and `ocean` lost after six wrong guesses.

## Guess-a-Word

Unscramble the word from its jumbled letters, using the part of speech
and meaning as clues. Ten words, a running score, and a leaderboard of
player records.

```bash
python run.py guess-a-word
python run.py guess-a-word --mode demo   # a perfect 10/10 game
```

The demo plays all ten words correctly — the winning run the original
notebook never had on record.

## Maze solver — BFS vs DFS

```bash
python run.py maze                        # bundled sample maze
python run.py maze my_maze.txt --algo bfs # your own maze file
```

Maze files are text: `#` walls, `A` start, `B` goal, spaces open.
Both solvers run on the same maze:

| Solver | Path length | Cells explored |
|---|---|---|
| BFS (breadth-first) | **30 steps** | 75 |
| DFS (depth-first) | 38 steps | 109 |

BFS explores layer by layer, so the first path it finds is the
shortest. DFS dives down the first corridor it sees, so on a maze with
loops it wanders — here it explores 45% more cells and returns a path
8 steps longer. The solved maze is rendered with the path marked `*`.

The bundled maze (`src/maze/data/sample_maze.txt`) is a **sample maze
made for this repo**, not the original `maze1.txt` (which was never in
the folder). It was generated by `scripts/generate_sample_maze.py`
(randomized DFS carve + 10 extra openings to create loops, seed 170);
re-run the script to regenerate it.

## Horizon Bank

A small CLI banking app: create an account, check the balance, deposit,
withdraw. Accounts are stored in a dict keyed by a random five-digit
account number.

```bash
python run.py bank
python run.py bank --mode demo   # all three paths, scripted
```

The demo (fictional data) creates an account with 5,000, checks the
balance, deposits 2,000 (→ 7,000), withdraws 1,500 (→ 5,500), then
tries to withdraw 10,000 and is refused for insufficient funds.

## What was fixed (per game)

- **Blackjack (006):** extracted from a single notebook cell into
  `cards` / `counting` / `strategy` / `game` / `cli` modules. The
  original strategy table compared the dealer's upcard (a string)
  against a list of integers, so it always took the wrong branch, and
  it had no soft-hand or pair handling at all. Both are now proper
  tables; the original's saved session (A2 vs 2 → Hit → 5 → Stand,
  running count −1, true count −0.17) reproduces exactly. Added the
  simulator and 26 tests.
- **Tic-Tac-Toe (215):** `win_check()` lived in a *markdown* cell —
  never code, never called. It is now real code, checked after every
  move. `comp()` picked `randint(0, 9)` (9 is not a square — it could
  spin forever) and recorded the square it took off by one. The game
  loop also shadowed the board with locals, so its win checks read an
  always-empty board — the saved session ends with X holding the
  diagonal and no winner announced. All fixed; draw detection added.
- **Hangman (137):** the original tested each guessed letter against a
  *list of words*, so a correct letter could never fill a blank. Guesses
  are now matched letter-by-letter, every occurrence is revealed, and
  the game has real win/lose states with a blank-filling display.
- **Guess-a-Word (190):** the loop skipped the tenth word and the
  end-of-game table skipped the first; both now cover all ten. The
  minutes/seconds arithmetic was wrong (it rounded, multiplied back
  and subtracted); time is now split with `divmod`. Added a demo mode
  that plays a perfect 10/10 game.
- **Maze (042):** the parser existed but there was no solver — the
  solution stayed `None`. Added BFS and DFS solvers with explored-cell
  counts, a renderer, and a bundled sample maze (see above).
- **Horizon Bank (219):** only the account-creation path was ever
  exercised. The demo now runs all three paths plus the
  insufficient-funds case. Inputs are validated (the original crashed
  on non-numeric input, and a negative withdrawal would have
  *increased* the balance); the menu now loops until the user exits
  instead of quitting after one action.

## Verification

Run on 2026-12-04 in the shared venv (`python -m pytest tests/ -q`):

```
69 passed
```

- 23 blackjack tests (hand values incl. aces, Hi-Lo counts, true count,
  strategy table incl. the original's saved session, shoe composition,
  simulation determinism and outcome sanity)
- 12 Tic-Tac-Toe tests (all eight win lines for X and O, draw, illegal
  moves, computer move)
- 8 Hangman tests (letter filling incl. repeated letters, win/loss,
  repeat guesses, validation)
- 9 Guess-a-Word tests (shuffler is a permutation, 10/10 winning run,
  time formatting)
- 8 maze tests (parsing, BFS shortest path, unsolvable maze, BFS 30 vs
  DFS 38 on the sample maze)
- 9 bank tests (create/deposit/withdraw/balance, insufficient funds,
  negative amounts, full three-path session)

Also verified by hand: the blackjack advisor reproduces the original
notebook's saved session exactly (A2 vs 2 → Hit → 5 → Stand, running
count −1, true count −0.17), and `python run.py demo` runs all six
demos end to end with exit code 0.

## What remains unverified

- The blackjack simulation's 10,000-hand numbers are one seeded run;
  a different seed gives a different (nearby) result. Nothing here was
  checked against a casino or a reference implementation.
- Interactive play (advisor, Tic-Tac-Toe, Hangman, Guess-a-Word, bank
  menu) was exercised through scripted/piped input and the demo modes,
  not through a live terminal session.

## License

MIT — see [LICENSE](LICENSE).
