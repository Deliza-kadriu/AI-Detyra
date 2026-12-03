#include <algorithm>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <vector>

using Word = std::uint64_t;
constexpr int width_cap = 500;

struct Graph {
    std::vector<std::vector<Word>> rows;
    std::vector<int> degree;

    explicit Graph(int size)
        : rows(size, std::vector<Word>((size + 63) / 64)), degree(size) {}

    void add(int left, int right) {
        rows[left][right / 64] |= Word{1} << (right % 64);
        rows[right][left / 64] |= Word{1} << (left % 64);
        ++degree[left];
        ++degree[right];
    }

    std::vector<int> neighbors(int node) const {
        std::vector<int> result;
        result.reserve(degree[node]);
        for (int block = 0; block < static_cast<int>(rows[node].size()); ++block) {
            for (Word bits = rows[node][block]; bits; bits &= bits - 1) {
                result.push_back(64 * block + __builtin_ctzll(bits));
            }
        }
        return result;
    }

    int fill(int node, int limit = width_cap * width_cap) const {
        int missing = 0;
        for (int other : neighbors(node)) {
            for (int block = 0; block < static_cast<int>(rows[node].size()); ++block) {
                missing += __builtin_popcountll(rows[node][block] & ~rows[other][block]);
            }
            if (missing > 2 * limit + degree[node]) {
                return limit + 1;
            }
        }
        return (missing - degree[node]) / 2;
    }

    double pressure_cost(int node, int weight) const {
        int total_missing = 0;
        double pressure = 0;
        for (int other : neighbors(node)) {
            int added = -1;
            for (int block = 0; block < static_cast<int>(rows[node].size()); ++block) {
                added += __builtin_popcountll(rows[node][block] & ~rows[other][block]);
            }
            total_missing += added;
            pressure += added * (degree[other] + 0.5 * added);
        }
        int count = std::max(1, degree[node]);
        return 0.5 * total_missing / count + 0.04 * count + weight * pressure / (100.0 * count);
    }

    bool adjacent(int left, int right) const {
        return rows[left][right / 64] & (Word{1} << (right % 64));
    }

    bool simplicial(int node, std::pair<int, int>& witness) const {
        const auto [left, right] = witness;
        if (left >= 0 && adjacent(node, left) && adjacent(node, right) && !adjacent(left, right)) {
            return false;
        }
        for (int other : neighbors(node)) {
            for (int block = 0; block < static_cast<int>(rows[node].size()); ++block) {
                Word missing = rows[node][block] & ~rows[other][block];
                if (block == other / 64) {
                    missing &= ~(Word{1} << (other % 64));
                }
                if (missing) {
                    witness = {other, 64 * block + __builtin_ctzll(missing)};
                    return false;
                }
            }
        }
        return true;
    }

    void eliminate(int node, bool clique) {
        for (int other : neighbors(node)) {
            auto& row = rows[other];
            if (!clique) {
                for (int block = 0; block < static_cast<int>(row.size()); ++block) {
                    degree[other] += __builtin_popcountll(rows[node][block] & ~row[block]);
                    row[block] |= rows[node][block];
                }
                row[other / 64] &= ~(Word{1} << (other % 64));
                --degree[other];
            }
            row[node / 64] &= ~(Word{1} << (node % 64));
            --degree[other];
        }
        degree[node] = -1;
    }
};

int choose_low(const Graph& graph, const std::vector<int>& rank, int mode, int shortlist,
               int noise, std::mt19937& rng, std::vector<int>& candidates) {
    candidates.clear();
    for (int node : rank) {
        if (0 <= graph.degree[node] && graph.degree[node] <= width_cap) {
            candidates.push_back(node);
        }
    }
    if (candidates.empty()) {
        return -1;
    }
    auto lower_degree = [&](int left, int right) {
        return graph.degree[left] != graph.degree[right]
            ? graph.degree[left] < graph.degree[right] : left < right;
    };
    if (mode == 0) {
        return *std::min_element(candidates.begin(), candidates.end(), [&](int left, int right) {
            return graph.degree[left] < graph.degree[right];
        });
    }
    if (static_cast<int>(candidates.size()) > shortlist) {
        std::nth_element(candidates.begin(), candidates.begin() + shortlist, candidates.end(),
                         lower_degree);
        candidates.resize(shortlist);
    }
    int best = -1;
    double best_cost = std::numeric_limits<double>::infinity();
    for (int node : candidates) {
        int degree = graph.degree[node];
        double cost;
        if (mode >= 7) {
            cost = graph.pressure_cost(node, mode - 6);
        } else {
            int fill = graph.fill(node);
            cost = mode == 1 ? fill + 0.05 * degree
                             : static_cast<double>(fill) / std::max(1, degree) + 0.02 * degree;
        }
        cost += std::uniform_real_distribution<double>(0, noise)(rng);
        if (cost < best_cost) {
            best = node;
            best_cost = cost;
        }
    }
    return best;
}

