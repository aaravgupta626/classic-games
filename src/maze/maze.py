"""Maze solving: breadth-first and depth-first search.

The original notebook had a working ``Maze`` parser (``A`` start, ``B``
goal, ``#`` walls) and a renderer, but no solver at all - ``solution``
stayed ``None``. This module keeps the parser and adds two solvers:

- :func:`solve_bfs` - breadth-first search. Explores layer by layer, so
  the first path it finds to the goal is the **shortest** one.
- :func:`solve_dfs` - depth-first search. Dives down one corridor as far
  as it goes before backtracking; it finds *a* path, usually not the
  shortest, and on a maze with many dead ends it explores far more cells.

Both return a ``Solution`` with the list of actions (``"up"``/``"down``/
``"left"``/``"right"``), the cells on the path, and how many cells were
explored - so the two strategies can be compared head-to-head on the
same maze.
"""

from collections import deque


class Maze:
    """A text maze: ``A`` start, ``B`` goal, ``#`` wall, `` `` open."""

    def __init__(self, filename):
        with open(filename) as f:
            contents = f.read()

        if contents.count("A") != 1:
            raise ValueError("maze must have exactly one start point")
        if contents.count("B") != 1:
            raise ValueError("maze must have exactly one goal")

        lines = contents.splitlines()
        self.height = len(lines)
        self.width = max(len(line) for line in lines)

        self.walls = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                try:
                    char = lines[i][j]
                except IndexError:
                    char = " "
                if char == "A":
                    self.start = (i, j)
                    row.append(False)
                elif char == "B":
                    self.goal = (i, j)
                    row.append(False)
                elif char == " ":
                    row.append(False)
                else:
                    row.append(True)
            self.walls.append(row)

        self.solution = None

    def neighbors(self, state):
        """Open neighbouring cells as ``(action, cell)`` pairs."""
        row, col = state
        candidates = [
            ("up", (row - 1, col)),
            ("down", (row + 1, col)),
            ("left", (row, col - 1)),
            ("right", (row, col + 1)),
        ]
        return [(action, (r, c)) for action, (r, c) in candidates
                if 0 <= r < self.height and 0 <= c < self.width
                and not self.walls[r][c]]

    def render(self, solution=None):
        """The maze as a string, with the solution path marked ``*``."""
        cells = set(solution.cells) if solution is not None else set()
        out = []
        for i, row in enumerate(self.walls):
            line = []
            for j, is_wall in enumerate(row):
                if is_wall:
                    line.append("#")
                elif (i, j) == self.start:
                    line.append("A")
                elif (i, j) == self.goal:
                    line.append("B")
                elif (i, j) in cells:
                    line.append("*")
                else:
                    line.append(" ")
            out.append("".join(line))
        return "\n".join(out)

    def print(self, solution=None):
        print(self.render(solution))


class Solution:
    """A solved path: the actions, the cells, and the search effort."""

    def __init__(self, actions, cells, explored):
        self.actions = actions  # e.g. ["right", "right", "down", ...]
        self.cells = cells      # cells on the path, start -> goal
        self.explored = explored  # number of cells the search visited

    @property
    def length(self):
        return len(self.actions)

    def __repr__(self):
        return (f"Solution(length={self.length}, "
                f"explored={self.explored})")


def _reconstruct(parents, goal):
    """Walk the parent pointers back from the goal to the start."""
    actions, cells = [], [goal]
    cell = goal
    while parents[cell] is not None:
        action, prev = parents[cell]
        actions.append(action)
        cells.append(prev)
        cell = prev
    actions.reverse()
    cells.reverse()
    return actions, cells


def solve_bfs(maze):
    """Breadth-first search. Returns the shortest path, or None."""
    start, goal = maze.start, maze.goal
    frontier = deque([start])
    parents = {start: None}
    explored = 0
    while frontier:
        state = frontier.popleft()
        explored += 1
        if state == goal:
            actions, cells = _reconstruct(parents, goal)
            return Solution(actions, cells, explored)
        for action, nxt in maze.neighbors(state):
            if nxt not in parents:
                parents[nxt] = (action, state)
                frontier.append(nxt)
    return None


def solve_dfs(maze):
    """Depth-first search. Returns a path (not necessarily shortest)."""
    start, goal = maze.start, maze.goal
    frontier = [start]
    parents = {start: None}
    explored = 0
    while frontier:
        state = frontier.pop()
        explored += 1
        if state == goal:
            actions, cells = _reconstruct(parents, goal)
            return Solution(actions, cells, explored)
        for action, nxt in maze.neighbors(state):
            if nxt not in parents:
                parents[nxt] = (action, state)
                frontier.append(nxt)
    return None
