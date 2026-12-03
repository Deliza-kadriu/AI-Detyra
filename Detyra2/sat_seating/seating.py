"""Encode the 100-guest seating problem as DIMACS CNF and optionally solve it."""

import argparse
from itertools import combinations
import json
from pathlib import Path

TABLES = 10
CAPACITY = 10
GUESTS = TABLES * CAPACITY
DEFAULT_INSTANCE = Path(__file__).with_name("example.json")


def seat(guest, table):
    """DIMACS ID for guest M1–M100 and table 1–10."""
    return (guest - 1) * TABLES + table


class Formula:
    def __init__(self):
        self.variables = GUESTS * TABLES + 1
        self.true = self.variables
        self.clauses = [(self.true,)]

    def at_most(self, literals, limit):
        """Sequential threshold counter with q[i,j] iff the prefix has >= j."""
        if len(literals) <= limit:
            return
        previous = [self.true] + [-self.true] * (limit + 1)
        for literal in literals:
            current = [self.true]
            for threshold in range(1, limit + 2):
                self.variables += 1
                result = self.variables
                # result <=> already OR (literal AND one_fewer)
                already, one_fewer = previous[threshold], previous[threshold - 1]
                self.clauses.extend((
                    (-already, result),
                    (-literal, -one_fewer, result),
                    (-result, already, literal),
                    (-result, already, one_fewer),
                ))
                current.append(result)
            previous = current
        self.clauses.append((-previous[-1],))

    def write_dimacs(self, path):
        with path.open("w", encoding="ascii") as output:
            output.write("c x(guest,table) = 10*(guest-1)+table\n")
            output.write(f"p cnf {self.variables} {len(self.clauses)}\n")
            for clause in self.clauses:
                output.write(" ".join(map(str, clause)) + " 0\n")


def read_instance(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    genders = data.get("genders")
    if not isinstance(genders, str) or len(genders) != GUESTS or set(genders) - {"F", "M"}:
        raise ValueError("genders must be a 100-character string of F and M in guest order.")
    pair_lists = []
    for name in ("apart", "together"):
        pairs = data.get(name, [])
        if not isinstance(pairs, list) or any(
            not isinstance(pair, list) or len(pair) != 2
            or any(type(guest) is not int or not 1 <= guest <= GUESTS for guest in pair)
            for pair in pairs
        ):
            raise ValueError(f"{name} must be a list of pairs of guest IDs from 1 to 100.")
        pair_lists.append(pairs)
    return genders, *pair_lists


def encode(genders, apart, together):
    formula = Formula()
    for guest in range(1, GUESTS + 1):
        choices = [seat(guest, table) for table in range(1, TABLES + 1)]
        formula.clauses.append(tuple(choices))
        formula.clauses.extend((-left, -right) for left, right in combinations(choices, 2))

    for table in range(1, TABLES + 1):
        formula.at_most([seat(guest, table) for guest in range(1, GUESTS + 1)], CAPACITY)
        for gender in ("F", "M"):
            formula.at_most(
                [seat(guest, table) for guest, label in enumerate(genders, 1) if label == gender],
                6,
            )
        for left, right in apart:
            formula.clauses.append((-seat(left, table), -seat(right, table)))
        for left, right in together:
            x, y = seat(left, table), seat(right, table)
            formula.clauses.extend(((-x, y), (-y, x)))
    return formula


def decode(model):
    return [
        [guest for guest in range(1, GUESTS + 1) if seat(guest, table) in model]
        for table in range(1, TABLES + 1)
    ]


def verify(tables, genders, apart, together):
    if len(tables) != TABLES or sorted(guest for table in tables for guest in table) != list(
        range(1, GUESTS + 1)
    ):
        return False
    assignment = {}
    for index, table in enumerate(tables):
        women = sum(genders[guest - 1] == "F" for guest in table)
        if len(table) != CAPACITY or abs(2 * women - CAPACITY) > 3:
            return False
        assignment.update((guest, index) for guest in table)
    return (
        all(assignment[left] != assignment[right] for left, right in apart)
        and all(assignment[left] == assignment[right] for left, right in together)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path, nargs="?", default=DEFAULT_INSTANCE)
    parser.add_argument("--cnf", type=Path, help="Write a DIMACS CNF file")
    parser.add_argument("--solve", action="store_true", help="Solve using the optional python-sat package")
    args = parser.parse_args()
    try:
        instance = read_instance(args.instance)
        formula = encode(*instance)
        if args.cnf:
            formula.write_dimacs(args.cnf)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"CNF: {formula.variables} variables, {len(formula.clauses)} clauses")
    if args.solve:
        try:
            from pysat.solvers import Minisat22
        except ImportError:
            parser.error("--solve requires python-sat. Install it with python3 -m pip install python-sat.")
        with Minisat22(bootstrap_with=formula.clauses) as solver:
            if not solver.solve():
                print("UNSAT")
                return
            tables = decode(set(solver.get_model()))
        if not verify(tables, *instance):
            raise RuntimeError("Decoded model violates the seating constraints.")
        print("SAT")
        for table, guests in enumerate(tables, 1):
            women = sum(instance[0][guest - 1] == "F" for guest in guests)
            labels = " ".join(f"M{guest}" for guest in guests)
            print(f"Table {table:2} ({women} F, {CAPACITY - women} M): {labels}")


if __name__ == "__main__":
    main()
