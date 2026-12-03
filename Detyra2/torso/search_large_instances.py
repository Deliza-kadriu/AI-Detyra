"""Search ESA Medium and Large with restarts and an exact 20-point archive selection."""

import argparse
import json
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from esa_trial import WIDTH_CAP, capped_widths, front_volume, load_graph
from torso import pareto_front, record_best

ROOT = Path(__file__).resolve().parent
INSTANCES = {
    "medium": ("esa_medium.gr", "esa-medium-hill-1597238.json"),
    "large": ("esa_hard.gr", "esa-large-hill-4799164.json"),
}


def select_front(widths, limit=20):
    """Maximize the area under at most limit staircase points."""
    size = len(widths)
    points = pareto_front(widths)
    if len(points) <= limit:
        return points

    areas = [0] * len(points)
    parents = [[-1] * len(points)]
    best_area, best_count, best_index = -1, 0, 0
    for count in range(1, limit + 1):
        for index in range(count - 1, len(points)):
            cutoff, width = points[index]
            area = areas[index] + (size - cutoff) * (size - width)
            if area > best_area:
                best_area, best_count, best_index = area, count, index
        if count == limit:
            break
        next_areas = [0] * len(points)
        next_parents = [-1] * len(points)
        for index in range(count, len(points)):
            cutoff, _ = points[index]
            previous = max(
                range(count - 1, index),
                key=lambda prev: areas[prev] + (cutoff - points[prev][0]) * (size - points[prev][1]),
            )
            previous_cutoff, previous_width = points[previous]
            next_areas[index] = areas[previous] + (cutoff - previous_cutoff) * (size - previous_width)
            next_parents[index] = previous
        areas = next_areas
        parents.append(next_parents)
    selected = []
    for count in range(best_count, 0, -1):
        selected.append(points[best_index])
        best_index = parents[count - 1][best_index]
    return selected[::-1]


def native_graph(graph):
    edges = []
    for node, row in enumerate(graph):
        row >>= node + 1
        while row:
            bit = row & -row
            edges.append(f"{node} {node + bit.bit_length()}\n")
            row ^= bit
    return f"{len(graph)} {len(edges)}\n" + "".join(edges)


def request_order(worker, rng, base, mode, prefix, shortlist, noise):
    worker.stdin.write(f"{rng.randrange(2**31)} {mode} {prefix} {shortlist} {noise}\n")
    worker.stdin.write(" ".join(map(str, base)) + "\n")
    worker.stdin.flush()
    line = worker.stdout.readline()
    if not line:
        raise RuntimeError("Native search exited before returning a result.")
    values = list(map(int, line.split()))
    return tuple(values[:len(base)]), values[len(base):]


def refine_medium(graph, archive, worker, rng, mutations):
    size = len(graph)
    feasible = 0
    for step in range(mutations):
        if step % 120 == 0:
            cutoff = 0 if rng.random() < 0.85 else rng.randrange(size)
            order = archive[cutoff][1]
            widths = capped_widths(graph, order)
        peak = widths[cutoff]
        pivot = next((index - 1 for index in range(cutoff + 1, size)
                      if widths[index] < peak), size - 1)
        if rng.random() < 0.65:
            left = min(size - 1, max(cutoff, pivot + rng.randint(-60, 20)))
        else:
            left = rng.randrange(size)
        if rng.random() < 0.7:
            right = min(size - 1, max(0, left + rng.randint(-40, 40)))
        else:
            right = rng.randrange(size)
        candidate = list(order)
        if rng.random() < 0.5:
            candidate[left], candidate[right] = candidate[right], candidate[left]
        else:
            candidate.insert(right, candidate.pop(left))
        proposed, profile = request_order(worker, rng, candidate, 0, size, 1, 0)
        if proposed:
            feasible += 1
            record_best(archive, profile, proposed)
            if (profile[cutoff], sum(profile)) <= (widths[cutoff], sum(widths)):
                order, widths = proposed, profile
    return feasible


