"""Solve a 9×9 Killer Sudoku with constraint propagation and backtracking."""

import argparse
from functools import lru_cache
import json
from pathlib import Path

DIGITS = tuple(range(1, 10))
BITS = tuple(1 << (digit - 1) for digit in DIGITS)
ALL = sum(BITS)
ROWS = tuple(tuple(range(row * 9, (row + 1) * 9)) for row in range(9))
COLUMNS = tuple(tuple(range(col, 81, 9)) for col in range(9))
BOXES = tuple(
    tuple((row + dr) * 9 + col + dc for dr in range(3) for dc in range(3))
    for row in (0, 3, 6) for col in (0, 3, 6)
)
UNITS = ROWS + COLUMNS + BOXES
DEFAULT_PUZZLE = Path(__file__).with_name("example.json")


def cell_index(coordinates):
    if (not isinstance(coordinates, list) or len(coordinates) != 2
            or any(type(index) is not int or index not in DIGITS for index in coordinates)):
        raise ValueError("Each cell must be [row, column] with coordinates from 1 to 9.")
    row, col = coordinates
    return (row - 1) * 9 + col - 1


def read_puzzle(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("cages"), list):
        raise ValueError("Expected a JSON object with a cages list.")
    cages = []
    covered = set()
    for cage in data["cages"]:
        if (not isinstance(cage, dict) or type(cage.get("sum")) is not int
                or not isinstance(cage.get("cells"), list) or not 1 <= len(cage["cells"]) <= 9):
            raise ValueError("Each cage needs an integer sum and 1–9 cells.")
        cells = tuple(cell_index(cell) for cell in cage["cells"])
        if len(set(cells)) != len(cells) or covered.intersection(cells):
            raise ValueError("Each cell must belong to exactly one cage.")
        cages.append((cage["sum"], cells))
        covered.update(cells)
    if len(covered) != 81:
        raise ValueError("Cages must cover all 81 cells.")

    givens = data.get("givens", [])
    if not isinstance(givens, list):
        raise ValueError("givens must be a list of [row, column, digit].")
    domains = [ALL] * 81
    for given in givens:
        if (not isinstance(given, list) or len(given) != 3
                or type(given[2]) is not int or given[2] not in DIGITS):
            raise ValueError("Each given must be [row, column, digit] with values from 1 to 9.")
        cell = cell_index(given[:2])
        if domains[cell] != ALL:
            raise ValueError("A cell occurs twice in givens.")
        domains[cell] = BITS[given[2] - 1]
    return cages, domains


def choices(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


@lru_cache(maxsize=32768)
def cage_support(domains, target, used=0):
    """Return the supported digits per cell, or None if the cage is impossible."""
    if not domains:
        return () if target == 0 else None
    available = [bit.bit_length() for bit in choices(ALL & ~used)]
    size = len(domains)
    if len(available) < size or not sum(available[:size]) <= target <= sum(available[-size:]):
        return None

    supported = [0] * size
    for bit in choices(domains[0] & ~used):
        rest = cage_support(domains[1:], target - bit.bit_length(), used | bit)
        if rest is not None:
            supported[0] |= bit
            for index, mask in enumerate(rest, 1):
                supported[index] |= mask
    return tuple(supported) if supported[0] else None


def propagate(domains, cages):
    while True:
        before = domains.copy()
        for unit in UNITS:
            fixed = 0
            for cell in unit:
                mask = domains[cell]
                if mask.bit_count() == 1:
                    if fixed & mask:
                        return False
                    fixed |= mask
            for cell in unit:
                if domains[cell].bit_count() > 1:
                    domains[cell] &= ~fixed
                    if not domains[cell]:
                        return False
            for bit in choices(ALL & ~fixed):
                positions = [cell for cell in unit if domains[cell] & bit]
                if not positions:
                    return False
                if len(positions) == 1:
                    domains[positions[0]] = bit

        for target, cells in cages:
            ordered = sorted(cells, key=lambda cell: domains[cell].bit_count())
            masks = tuple(domains[cell] for cell in ordered)
            support = cage_support(masks, target)
            if support is None:
                return False
            for cell, mask in zip(ordered, support):
                domains[cell] = mask
        if before == domains:
            return True


def solve(cages, domains, limit=1):
    """Return up to limit solutions and the number of explored CSP states."""
    solutions = []
    visited = 0

    def search(state):
        nonlocal visited
        visited += 1
        if not propagate(state, cages):
            return
        undecided = [cell for cell, mask in enumerate(state) if mask.bit_count() > 1]
        if not undecided:
            solutions.append([mask.bit_length() for mask in state])
            return
        cell = min(undecided, key=lambda index: state[index].bit_count())
        for bit in choices(state[cell]):
            branch = state.copy()
            branch[cell] = bit
            search(branch)
            if len(solutions) >= limit:
                break

    if limit < 1:
        raise ValueError("The solution limit must be positive.")
    search(domains.copy())
    return solutions, visited


def verify(solution, cages, domains):
    return (
        len(solution) == 81
        and all(digit in DIGITS and domains[cell] & BITS[digit - 1]
                for cell, digit in enumerate(solution))
        and all({solution[cell] for cell in unit} == set(DIGITS) for unit in UNITS)
        and all(sum(solution[cell] for cell in cells) == target
                and len({solution[cell] for cell in cells}) == len(cells)
                for target, cells in cages)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("puzzle", type=Path, nargs="?", default=DEFAULT_PUZZLE)
    parser.add_argument("--check-unique", action="store_true", help="Search for a second solution")
    args = parser.parse_args()
    try:
        cages, domains = read_puzzle(args.puzzle)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    solutions, visited = solve(cages, domains, limit=2 if args.check_unique else 1)
    if any(not verify(solution, cages, domains) for solution in solutions):
        raise RuntimeError("The returned grid violates a puzzle constraint.")
    if not solutions:
        status = "No solution"
    elif args.check_unique:
        status = "Unique solution" if len(solutions) == 1 else "Multiple solutions"
    else:
        status = "Solved"
    print(f"{status} | CSP states: {visited}")
    if solutions:
        for row in ROWS:
            print(" ".join(str(solutions[0][cell]) for cell in row))


if __name__ == "__main__":
    main()
