"""Synthetic ESA-style torso experiment with random sampling and hill climbing."""

import argparse
from itertools import permutations
from random import Random


def synthetic_graph(size, seed):
    """Join two triangles at node 0, then attach a random tree at node 0."""
    graph = [set() for _ in range(size)]
    edges = [(0, 1), (0, 2), (1, 2), (0, 3), (0, 4), (3, 4)]
    rng = Random(seed)
    for node in range(5, size):
        parent = rng.randrange(node - 4)
        edges.append((node, parent + 4 if parent else 0))
    for left, right in edges:
        graph[left].add(right)
        graph[right].add(left)
    return graph


def graph_edges(graph):
    return [(left, right) for left, neighbors in enumerate(graph)
            for right in sorted(neighbors) if left < right]


def eliminate(graph, order, cutoff=None, on_step=None):
    """Return the running degrees and, optionally, the edges at the cutoff."""
    remaining = [neighbors.copy() for neighbors in graph]
    degrees = []
    torso_edges = None
    for step, node in enumerate(order):
        if step == cutoff:
            torso_edges = graph_edges(remaining)
        neighbors = remaining[node]
        degrees.append(len(neighbors))
        for other in neighbors:
            remaining[other].update(neighbors)
            remaining[other].discard(other)
            remaining[other].remove(node)
        neighbors.clear()
        if on_step is not None:
            on_step(node, degrees[-1], remaining)
    return degrees, torso_edges


def width_profile(graph, order):
    """Compute the torso width for every cutoff with a single elimination."""
    widths, _ = eliminate(graph, order)
    for cutoff in range(len(widths) - 2, -1, -1):
        widths[cutoff] = max(widths[cutoff], widths[cutoff + 1])
    return widths


def hypervolume(widths):
    """Positive hypervolume for (width, cutoff) with reference (n, n)."""
    return len(widths) ** 2 - sum(widths)


def record_best(archive, widths, order):
    for cutoff, width in enumerate(widths):
        if width < archive[cutoff][0]:
            archive[cutoff] = (width, order)


def pareto_front(widths):
    return [
        (cutoff, width) for cutoff, width in enumerate(widths)
        if cutoff == 0 or width < widths[cutoff - 1]
    ]


def compare(graph, starts, steps, seed, on_first_trial=None):
    size = len(graph)
    rng = Random(seed)
    move_rng = Random(seed + 1)
    random_rng = Random(seed + 2)
    initial = [(size, ())] * size
    random_archive = initial.copy()
    hill_archive = initial.copy()
    improvements = 0

    for restart in range(starts):
        order = tuple(rng.sample(range(size), size))
        widths = width_profile(graph, order)
        score = hypervolume(widths)
        for archive in (initial, random_archive, hill_archive):
            record_best(archive, widths, order)
        report = on_first_trial if restart == 0 else None
        if report is not None:
            report(0, dict(order=order, score=score))

        for step in range(steps):
            # Equal evaluation budgets. Random search samples a fresh permutation.
            random_order = tuple(random_rng.sample(range(size), size))
            record_best(random_archive, width_profile(graph, random_order), random_order)

            left, right = move_rng.sample(range(size), 2)
            candidate = list(order)
            candidate[left], candidate[right] = candidate[right], candidate[left]
            candidate = tuple(candidate)
            widths = width_profile(graph, candidate)
            record_best(hill_archive, widths, candidate)
            candidate_score = hypervolume(widths)
            accepted = candidate_score > score
            if report is not None:
                report(step + 1, dict(order=candidate, swap=(order[left], order[right]),
                                      score=candidate_score, previous=score, accepted=accepted))
            if accepted:
                order, score = candidate, candidate_score
                improvements += 1

    return initial, random_archive, hill_archive, improvements


def certified_widths(graph):
    size = len(graph)
    # With t < 2, an original triangle survives, or eliminating 0 joins its
    # four original neighbors into a clique. With at least two nodes, the
    # torso stays connected, so its width is at least 1.
    lower_bounds = [2, 2] + [1] * (size - 3) + [0]
    leaves_first = tuple(range(size - 1, 4, -1))
    witnesses = [
        leaves_first + (1, 2, 3, 4, 0),
        (1, 3) + leaves_first + (2, 4, 0),
    ]
    achievable = [
        min(pair) for pair in zip(*(width_profile(graph, order) for order in witnesses))
    ]
    if achievable != lower_bounds:
        raise RuntimeError("The witness orders did not attain the lower bounds.")
    return lower_bounds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nodes", type=int, default=8)
    parser.add_argument("--starts", type=int, default=8)
    parser.add_argument("--steps", type=int, default=25, help="Swap proposals per restart")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--trace", type=int, default=0,
                        help="Print this many trials from the first restart as they run")
    parser.add_argument("--exhaustive", action="store_true", help="Verify all orders for up to 9 nodes")
    args = parser.parse_args()
    if args.nodes < 5 or args.starts < 1 or args.steps < 0:
        parser.error("Use at least five nodes, at least one start, and nonnegative steps.")
    if args.exhaustive and args.nodes > 9:
        parser.error("Exhaustive verification supports up to 9 nodes.")
    if args.trace < 0:
        parser.error("The trace length must be nonnegative.")

    graph = synthetic_graph(args.nodes, args.seed)
    print("Edges:", graph_edges(graph))
    optimum = certified_widths(graph)
    upper_bound = hypervolume(optimum)
    print(f"Certified upper bound: HV={upper_bound}, ESA-style score={-upper_bound}")
    print("Exact front (size, width):",
          [(args.nodes - cutoff, width) for cutoff, width in pareto_front(optimum)])

    def print_trial(index, trial):
        if index == 0:
            print(f"First restart: HV={trial['score']}, order={trial['order']}", flush=True)
        elif index <= args.trace:
            left, right = trial["swap"]
            decision = "accepted" if trial["accepted"] else "rejected"
            print(f"Trial {index}: swap {left} <-> {right}, "
                  f"HV {trial['previous']} -> {trial['score']}, {decision}", flush=True)

    initial, baseline, hill, improvements = compare(
        graph, args.starts, args.steps, args.seed, print_trial if args.trace else None
    )
    budget = args.starts * (args.steps + 1)
    for name, archive, evaluations in (
        ("Random starts", initial, args.starts),
        ("Random search", baseline, budget),
        ("Hill climbing", hill, budget),
    ):
        widths = [width for width, _ in archive]
        score = hypervolume(widths)
        print(f"{name}: {evaluations} evaluations, HV={score}, gap={upper_bound - score}")
    print(f"Hill climbing accepted swaps: {improvements}")
    for cutoff, width in pareto_front([width for width, _ in hill]):
        _, order = hill[cutoff]
        degrees, edges = eliminate(graph, order, cutoff)
        print(f"  t={cutoff}, size={args.nodes - cutoff}, width={width}, "
              f"order={order}, torso edges={edges}, counted degrees={degrees[cutoff:]}")

    if args.exhaustive:
        exact = [args.nodes] * args.nodes
        count = 0
        for order in permutations(range(args.nodes)):
            exact = [min(pair) for pair in zip(exact, width_profile(graph, order))]
            count += 1
        if exact != optimum:
            raise RuntimeError("Exhaustive search disagreed with the certificate.")
        print(f"Exhaustive check: {count:,} permutations agree with the certified optimum.")


if __name__ == "__main__":
    main()
