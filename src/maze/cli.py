"""Maze CLI: solve a maze file with BFS and/or DFS and render the path."""

import argparse
import os
import sys

from .maze import Maze, solve_bfs, solve_dfs

DEFAULT_MAZE = os.path.join(os.path.dirname(__file__), "data",
                            "sample_maze.txt")


def _report(name, solution):
    if solution is None:
        print(f"{name}: no path found.")
        return
    print(f"{name}: path length {solution.length} steps, "
          f"{solution.explored} cells explored")
    print(f"  actions: {' '.join(solution.actions)}")


def solve_file(path, algos=("bfs", "dfs"), show=True):
    maze = Maze(path)
    print(f"Maze: {path} ({maze.height}x{maze.width}, "
          f"start {maze.start}, goal {maze.goal})\n")
    solutions = {}
    for algo in algos:
        solution = solve_bfs(maze) if algo == "bfs" else solve_dfs(maze)
        solutions[algo] = solution
        _report(algo.upper(), solution)
    if show and solutions.get("bfs") is not None:
        print("\nSolved maze (BFS shortest path marked *):")
        maze.print(solutions["bfs"])
    return solutions


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="maze", description="Solve a text maze with BFS/DFS")
    parser.add_argument("file", nargs="?", default=DEFAULT_MAZE,
                        help="maze file (default: bundled sample maze)")
    parser.add_argument("--algo", choices=["bfs", "dfs", "both"],
                        default="both")
    args = parser.parse_args(argv)
    algos = ("bfs", "dfs") if args.algo == "both" else (args.algo,)
    solve_file(args.file, algos)
    return 0


if __name__ == "__main__":
    sys.exit(main())
