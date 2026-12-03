"""Validate ESA Small Graph decision vectors and recompute their score."""

import argparse
import json
from pathlib import Path

from esa_trial import DEFAULT_GRAPH, WIDTH_CAP, load_graph
from torso import eliminate

DEFAULT_VECTORS = Path(__file__).with_name("results") / "esa-small-1829923.json"


def evaluate(graph, vectors):
    size = len(graph)
    expected_order = set(range(size))
    if not isinstance(vectors, list) or not 1 <= len(vectors) <= 20:
        raise ValueError("Expected a JSON list of 1–20 decision vectors.")

    points = []
    for index, vector in enumerate(vectors, 1):
        if (not isinstance(vector, list) or len(vector) != size + 1
                or any(type(value) is not int for value in vector)):
            raise ValueError(f"Vector {index} must contain {size + 1} integers.")
        *order, cutoff = vector
        if set(order) != expected_order or not 0 <= cutoff < size:
            raise ValueError(f"Vector {index} has an invalid permutation or cutoff.")
        degrees, _ = eliminate(graph, order)
        if max(degrees) > WIDTH_CAP:
            raise ValueError(f"Vector {index} exceeds ESA's degree cap of {WIDTH_CAP}.")
        points.append((cutoff, max(degrees[cutoff:])))

    # The dominated area is the sum of heights of the unit-width strips.
    area = sum(size - min((width for cutoff, width in points if cutoff <= t), default=size)
               for t in range(size))
    return area, points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vectors", type=Path, nargs="?", default=DEFAULT_VECTORS)
    parser.add_argument("--graph", type=Path, default=DEFAULT_GRAPH)
    args = parser.parse_args()
    try:
        masks = load_graph(args.graph)
        graph = [set() for _ in masks]
        for node, mask in enumerate(masks):
            while mask:
                bit = mask & -mask
                graph[node].add(bit.bit_length() - 1)
                mask ^= bit
        vectors = json.loads(args.vectors.read_text(encoding="utf-8"))
        hypervolume, points = evaluate(graph, vectors)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Validated {len(points)} decision vectors.")
    print(f"Hypervolume: {hypervolume:,}")
    print(f"ESA score: {-hypervolume:,}")


if __name__ == "__main__":
    main()