int choose_promotion(const Graph& graph, const std::vector<int>& rank, int minimum,
                     int target, int maximum, int shortlist, int fill_ratio, int offset,
                     double fill_weight) {
    int best = -1;
    double best_score = -std::numeric_limits<double>::infinity();
    int checked = 0;
    for (int index = 0; index < static_cast<int>(rank.size()) && checked < shortlist; ++index) {
        int node = rank[(index + offset) % rank.size()];
        int degree = graph.degree[node];
        if (degree <= minimum || degree < target - 24 || degree > maximum) {
            continue;
        }
        ++checked;
        const int limit = fill_ratio * degree;
        int fill = graph.fill(node, limit);
        if (fill <= limit) {
            double score = degree - fill_weight * fill / degree;
            if (score > best_score) {
                best = node;
                best_score = score;
            }
        }
    }
    return best;
}

std::vector<int> find_disjoint_cliques(const Graph& graph) {
    const int size = static_cast<int>(graph.rows.size());
    std::vector<int> rank(size), membership(size, -1);
    std::iota(rank.begin(), rank.end(), 0);
    std::stable_sort(rank.begin(), rank.end(), [&](int left, int right) {
        return graph.degree[left] > graph.degree[right];
    });
    int clique_count = 0;
    for (int node : rank) {
        if (graph.degree[node] < 30) {
            break;
        }
        if (membership[node] >= 0) {
            continue;
        }
        std::pair<int, int> witness{-1, -1};
        if (!graph.simplicial(node, witness)) {
            continue;
        }
        auto neighbors = graph.neighbors(node);
        if (std::none_of(neighbors.begin(), neighbors.end(), [&](int other) {
                return membership[other] >= 0;
            })) {
            membership[node] = clique_count;
            for (int other : neighbors) {
                membership[other] = clique_count;
            }
            ++clique_count;
        }
    }
    return membership;
}

std::vector<int> construct(Graph graph, const std::vector<int>& base, int prefix, int mode,
                           int shortlist, int noise, std::mt19937& rng,
                           const std::vector<int>& membership) {
    const int size = static_cast<int>(graph.rows.size());
    std::vector<int> rank(size), candidates, order, widths;
    std::vector<std::pair<int, int>> witnesses(size, {-1, -1});
    std::iota(rank.begin(), rank.end(), 0);
    std::shuffle(rank.begin(), rank.end(), rng);
    std::vector<int> clique_sizes(1 + *std::max_element(membership.begin(), membership.end()));
    for (int group : membership) {
        if (group >= 0) {
            ++clique_sizes[group];
        }
    }
    int fallback = prefix;
    for (int step = 0; step < size; ++step) {
        int node = -1;
        bool clique = false;
        if (step < prefix) {
            node = base[step];
        } else if (mode >= 3 && mode <= 6) {
            while (fallback < size && graph.degree[base[fallback]] < 0) {
                ++fallback;
            }
            const int next = base[fallback];
            for (int candidate : rank) {
                if (graph.degree[candidate] > (node < 0 ? graph.degree[next] : graph.degree[node])
                        && graph.degree[candidate] <= width_cap
                        && graph.simplicial(candidate, witnesses[candidate])) {
                    node = candidate;
                }
            }
            clique = node >= 0;
            if (mode >= 4) {
                int minimum = std::max({graph.degree[next], 30, node < 0 ? 0 : graph.degree[node]});
                int target = 0;
                int maximum = width_cap;
                if (mode >= 5 && !clique_sizes.empty()) {
                    target = *std::max_element(clique_sizes.begin(), clique_sizes.end()) - 1;
                    maximum = std::min(width_cap, target + (mode == 6 ? 12 + 6 * noise : 30));
                } else {
                    for (int degree : graph.degree) {
                        if (degree <= width_cap) {
                            target = std::max(target, degree);
                        }
                    }
                }
                if (minimum < target - (mode >= 5 ? 0 : 4)) {
                    int promoted = choose_promotion(graph, rank, minimum, target, maximum, shortlist,
                                                    noise, rng() % size, mode == 6 ? 30.0 : 4.0);
                    if (promoted >= 0) {
                        node = promoted;
                        clique = false;
                    }
                }
            }
            if (node < 0) {
                node = next;
                if (graph.degree[node] > width_cap && mode >= 4) {
                    node = choose_low(graph, rank, 0, 1, 0, rng, candidates);
                }
            }
        } else {
            node = choose_low(graph, rank, mode, shortlist, noise, rng, candidates);
        }
        if (node < 0 || graph.degree[node] > width_cap) {
            return {};
        }
        order.push_back(node);
        widths.push_back(graph.degree[node]);
        graph.eliminate(node, clique);
        if (membership[node] >= 0) {
            --clique_sizes[membership[node]];
        }
    }
    for (int step = size - 2; step >= 0; --step) {
        widths[step] = std::max(widths[step], widths[step + 1]);
    }
    order.insert(order.end(), widths.begin(), widths.end());
    return order;
}

int main() {
    int size, edges;
    if (!(std::cin >> size >> edges)) {
        return 1;
    }
    Graph graph(size);
    for (int edge = 0; edge < edges; ++edge) {
        int left, right;
        std::cin >> left >> right;
        graph.add(left, right);
    }
    const auto membership = find_disjoint_cliques(graph);
    int seed, mode, prefix, shortlist, noise;
    while (std::cin >> seed >> mode >> prefix >> shortlist >> noise) {
        std::vector<int> base(size);
        for (int& node : base) {
            std::cin >> node;
        }
        std::mt19937 rng(seed);
        auto result = construct(graph, base, prefix, mode, shortlist, noise, rng, membership);
        for (int value : result) {
            std::cout << value << ' ';
        }
        std::cout << std::endl;
    }
}
