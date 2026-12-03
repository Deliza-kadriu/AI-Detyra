"""GRASP for ESA's small graph, using the eight pendant grid blocks."""

import argparse
from collections import deque
import json
from math import isqrt
from pathlib import Path
from random import Random

from esa_trial import DEFAULT_GRAPH, capped_widths, delete_node, front_volume, load_graph
from torso import pareto_front, record_best


def vertices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def distances(graph, source):
    distances_by_node = {source: 0}
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for neighbor in vertices(graph[node]):
            if neighbor not in distances_by_node:
                distances_by_node[neighbor] = distances_by_node[node] + 1
                queue.append(neighbor)
    return distances_by_node


def pendant_grids(graph):
    """Recognize square-grid blocks and verify that the remainder is a tree."""
    discovered = {0: 0}
    earliest = discovered.copy()
    bridges = set()
    stack = [(0, -1, iter(vertices(graph[0])))]
    while stack:
        node, parent, links = stack[-1]
        other = next(links, None)
        if other is None:
            stack.pop()
            if parent != -1:
                if earliest[node] > discovered[parent]:
                    bridges.update(((node, parent), (parent, node)))
                earliest[parent] = min(earliest[parent], earliest[node])
        elif other not in discovered:
            discovered[other] = earliest[other] = len(discovered)
            stack.append((other, node, iter(vertices(graph[other]))))
        elif other != parent:
            earliest[node] = min(earliest[node], discovered[other])
    if len(discovered) != len(graph):
        raise ValueError("Expected a connected graph.")

    unvisited = set(discovered)
    components = []
    while unvisited:
        group = {unvisited.pop()}
        queue = list(group)
        for node in queue:
            new = {other for other in vertices(graph[node])
                   if other in unvisited and (node, other) not in bridges}
            group.update(new)
            queue.extend(sorted(new))
            unvisited.difference_update(new)
        components.append(group)

    grids = []
    for size in range(8, 16):
        blocks = [block for block in components if len(block) == size * size]
        if len(blocks) != 1:
            raise ValueError(f"Expected exactly one {size}×{size} grid component.")
        block = blocks[0]
        nodes = tuple(sorted(block))
        indices = {node: position for position, node in enumerate(nodes)}
        internal = [sum(1 << indices[other] for other in vertices(graph[node]) if other in block)
                    for node in nodes]
        attachments = [i for i, node in enumerate(nodes)
                       if graph[node].bit_count() != internal[i].bit_count()]
        if len(attachments) != 1:
            raise ValueError("Each grid must have one attachment corner.")
        root = attachments[0]
        if internal[root].bit_count() != 2 or graph[nodes[root]].bit_count() != 3:
            raise ValueError("Expected one bridge at the attachment corner.")
        first = distances(internal, root)
        second_corner = min(i for i, row in enumerate(internal)
                            if row.bit_count() == 2 and first.get(i) == size - 1)
        second = distances(internal, second_corner)
        xy = [((first[i] - second[i] + size - 1) // 2,
               (first[i] + second[i] - size + 1) // 2) for i in range(len(nodes))]
        if set(xy) != {(x, y) for x in range(size) for y in range(size)}:
            raise ValueError("Grid coordinates did not form a square.")
        for i, (x, y) in enumerate(xy):
            adjacent = {j for j, (a, b) in enumerate(xy) if abs(x - a) + abs(y - b) == 1}
            if set(vertices(internal[i])) != adjacent:
                raise ValueError("Grid edges did not match the square lattice.")
        grids.append((nodes, internal, root, xy))

    grid_nodes = {node for nodes, _, _, _ in grids for node in nodes}
    backbone = set(range(len(graph))) - grid_nodes
    if any(next(iter(set(vertices(graph[nodes[root]])) - set(nodes))) not in backbone
           for nodes, _, root, _ in grids):
        raise ValueError("Every grid must attach directly to the backbone.")
    neighbors = {node: backbone.intersection(vertices(graph[node])) for node in backbone}
    leaves = deque(sorted(node for node, links in neighbors.items() if len(links) <= 1))
    tree_order = []
    while leaves:
        node = leaves.popleft()
        tree_order.append(node)
        for neighbor in neighbors.pop(node):
            neighbors[neighbor].remove(node)
            if len(neighbors[neighbor]) == 1:
                leaves.append(neighbor)
    if neighbors:
        raise ValueError("Expected a connected tree between the grids.")
    return grids, tree_order


def randomized_order(graph, root, kept, rng, breadth):
    """Eliminate the complement first, then the retained set, keeping root last."""
    rows = graph.copy()
    order = []
    remaining = set(range(len(rows))) - {root}
    for phase in (remaining - kept, remaining & kept):
        while phase:
            ranked = sorted((rows[node].bit_count(), node) for node in phase)
            minimum = ranked[0][0]
            shortlist = [node for degree, node in ranked if degree <= minimum + breadth]
            node = rng.choice(shortlist)
            phase.remove(node)
            order.append(node)
            delete_node(rows, node, rows[node])
    return tuple(order + [root])


def grid_archive(graph, root, xy, trials, rng, order_swaps=0):
    size = max(x for x, _ in xy) + 1
    archive = [(len(graph), ())] * len(graph)

    def record(order):
        record_best(archive, capped_widths(graph, order), order)

    for key in (lambda p: (-p[0], -p[1]), lambda p: (-p[1], -p[0]),
                lambda p: (-sum(p), p[0])):
        record(tuple(sorted(range(len(graph)), key=lambda node: key(xy[node]))))

    # Keep the corner triangle and two vertices along the opposite edge.
    # Sweeping the retained region in the right direction keeps the extra
    # edge vertex without raising the suffix width.
    edge = size - 1
    kept = {node for node, (x, y) in enumerate(xy)
            if x + y < edge or (x == edge and y <= 1)}
    scans = (lambda x, y: (x + y, x), lambda x, y: (x, y), lambda x, y: (y, x))
    for scan in scans:
        for direction in (-1, 1):
            for tie in (-1, 1):
                def scan_key(node):
                    primary, secondary = scan(*xy[node])
                    return node in kept, node == root, direction * primary, tie * secondary

                record(tuple(sorted(range(len(graph)), key=scan_key)))

    for trial in range(trials):
        if trial % 2 == 0:
            width, height = (rng.randrange(1, size + 1) for _ in range(2))
            target = {node for node, (x, y) in enumerate(xy) if x < width and y < height}
        else:
            width = rng.randrange(1, size)
            cutoff = next(i for i, pair in enumerate(archive) if pair[0] <= width)
            target = set(archive[cutoff][1][cutoff:])
            border = {other for node in target for other in vertices(graph[node])} - target
            target.update(rng.sample(sorted(border), min(len(border), rng.randrange(1, 5))))
            inside = sorted(target - {root})
            target.difference_update(rng.sample(inside, min(len(inside), rng.randrange(4))))

        record(randomized_order(graph, root, target, rng, breadth=0 if trial % 7 else 1))

    # Improve each width separately. An insertion can move a bottleneck
    # vertex earlier, reducing the number of vertices before the suffix.
    moves = Random()
    moves.setstate(rng.getstate())
    for width in range(size - 1, 1, -1):
        cutoff = next(i for i, pair in enumerate(archive) if pair[0] <= width)
        current = archive[cutoff][1]
        for _ in range(order_swaps):
            end = len(current) - 1
            left = moves.randrange(max(0, cutoff - size), min(end, cutoff + size))
            right = moves.randrange(end)
            candidate = list(current)
            if moves.randrange(2):
                candidate.insert(right, candidate.pop(left))
            else:
                candidate[left], candidate[right] = candidate[right], candidate[left]
            order = tuple(candidate)
            profile = capped_widths(graph, order)
            record_best(archive, profile, order)
            next_cutoff = next(i for i, value in enumerate(profile) if value <= width)
            if next_cutoff <= cutoff:
                current, cutoff = order, next_cutoff
    return archive


def solve(graph, trials, seed, order_swaps=0):
    grids, tree_order = pendant_grids(graph)
    rng = Random(seed)
    archives = [
        grid_archive(internal, root, xy, trials, rng, order_swaps)
        for _, internal, root, xy in grids
    ]
    archive = [(len(graph), ())] * len(graph)
    for width in range(1, 16):
        prefix, suffix = [], []
        for (nodes, _, _, _), local in zip(grids, archives):
            cutoff = next(i for i, pair in enumerate(local) if pair[0] <= width)
            order = local[cutoff][1]
            prefix.extend(nodes[node] for node in order[:cutoff])
            suffix.extend(nodes[node] for node in order[cutoff:])
        order = tuple(prefix + suffix + tree_order)
        profile = capped_widths(graph, order)
        if profile[len(prefix)] > width:
            raise RuntimeError("The assembled order exceeds its target width.")
        record_best(archive, profile, order)
    front = pareto_front([width for width, _ in archive])
    vectors = [list(archive[cutoff][1]) + [cutoff] for cutoff, _ in front]
    return front, vectors


def optimality_bound(graph):
    """Upper bound the score using disjoint grid crosses and their boundaries."""
    grids, tree_order = pendant_grids(graph)
    sides = [isqrt(len(nodes)) for nodes, _, _, _ in grids]
    n = len(graph)
    maximum_width = max(sides)

    def removed_lower_bound(side, width):
        def removed_in_subgrid(subgrid):
            if subgrid >= width + 2:
                boundary = width + 1
                # An omitted cross leaves four quadrants. Each vertex outside
                # its deleted component maps to an unordered pair of boundary
                # vertices. See the proof in README.md.
                return max(2 * subgrid - 1, subgrid**2 - boundary * (boundary + 1) // 2)
            if subgrid == width + 1:
                # The modified brambles at all four corners force either an
                # omitted interior cross or two omitted parallel border strips.
                return 2 * subgrid - 3
            return 0

        return max((side // subgrid)**2 * removed_in_subgrid(subgrid)
                   for subgrid in range(2, side + 1))

    # Integrate the largest possible torso size at each integer width.
    retained = [1, len(tree_order) + 2 * len(grids)]
    retained.extend(n - sum(removed_lower_bound(side, width) for side in sides)
                    for width in range(2, maximum_width))
    return sum(retained) + (n - maximum_width) * n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=500, help="Randomized local trials per grid")
    parser.add_argument("--order-swaps", type=int, default=0, help="Local moves per grid and width")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, help="Write the ESA decision vectors as JSON")
    parser.add_argument("--bound-only", action="store_true", help="Compute a proven upper bound without searching")
    args = parser.parse_args()
    if args.trials < 0 or args.order_swaps < 0:
        parser.error("Both trial budgets must be nonnegative.")
    graph = load_graph(DEFAULT_GRAPH)
    if args.bound_only:
        print(f"Proven hypervolume upper bound: {optimality_bound(graph):,}")
        return
    front, vectors = solve(graph, args.trials, args.seed, args.order_swaps)
    score = front_volume(front, len(graph))
    print(f"Hypervolume: {score:,} | ESA score: {-score:,} | vectors: {len(vectors)}")
    print("Front (torso size, width):", [(len(graph) - cutoff, width) for cutoff, width in front])
    if args.output:
        args.output.write_text(json.dumps(vectors) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
