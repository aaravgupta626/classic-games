"""Generate the bundled sample maze (deterministic, seed 170).

The maze is built in two steps:

1. A *perfect* maze (exactly one route between any two cells) is carved
   with randomized depth-first search on a 13x21 grid.
2. Ten extra interior walls are knocked out to create loops - so the
   maze has more than one route, and DFS (which dives down the first
   corridor it sees) finds a longer path than BFS (which finds the
   shortest). That is the whole point of the demo: on this maze, BFS
   finds a 30-step path while DFS finds a 38-step one.

Re-run this script to regenerate ``src/maze/data/sample_maze.txt``::

    python scripts/generate_sample_maze.py
"""

import random
import sys
from pathlib import Path

SEED = 170
ROWS, COLS = 13, 21
EXTRA_OPENINGS = 10
OUT = (Path(__file__).resolve().parent.parent
       / "src" / "maze" / "data" / "sample_maze.txt")


def generate(seed=SEED, rows=ROWS, cols=COLS,
             extra_openings=EXTRA_OPENINGS):
    rng = random.Random(seed)
    grid = [["#"] * cols for _ in range(rows)]

    def carve(r, c):
        grid[r][c] = " "
        dirs = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        rng.shuffle(dirs)
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 \
                    and grid[nr][nc] == "#":
                grid[r + dr // 2][c + dc // 2] = " "
                carve(nr, nc)

    carve(1, 1)

    openings, tries = 0, 0
    while openings < extra_openings and tries < 500:
        tries += 1
        r = rng.randrange(1, rows - 1)
        c = rng.randrange(1, cols - 1)
        if grid[r][c] == "#" and not (r % 2 == 1 and c % 2 == 1):
            horizontal = grid[r][c - 1] == " " and grid[r][c + 1] == " "
            vertical = grid[r - 1][c] == " " and grid[r + 1][c] == " "
            if horizontal or vertical:
                grid[r][c] = " "
                openings += 1

    grid[1][1] = "A"
    grid[rows - 2][cols - 2] = "B"
    return ["".join(row) for row in grid]


if __name__ == "__main__":
    lines = generate()
    OUT.write_text("\n".join(lines) + "\n")
    print(f"Wrote {OUT} ({ROWS}x{COLS}, seed {SEED})")
    print("\n".join(lines))
