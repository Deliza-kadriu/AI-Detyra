"""Compare hill climbing and simulated annealing on the ESA SpOC 3 torso task."""

import argparse
from itertools import count
import json
from math import exp
from pathlib import Path
from random import Random
from time import perf_counter

from torso import hypervolume, pareto_front, record_best

DEFAULT_GRAPH = Path(__file__).with_name("data") / "esa_easy.gr"
WIDTH_CAP = 500


def load_graph(path):
    edges = [tuple(map(int, line.split())) for line in path.read_text().splitlines() if line.strip()]
    if not edges or any(len(edge) != 2 or min(edge) < 0 or edge[0] == edge[1] for edge in edges):
        raise ValueError("Expected one edge per line with two distinct nonnegative node IDs.")
    rows = [0] * (max(map(max, edges)) + 1)
    for left, right in edges:
        rows[left] |= 1 << right
        rows[right] |= 1 << left
    return rows


def delete_node(rows, node, neighbors):
    node_mask = ~(1 << node)
    todo = neighbors
    while todo:
        bit = todo & -todo
        todo ^= bit
        other = bit.bit_length() - 1
        rows[other] = (rows[other] | (neighbors ^ bit)) & node_mask
    rows[node] = 0


def min_degree_order(graph):
    rows = graph.copy()
    active = set(range(len(graph)))
    order = []
    while active:
        node = min(active, key=lambda vertex: (rows[vertex].bit_count(), vertex))
        active.remove(node)
        order.append(node)
        delete_node(rows, node, rows[node])
    return tuple(order)


def capped_widths(graph, order):
    rows = graph.copy()
    widths = []
    for node in order:
        neighbors = rows[node]
        width = neighbors.bit_count()
        if width > WIDTH_CAP:
            return [WIDTH_CAP + 1] * len(order)
        widths.append(width)
        delete_node(rows, node, neighbors)
    for index in range(len(widths) - 2, -1, -1):
        widths[index] = max(widths[index], widths[index + 1])
    return widths


def upper_bound(graph):
    n = len(graph)
    # Every intersection retains only vertices adjacent to the whole clique.
    clique_size = 1
    for neighbors in graph:
        size = 1
        while neighbors:
            bit = neighbors & -neighbors
            neighbors &= graph[bit.bit_length() - 1]
            size += 1
        clique_size = max(clique_size, size)

    visited = pending = 1
    while pending:
        bit = pending & -pending
        unseen = graph[bit.bit_length() - 1] & ~visited
        visited |= unseen
        pending = (pending ^ bit) | unseen
    connected = visited.bit_count() == n
    lower_widths = [max(0, clique_size - t - 1, int(connected and t < n - 1)) for t in range(n)]
    return hypervolume(lower_widths), clique_size


def submission_front(widths, limit=20):
    front = pareto_front(widths)
    n = len(widths)
    # Remove the point with the smallest exclusive area until the set fits.
    while len(front) > limit:
        def lost_area(index):
            cutoff, width = front[index]
            previous_width = front[index - 1][1] if index else n
            next_cutoff = front[index + 1][0] if index + 1 < len(front) else n
            return (previous_width - width) * (next_cutoff - cutoff)

        front.pop(min(range(len(front)), key=lost_area))
    return front


def front_volume(front, n):
    reference_width = n
    score = 0
    for cutoff, width in front:
        score += (n - cutoff) * (reference_width - width)
        reference_width = width
    return score


def trial(graph, seconds, steps, seed, algorithm="hill", output=None):
    start = perf_counter()
    size = len(graph)
    rng = Random(seed)
    order = min_degree_order(graph)
    widths = capped_widths(graph, order)
    if widths[0] > WIDTH_CAP:
        raise ValueError("The min-degree order exceeds ESA's degree cap.")
    archive = [(size, ())] * size
    record_best(archive, widths, order)
    current = hypervolume(widths)
    initial_front = submission_front(widths)
    print(f"{algorithm} | Min-degree baseline: HV={front_volume(initial_front, size):,}", flush=True)
    evaluations = 1
    accepted = 0
    next_progress = start + 5
    try:
        for step in count() if steps is None else range(steps):
            if seconds is not None and perf_counter() - start >= seconds:
                break
            if rng.random() < 0.75:
                left = rng.randrange(size - 1)
                right = left + 1
            else:
                left, right = rng.sample(range(size), 2)
            candidate = list(order)
            candidate[left], candidate[right] = candidate[right], candidate[left]
            candidate = tuple(candidate)
            widths = capped_widths(graph, candidate)
            evaluations += 1
            record_best(archive, widths, candidate)
            score = hypervolume(widths)
            accept = score > current
            if algorithm == "anneal" and widths[0] <= WIDTH_CAP and not accept:
                fraction = step / max(1, steps - 1) if steps is not None else 0.0
                if seconds is not None:
                    fraction = max(fraction, (perf_counter() - start) / seconds)
                if steps is None and seconds is None:
                    fraction = step / 10000
                temperature = 10 * 0.01 ** min(1, fraction)
                accept = rng.random() < exp((score - current) / temperature)
            if accept:
                order, current = candidate, score
                accepted += 1
            now = perf_counter()
            if now >= next_progress:
                front = submission_front([width for width, _ in archive])
                print(f"{now - start:.1f}s | evals={evaluations:,} | "
                      f"accepted={accepted:,} | HV={front_volume(front, size):,}", flush=True)
                next_progress = now + 5
    except KeyboardInterrupt:
        print("Stopped manually.")

    front = submission_front([width for width, _ in archive])
    score = front_volume(front, size)
    print(f"Finished in {perf_counter() - start:.2f}s | evaluations={evaluations:,} | accepted={accepted:,}")
    print(f"Final HV={score:,} | ESA sign={-score:,} | solution count={len(front)}")
    print("Front (torso size, width):", [(size - cutoff, width) for cutoff, width in front])
    if output is not None:
        vectors = [list(archive[cutoff][1]) + [cutoff] for cutoff, _ in front]
        output.write_text(json.dumps(vectors) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Without --seconds or --steps, the search runs until Ctrl+C.",
    )
    parser.add_argument("--graph", type=Path, default=DEFAULT_GRAPH)
    parser.add_argument("--seconds", type=float, help="Optional time limit in seconds")
    parser.add_argument("--steps", type=int, help="Optional maximum number of swap proposals")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--algorithm", choices=("hill", "anneal"), default="hill")
    parser.add_argument("--output", type=Path, help="Write JSON decision vectors [permutation..., t]")
    args = parser.parse_args()
    if ((args.seconds is not None and not 0 < args.seconds < float("inf"))
            or (args.steps is not None and args.steps < 0)):
        parser.error("Use a positive finite time budget and a nonnegative step budget.")
    try:
        graph = load_graph(args.graph)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    limits = []
    if args.seconds is not None:
        limits.append(f"{args.seconds:g}s")
    if args.steps is not None:
        limits.append(f"{args.steps:,} swaps")
    budget = " or ".join(limits) if limits else "manual stop (Ctrl+C)"
    print(f"{args.graph.name} | nodes={len(graph):,} | edges={sum(row.bit_count() for row in graph) // 2:,} "
          f"| budget={budget}", flush=True)
    bound, clique_size = upper_bound(graph)
    print(f"HV upper bound: {bound:,} (using a clique of size {clique_size} and connectivity)", flush=True)
    try:
        trial(graph, args.seconds, args.steps, args.seed, args.algorithm, args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