def search(instance, trials, mutations, seed, output, warm_starts):
    graph_name, baseline_name = INSTANCES[instance]
    graph = load_graph(ROOT / "data" / graph_name)
    size = len(graph)
    baseline_vectors = json.loads((ROOT / "results" / baseline_name).read_text())
    orders = [tuple(vector[:-1]) for vector in baseline_vectors]
    expected_nodes = set(range(size))
    for path in warm_starts:
        for vector in json.loads(path.read_text()):
            order = tuple(vector[:-1])
            if (len(order) != size or any(type(node) is not int for node in order)
                    or set(order) != expected_nodes):
                raise ValueError(f"Invalid warm-start permutation in {path}.")
            orders.append(order)
    baseline_orders = list(dict.fromkeys(orders))
    archive = [(size, ())] * size
    for order in baseline_orders:
        profile = capped_widths(graph, order)
        if profile[0] > WIDTH_CAP:
            raise ValueError("A seed order exceeds ESA's width cap.")
        record_best(archive, profile, order)

    rng = Random(seed)
    successful = 0
    with TemporaryDirectory(prefix="torso-search-") as directory:
        executable = Path(directory) / "torso_search"
        subprocess.run(
            ["c++", "-std=c++17", "-O3", str(ROOT / "torso_search.cpp"), "-o", str(executable)],
            check=True,
        )
        start = perf_counter()
        with subprocess.Popen(
            [str(executable)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
        ) as worker:
            worker.stdin.write(native_graph(graph))
            for trial in range(trials):
                base = rng.choice(baseline_orders)
                if instance == "large":
                    modes = (3, 4, 5, 6) if warm_starts else (3, 4, 5)
                    mode = rng.choices(modes, weights=(1, 4, 4, 8) if warm_starts else (1, 4, 4))[0]
                    prefix = 0
                    shortlist = rng.choice((8, 16, 32))
                    noise = rng.choice((1, 2, 3, 4))
                    if trial % 3 != 0:
                        cutoff = rng.randrange(size)
                        base = archive[cutoff][1]
                        limit = cutoff if warm_starts and trial % 4 == 0 else min(cutoff, size // 3)
                        prefix = rng.randrange(limit + 1)
                else:
                    if warm_starts:
                        mode = rng.choices((0, 1, 2, 7, 8), weights=(1, 3, 3, 6, 6))[0]
                    else:
                        mode = rng.choices((0, 1, 2), weights=(1, 4, 4))[0]
                    shortlist = rng.choice((8, 24, 64, 128))
                    noise = rng.choice((0, 1, 2, 4, 8))
                    prefix = 0
                    if warm_starts and trial % 3 == 1:
                        cutoff = rng.choice((0, 0, rng.randrange(size)))
                        base = archive[cutoff][1]
                        width = archive[cutoff][0]
                        plateau = next((index for index in range(cutoff + 1, size)
                                        if archive[index][0] < width), size)
                        prefix = rng.randrange(plateau // 3, plateau)
                    elif trial % 3 == 2:
                        cutoff = rng.randrange(size * 3 // 4)
                        base = archive[cutoff][1]
                        prefix = rng.randrange(cutoff + 1)
                order, widths = request_order(worker, rng, base, mode, prefix, shortlist, noise)
                if order:
                    successful += 1
                    record_best(archive, widths, order)
            construction_elapsed = perf_counter() - start
            refined = refine_medium(graph, archive, worker, rng, mutations)
            worker.stdin.close()
            if worker.wait() != 0:
                raise RuntimeError("Native search failed.")
    elapsed = perf_counter() - start
    front = select_front([width for width, _ in archive])
    vectors = [list(archive[cutoff][1]) + [cutoff] for cutoff, _ in front]
    profiles = {order: capped_widths(graph, order) for order in set(tuple(v[:-1]) for v in vectors)}
    for vector, (cutoff, width) in zip(vectors, front):
        profile = profiles[tuple(vector[:-1])]
        if profile[0] > WIDTH_CAP or profile[cutoff] != width:
            raise RuntimeError("Native search and Python replay disagree.")
    score = front_volume(front, size)
    with output.open("x", encoding="utf-8") as stream:
        stream.write("[\n" + ",\n".join("  " + json.dumps(vector) for vector in vectors) + "\n]\n")
    print(f"{instance}: {successful}/{trials} feasible constructions in {construction_elapsed:.2f}s")
    if mutations:
        print(f"{refined}/{mutations} feasible mutations in {elapsed - construction_elapsed:.2f}s")
    print(f"Total search: {elapsed:.2f}s (seed {seed})")
    print(f"Hypervolume: {score:,} | ESA score: {-score:,} | vectors: {len(front)}")
    print("Front (cutoff, width):", front)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", choices=INSTANCES)
    parser.add_argument("--trials", type=int, required=True)
    parser.add_argument("--mutations", type=int, default=0, help="Local-search attempts for Medium")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--warm-start", type=Path, action="append", default=[],
                        help="Seed the archive from another vector file for the same graph")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.trials < 0 or (args.trials == 0 and not args.warm_start):
        parser.error("Use a nonnegative trial count and supply a warm start when using zero trials.")
    if args.mutations < 0 or (args.mutations and args.instance != "medium"):
        parser.error("Use a nonnegative mutation count for Medium only.")
    if args.output.exists():
        parser.error("Choose an output path that does not exist.")
    search(args.instance, args.trials, args.mutations, args.seed, args.output, args.warm_start)


if __name__ == "__main__":
    main()
