"""Tests for the maze solver: parsing, BFS shortest path, DFS, rendering."""

import os

import pytest

from src.maze.maze import Maze, solve_bfs, solve_dfs

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "src", "maze",
                      "data", "sample_maze.txt")


def _write_maze(tmp_path, text):
    path = tmp_path / "maze.txt"
    path.write_text(text)
    return str(path)


TINY = (
    "#####\n"
    "#A  #\n"
    "# # #\n"
    "#  B#\n"
    "#####\n"
)

UNSOLVABLE = (
    "#####\n"
    "#A#B#\n"
    "#####\n"
)


class TestMazeParsing:
    def test_sample_maze_loads(self):
        maze = Maze(SAMPLE)
        assert maze.height == 13
        assert maze.width == 21
        assert maze.start == (1, 1)
        assert maze.goal == (11, 19)

    def test_tiny_maze(self, tmp_path):
        maze = Maze(_write_maze(tmp_path, TINY))
        assert maze.height == 5
        assert maze.width == 5
        assert maze.start == (1, 1)
        assert maze.goal == (3, 3)
        assert maze.walls[0][0] is True
        assert maze.walls[1][1] is False

    def test_requires_one_start_and_goal(self, tmp_path):
        with pytest.raises(ValueError):
            Maze(_write_maze(tmp_path, "#####\n#B  #\n#####\n"))
        with pytest.raises(ValueError):
            Maze(_write_maze(tmp_path, "#####\n#A A#\n#B  #\n#####\n"))

    def test_neighbors_stay_in_bounds(self, tmp_path):
        maze = Maze(_write_maze(tmp_path, TINY))
        assert maze.neighbors((1, 1)) == [("down", (2, 1)),
                                          ("right", (1, 2))]


class TestSolvers:
    def test_bfs_finds_shortest_path_on_tiny_maze(self, tmp_path):
        maze = Maze(_write_maze(tmp_path, TINY))
        solution = solve_bfs(maze)
        assert solution is not None
        assert solution.length == 4  # right right down down (or equiv.)
        assert solution.cells[0] == maze.start
        assert solution.cells[-1] == maze.goal
        # Every step must be to a neighbouring open cell.
        for a, b in zip(solution.cells, solution.cells[1:]):
            assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1

    def test_unsolvable_returns_none(self, tmp_path):
        maze = Maze(_write_maze(tmp_path, UNSOLVABLE))
        assert solve_bfs(maze) is None
        assert solve_dfs(maze) is None

    def test_sample_maze_bfs_beats_dfs(self):
        maze = Maze(SAMPLE)
        bfs = solve_bfs(maze)
        dfs = solve_dfs(maze)
        assert bfs is not None and dfs is not None
        # BFS finds the shortest path; DFS wanders more on this maze.
        assert bfs.length == 30
        assert dfs.length == 38
        assert bfs.length < dfs.length
        assert bfs.explored < dfs.explored
        assert bfs.cells[-1] == maze.goal
        assert dfs.cells[-1] == maze.goal

    def test_render_marks_path(self, tmp_path):
        maze = Maze(_write_maze(tmp_path, TINY))
        solution = solve_bfs(maze)
        rendered = maze.render(solution)
        assert "*" in rendered
        assert "A" in rendered and "B" in rendered
