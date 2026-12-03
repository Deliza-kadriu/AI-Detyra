"""Run A* on the KU Leuven example or on a benchmark input file."""

import argparse
from heapq import heappop, heappush
from math import inf
from pathlib import Path
import re

EXAMPLE = 4, {(1, 1), (2, 2), (4, 3)}
HEURISTICS = ("remaining", "forward", "matching")


def read_instance(path):
    source = re.sub(r"%[^\n]*", "", path.read_text(encoding="utf-8"))
    numbers = set()
    blocked = set()
    for fact in source.split("."):
        if not fact.strip():
            continue
        size = re.fullmatch(r"\s*num\s*\(\s*(\d+)\s*\)\s*", fact)
        square = re.fullmatch(r"\s*block\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*", fact)
        if size:
            numbers.add(int(size[1]))
        elif square:
            blocked.add((int(square[1]), int(square[2])))
        else:
            raise ValueError(f"Unknown fact: {fact.strip()}")
    n = max(numbers, default=0)
    if n < 1 or len(numbers) != n or 0 in numbers:
        raise ValueError("Expected consecutive num facts starting at 1.")
    if any(not (1 <= row <= n and 1 <= col <= n) for row, col in blocked):
        raise ValueError("Blocked square outside the board.")
    return n, blocked


def legal_columns(n, blocked, row, columns):
    return [
        col for col in range(1, n + 1)
        if (row, col) not in blocked
        and all(col != previous and abs(col - previous) != row - previous_row
                for previous_row, previous in enumerate(columns, start=1))
    ]


def has_cover(domains):
    """Find a matching covering every row by augmenting one row at a time."""
    owner = {}

    def augment(row, visited):
        for col in domains[row]:
            if col in visited:
                continue
            visited.add(col)
            if col not in owner or augment(owner[col], visited):
                owner[col] = row
                return True
        return False

    return all(augment(row, set()) for row in sorted(range(len(domains)),
                                                    key=lambda row: len(domains[row])))


def estimate(n, blocked, columns, heuristic):
    remaining = n - len(columns)
    if heuristic == "remaining":
        return remaining
    domains = [legal_columns(n, blocked, row, columns)
               for row in range(len(columns) + 1, n + 1)]
    if any(not domain for domain in domains):
        return inf
    if heuristic == "matching" and not has_cover(domains):
        return inf
    return remaining


def solve(n, blocked, max_expanded=None, heuristic="remaining"):
    """Place one queen per row. Break equal A* priorities in favor of deeper states."""
    if heuristic not in HEURISTICS:
        raise ValueError(f"Unknown heuristic: {heuristic}")
    root_h = estimate(n, blocked, (), heuristic)
    frontier = [(root_h, 0, ())] if root_h != inf else []
    expanded = 0
    while frontier:
        _, negative_g, columns = heappop(frontier)
        g = -negative_g
        if g == n:
            return "solved", columns, expanded
        if max_expanded is not None and expanded >= max_expanded:
            return "budget reached", (), expanded
        expanded += 1
        row = g + 1
        for col in legal_columns(n, blocked, row, columns):
            child = columns + (col,)
            h = estimate(n, blocked, child, heuristic)
            if h != inf:
                heappush(frontier, (row + h, -row, child))
    return "no solution", (), expanded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path, nargs="?", help="File with num and block facts")
    parser.add_argument("--max-expanded", type=int, help="Maximum number of states to expand")
    parser.add_argument("--heuristic", choices=(*HEURISTICS, "all"), default="all")
    args = parser.parse_args()
    if args.max_expanded is not None and args.max_expanded < 0:
        parser.error("--max-expanded must be nonnegative.")
    try:
        n, blocked = read_instance(args.instance) if args.instance else EXAMPLE
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Board: {n} x {n}")
    for heuristic in HEURISTICS if args.heuristic == "all" else (args.heuristic,):
        status, columns, expanded = solve(n, blocked, args.max_expanded, heuristic)
        print(f"{heuristic}: {status} | Expanded states: {expanded}")
        if columns:
            print(" ".join(f"queen({row},{col})." for row, col in enumerate(columns, start=1)))


if __name__ == "__main__":
    main()
