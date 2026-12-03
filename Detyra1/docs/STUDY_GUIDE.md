# Detyra 1 — Study guide from the beginning

This guide explains the ideas behind the project, how the code uses them, and
what you should be able to explain during a presentation. Read it alongside
[the detailed report](../report.md). English terms are paired with common
Albanian terms where useful.

## 1. What this assignment does

The assignment studies **search**: finding a valid solution by exploring possible
choices in a systematic order.

The program is not training a machine-learning model. There is no training data,
neural network or learned prediction. We define the rules and let a search
algorithm explore possible assignments.

| Part | Problem to solve | Required algorithm |
| --- | --- | --- |
| Social Golfers | Arrange players into weekly groups without repeating a pair | DFS with backtracking |
| Sudoku | Fill empty cells while preserving clues and Sudoku rules | BFS; see the interpretation of backtracking below |
| Latin Square | Fill an n × n grid so every number appears once per row and column | IDDFS with backtracking |
| Search trees | Show states and transitions for 8-Puzzle, Missionaries and Cannibals, and rotating workforce scheduling | Our implementation constructs BFS spanning trees |

The local browser UI helps demonstrate the algorithms. The algorithms themselves
are Python functions; the UI runs those functions rather than showing a scripted
animation of a stored solution.

## 2. The vocabulary you need first

### Problem instance and parameter — instanca dhe parametri

An **instance** is one specific input to a problem.

“Social Golfers” is the general problem. “Eight groups of four players for six
weeks” is one instance.

A **parameter** configures the instance, rather than being a choice the solver
must assign. In Golfers, group count, players per group and target weeks are
parameters. In Latin Square, n is a parameter.

### Variable — variabla

A variable is a decision whose value we need to determine.

For Sudoku, `X[row,column]` means “the digit assigned to this cell.”
For Golfers, `X[week,player]` can mean “the group assigned to this player in this
week.” These are mathematical decision variables; they are not necessarily
stored as individual Python variables with those names.

### Domain — domeni

The **domain is the set of values a variable is allowed to take**.

| Problem | Decision variable | Initial domain |
| --- | --- | --- |
| Sudoku | Digit in an initially empty cell | {1,2,3,4,5,6,7,8,9} |
| Latin Square | Number in a cell | {1,…,n} |
| Golfers, assignment model | Group of a player in a particular week | {0,…,g−1}, where g is the number of groups |
| Workforce example | Shift in a day of the base pattern | {D,N,O}: Day, Night, Off |

A domain is not the number of variables, the whole board, or the answer.

**Initial domain versus currently legal values:** a Sudoku cell initially allows
1..9. If 1,2,3,5,6,7,8,9 already appear in its row, the row rule leaves only 4.
We must still check its column and box. If 4 is forbidden there, the cell has no
legal value and that branch cannot succeed.

The code uses **0 to represent an unassigned cell**. Zero is a storage marker;
it is not part of the solution domain 1..9.

### Constraint — kufizimi

A constraint is a rule that an assignment must satisfy.

Examples: no repeated digit in a Sudoku row; every golfer appears exactly once
per week; a pair of golfers may meet at most once.

A **hard constraint** must hold for a valid solution. A soft constraint expresses
a preference that could be optimized, such as preferring a particular shift.
Our assignment examples mainly use hard constraints.

A problem expressed as variables, domains and constraints is a **constraint
satisfaction problem (CSP)**. We can solve a CSP using search.

### Representation — reprezentimi

Representation is how we encode an instance or state in code.

Sudoku uses a tuple of nine row tuples. Golfers uses nested lists:

```python
schedule[week][group] = [player_id, player_id, ...]
```

This implementation builds a group by selecting player IDs. In that operational
view, the available choices are unassigned players, IDs 0..n−1. This does not
contradict the mathematical model whose variables assign a group to each player:
it is another representation of the same decisions.

### State — gjendja

A state is all the information needed to describe the current situation.

For Sudoku, it is a partially filled board. For Golfers, it includes completed
weeks, current groups, unassigned players and previously encountered pairs.

A state can be incomplete but consistent. “No rule broken so far” is weaker than
“the problem is solved.”

### Initial state, action and successor

The **initial state** is where the search begins. An **action** makes one choice.
A **successor** is the state produced by that action.

For Sudoku: take a partial board, assign a legal digit to the next empty cell,
and obtain a successor board. For 8-Puzzle: move the blank to an adjacent square.

### Goal test — testi i qëllimit

The goal test asks whether a state is a complete solution.

A Sudoku goal has every cell filled, every clue preserved, and every row, column
and box valid. A board with no duplicates but with empty cells is not a goal.

### Node, edge, path and depth

A **node** is a record in the search tree. It includes a state and may include its
parent, action and depth. An **edge** connects a parent to a successor.
A **path** is a sequence of connected nodes.

**Depth** counts actions from the root, whose depth is zero. If an action fills
one Sudoku blank, a puzzle with e blanks has solution depth e.

The Latin Square implementation can prefill a canonical border. In that mode,
depth counts the remaining assignments, not those fixed cells.

### Branching factor and frontier

The **branching factor b** is the number of children a node can have. Sudoku has
at most nine digit choices at an assignment; constraints usually allow fewer.
It need not be the same at every node.

The **frontier** is the collection of generated states waiting to be explored.
BFS stores it in a queue. A large frontier consumes memory even if no solution
has been found yet.

## 3. Objective function and search landscape

### Objective function — funksioni objektiv

An objective function assigns a number describing how good or bad a candidate is.
In our models, complete candidates are evaluated by constraint conflicts:

- Golfers: count repeated pair meetings beyond their first meeting.
- Sudoku: count duplicate excess across rows, columns and boxes.
- Latin Square: count duplicate excess across rows and columns.

For a unit such as a Sudoku row, a digit appearing three times contributes
`max(0,3−1)=2` duplicate occurrences. Sum these contributions over the relevant
units.

**Zero conflicts is a valid goal only when the candidate is complete and all
other requirements hold.** For example, an all-zero partial Sudoku has no assigned
duplicate digits but is not a solution. Clue preservation also needs its own check.

The solvers mainly search for feasibility: a complete valid assignment. They do
not use the conflict score to rank every candidate in the baseline algorithms.

Golfers has an additional optimization question: maximize the number of weeks.
Finding a valid schedule for a chosen w solves a feasibility instance; proving
that no larger w is possible requires more evidence.

### Search space and landscape — hapësira e kërkimit dhe landscape

The **search space** contains the candidates the search could consider.
A useful way to explain a landscape is:

- **S:** candidate states or complete assignments.
- **N:** allowed transitions between states, such as assigning the next cell.
- **F:** the objective or evaluation defined on candidates.

Our report calculates raw candidate-space sizes and explains constraint pruning.
Those sizes are not the number of valid solutions, the measured number of visited
nodes, or a prediction of seconds needed.

| Problem | Raw complete candidates before constraint checks |
| --- | --- |
| Sudoku with e blanks | 9^e |
| Latin Square of size n | n^(n²) |
| Golfers with g groups of p players, n=g·p | P^w, where P=n! / ((p!)^g · g!) |

Why Sudoku uses 9^e: each of e initially empty cells has nine raw possibilities.
The product is 9 × 9 × … × 9. Rules reject most combinations.

For Golfers, P counts partitions into unordered groups with unordered members.
The factorial corrections avoid counting permutations of the same groups as
different weekly partitions. For four players in two pairs, P=3.

A **leaf count** is different from the size of the whole tree. If every assignment
has nine children, a depth-e tree has `1+9+9²+…+9^e` nodes before pruning, whereas
`9^e` counts its final-depth assignments only.

## 4. The three algorithms, using one small tree

```text
Root
├── A
│   ├── C  (dead end)
│   └── D  (goal)
└── B
    └── E
```

Assume children are considered from left to right.

### DFS — Depth-First Search / kërkimi në thellësi

DFS follows one branch as deeply as possible before trying a different branch.
In this tree, it visits `Root → A → C`, finds a dead end, then tries `D` and stops.

Recursion is a common implementation. Each function call remembers the current
choice while deeper calls explore what follows from it.

### Backtracking — kthimi prapa

Backtracking means undoing a choice after the branch below it fails.

```text
choose a value
record its effects
search deeper
if that branch fails:
    undo the value and its effects
    try the next choice
```

Undoing includes auxiliary data: a Golfers pair tracker must be restored along
with the group membership. Otherwise later branches inherit false restrictions.

`REJECT` and `BACKTRACK` are different. A rejected candidate is not assigned
because it immediately breaks a rule. Backtracking removes a choice that was
assigned earlier but did not lead to a complete solution.

### BFS — Breadth-First Search / kërkimi në gjerësi

BFS explores a level before deeper levels. It uses a **FIFO queue**: first in,
first out. In the example, the dequeue order until the goal is
`Root → A → B → C → D`.

Python's `deque.append()` adds a child at the end; `deque.popleft()` takes the
oldest waiting state. This queue order is what makes the algorithm BFS.

With equal action costs, BFS finds a path with the fewest actions. That does not
mean it always finishes fastest, uses little memory, or finds a unique solution.

### IDDFS — Iterative Deepening Depth-First Search

IDDFS repeats depth-limited DFS with limits 0,1,2,… until it finds a goal.

For the example:

```text
limit 0: visit Root; do not descend
limit 1: explore Root, A, B; do not descend beyond depth 1
limit 2: explore Root, A, C, D; find the goal
```

Each iteration begins a fresh depth-limited search. Repeating shallow work is
intentional. It combines DFS-style memory use with increasing solution depths.

### What “complete” and “optimal” mean

A **complete search algorithm** is guaranteed to find a solution if one exists
under its stated assumptions. This is different from a **complete assignment**,
which simply means every required decision has been filled.

On finite assignment trees, exhaustive DFS can decide feasibility. On cyclic or
infinite trees, DFS needs additional care and may otherwise follow a branch
forever. BFS is complete for finite branching when a solution exists at finite
depth. IDDFS has the same finite-branching/finite-goal-depth condition.

An **optimal** answer is best according to a specified criterion. BFS's shortest
unit-cost path and Golfers' maximum-week schedule are different optimization
criteria. A first feasible Golfers schedule is not automatically maximum-length.

### Complexity — koha dhe memoria

Let b be the branching factor, d a shallowest goal depth, and m the maximum depth.
The usual simplified tree-search bounds are:

| Algorithm | Time | Frontier/stack space | Main tradeoff |
| --- | --- | --- | --- |
| DFS | O(b^m) | O(b·m) | Low memory; can explore a poor branch first |
| BFS | O(b^d) | O(b^d) | Shortest unit-cost path; frontier can become huge |
| IDDFS | O(b^d), for b>1 | O(b·d) | Low memory with repeated shallow work |

These are textbook summaries; exact BFS bounds depend on when goals are checked
and when the next layer is generated. A recursive implementation that generates
children lazily can use less stack storage than these general bounds. Each
problem also stores boards, schedules, constraint sets or partner masks.

“Exponential” means the amount of work can multiply as depth grows. It is not a
fixed conversion from problem size to elapsed time.

## 5. Social Golfers: explain the model and the results

### The model

Parameters: g groups, p players per group, w weeks, n=g·p players.
Player IDs are 0..n−1.

Every week must use every player exactly once, with g groups of exactly p players.
Across all weeks, no unordered player pair may be in the same group twice.

For four players in pairs, a maximum three-week schedule is:

```text
Week 1: [0,1] [2,3]
Week 2: [0,2] [1,3]
Week 3: [0,3] [1,2]
```

All six possible pairs appear once. Reordering `[0,1]` as `[1,0]` does not make
a different pairing.

### What the numeric DFS does

The implementation is [social_golfers.py](../social_golfers.py).

It fixes the first week to consecutive player groups, then fills later groups
with ascending player IDs. It checks whether a candidate has met anyone already
in the group. A legal choice updates partner information; a failed branch undoes
both membership and partner information.

A **bit mask** is an integer used as a compact set. Bit b of `met[a]` records
whether player a has met player b. You do not need to memorize every bit operator
to explain the model, but you should understand that this is a fast pair lookup.

### Why fixing the first week is safe

This is **symmetry breaking**: remove equivalent ways to describe the same
problem. Any possible first-week partition can be renamed into consecutive
player groups. Players have no individual restrictions in this instance, so
renaming them preserves feasibility. This argument would need revisiting if
players had different personal restrictions.

Symmetry breaking is not the same as guessing that a particular schedule works.
It must preserve at least one representative of every relevant solution class.

### Why 32 players cannot play eleven weeks

Each player meets three new partners per week and has only 31 other players.
Therefore `3w ≤ 31`, giving `w ≤ floor(31/3)=10`.

This is an **upper bound**. By itself it does not prove a ten-week schedule exists.
A valid schedule is a **witness** that establishes a lower bound. A ten-week
witness matches the upper bound and proves the maximum is ten.

### The four results you must keep separate

| Evidence | What it establishes |
| --- | --- |
| Numeric coursework DFS experiment | Five complete weeks found; six-week search hit a resource budget |
| Optional constraint-ordered restarted DFS | Seven complete weeks retained in the recorded experiment |
| Optional structure-guided DFS | Nine complete weeks generated and independently validated |
| Separately attributed published schedule | Ten valid weeks, matching the theoretical upper bound |

The enhanced modes are in [golfers_explore.py](../golfers_explore.py). They add
heuristic constraint ordering, forward checking and seeded restarts. Structured
mode also adds mathematically generated finite-field group preferences for the
32-player instance. This is extra structure, not the original uninformed order.
It does not read the published schedule.

A **restart** abandons an unfinished attempt and tries a different branch order.
The random seed makes that order reproducible. It does not train a model or
prove that skipped branches were impossible.

The solver copies each improving complete-week prefix. If it reaches a time or
node budget while targeting ten, it can return nine retained weeks with
`target_reached=false`. This is a valid nine-week schedule, not a ten-week solution.
Even if the UI is stopped, its latest independently validated snapshot can be
exported. See the report for the mathematical construction behind the extra mode.

A particular nine-week schedule may not be extendable by merely adding week ten.
Earlier weeks may need to change. The preferred nine-week construction used here
has this property; it does not make ten weeks impossible in general.

## 6. Sudoku: what you must understand

The solver is [sudoku.py](../sudoku.py).

Decision variables are initially empty cells; domains are 1..9. Initial clues
are fixed. Each row, column and 3×3 box must contain each digit exactly once when
the board is complete.

The solver records empty positions in row-major order. Each queued node contains
an immutable board and its assignment depth. It dequeues the oldest node, assigns
a legal digit to the next empty cell, and enqueues each resulting board. Different
branches keep separate board states.

A **tuple** is immutable: its elements cannot be changed in place. Making a new
row and board for a successor avoids accidentally changing other queued states.

### The assignment's “BFS with Backtracking” wording

The project uses actual FIFO BFS. Invalid branches are rejected and dead-end
boards are discarded while alternatives remain queued. It does not use recursive
DFS assignment/undo for Sudoku. Explain this interpretation honestly; changing
the queue to recursive depth-first exploration would change the algorithm.

### Why BFS can be expensive here

With one assignment per edge, all Sudoku goals have the same depth e, the number
of initial blanks. BFS's shortest-path property gives no shallower-solution
advantage in this representation. It can store many partial boards at once.

A puzzle with 45 blanks has a raw landscape of `9^45`; the solver does not
necessarily visit anything close to that many states because constraints prune
choices. The actual effort depends on clue positions as well as blank count.

### Empty cells, solvability and uniqueness are different

- Finding **a completion** means producing one valid filled board preserving clues.
- **Uniqueness** means exactly one valid completion exists.
- **Practical solvability within a budget** depends on the algorithm and resources.

An entirely empty Sudoku admits completions, but our row-major BFS can exhaust
its frontier budget long before reaching one. Standard uniquely solvable Sudoku
puzzles require at least 17 clues, so the maximum blank count for such puzzles
is 64. A particular 17-clue board is not automatically uniquely solvable.
The source for this bound is linked in [the source notes](SOURCES.md).

Our solver finds one completion; it does not prove uniqueness. Easy, Medium and
Hard are generated demonstration labels, not certified human difficulty ratings.
The puzzles share an underlying completed grid; they are not an independent
benchmark collection of rated puzzles.

## 7. Latin Square: what you must understand

The solver is [latin_square.py](../latin_square.py).

For an n×n board, each cell has domain 1..n. Each number occurs exactly once in
every row and column. Unlike Sudoku, there are no 3×3 box rules.

Example for n=3:

```text
1 2 3
2 3 1
3 1 2
```

IDDFS runs a fresh depth-limited backtracking search at each increasing limit.
Row and column sets quickly reject repeated values. Failed choices are removed
from the board and both sets.

Default mode fixes the first row and column to 1..n by symmetry. This leaves
`(n−1)²` cells to search and a goal depth of `(n−1)²`. Without that reduction,
there are n² free cells and goal depth n².

`--literal-deepening` disables the canonical border for a direct small example.
The optional `--goal-depth-pruning` skips limits known to be too shallow; keep
it off if demonstrating repeated exploration. It is off in the recorded runs.

Every positive n admits a Latin Square: cyclically shift the numbers 1..n for
each row. However, this solver deliberately uses IDDFS to meet the assignment;
it does not simply return that direct construction. Existence for large n does
not mean IDDFS will finish quickly for large n.

## 8. The three search trees

Implementation: [problems.py](../search_trees/problems.py) and
[generate.py](../search_trees/generate.py). Output:
[readable trees](../results/search-trees.md).

### 8-Puzzle

State: the positions of eight tiles and the blank, marked 0. The blank can move
up, down, left or right if the move stays inside the board.

Our start and goal are:

```text
Start        Goal
1 2 3        1 2 3
4 5 6        4 5 6
0 7 8        7 8 0
```

Moving the blank Right, Right reaches the goal in two actions. The default tree
is truncated at depth three; it does not show every reachable puzzle state.

### Missionaries and Cannibals

State: `(missionaries_left, cannibals_left, boat_bank)`, with boat 0=left, 1=right.
There are three missionaries and three cannibals; the boat carries one or two
people. Everyone starts left and must reach the right bank.

On either bank, if missionaries are present, cannibals may not outnumber them.
Passengers must be on the departure bank, and the boat cannot move empty.
The first BFS solution has eleven crossings. Each crossing is an edge, not an
entire round trip.

### Rotating Workforce Scheduling

The brief does not prescribe staffing numbers or detailed rules, so the report
states an explicit educational instance: three workers and six repeating days.
D=Day shift, N=Night shift, O=Off.

Each day needs one D, one N and one O. Each worker gets two of each per cycle,
works at most two consecutive days, and cannot go from N to D on consecutive
days. Rest rules include the last-to-first-day cycle boundary.

The state is a prefix of one base pattern. Other workers follow shifted copies:
`base[(day−2·worker) mod 6]`, with zero-based worker/day indices. A legal example
is the base `D,N,O,D,N,O`.

These are chosen model assumptions, not unstated rules taken from the assignment.

### Tree versus graph, repetition and pruning

A tree node has one parent. A state graph can contain cycles or reach the same
state through several paths. Moving an 8-Puzzle blank up and then down can
return to the original board.

Our generator expands each distinct state once and shows further occurrences
as **repeated-state leaves** referring to the first node. This is a BFS spanning
tree with explicit reference leaves, not a complete infinite unfolding of cycles.

**Pruning** means avoiding a branch that cannot help under the stated rules.
Rejecting a move outside the board is pruning by legality. Rejecting a Golfers
partial group whose remaining player cannot obtain enough partners is another
necessary-condition check. Merely being slow is not a logical pruning proof.

## 9. Understand what the UI and measurements mean

Run commands from the project folder containing `main.py`.

```sh
python3 ui_server.py
```

The browser connects to a Python server on your computer. `ui_server.py` serves
the interface, and `demo_runner.py` runs an experiment in a separate process.
The server streams real events to the browser. Stopping a run terminates that
process; closing the server requires Ctrl+C in its terminal.

Single-demonstration mode can show detailed traces and slow the display. Measure
limits mode disables tracing and compares several input values with a budget
for each trial and an overall budget.

| Display or field | Meaning |
| --- | --- |
| `expanded_nodes` | Work counted by that implementation: BFS dequeues boards; DFS/IDDFS count entered search calls |
| `backtracks` | Counted undo operations after failed choices |
| `peak_frontier` | Largest number of waiting queue entries, not bytes of RAM |
| `max_depth` | Deepest assignment depth reached, with the problem's stated convention |
| `elapsed_seconds` | Measured solver time; traced runs include trace overhead and deliberate pauses |
| Median successful time | Middle duration of successful trials; unfinished trials are excluded |
| Budget stop | A node, time or frontier cap interrupted search |
| Largest observed success | Biggest tested value with a success in this experiment, not a general maximum |
| `target_reached` | Whether the requested week count was achieved, not merely a shorter prefix |

Node-count conventions differ between algorithms. Do not treat 100 DFS calls
and 100 BFS dequeues as identical units of CPU work. Timings also vary with
hardware, implementation and other activity on the computer.

A benchmark may test 25,35,45,55,65 blanks. Success at 45 and budget stops at 55
and 65 do not prove a threshold at 45: values between them and many other puzzle
arrangements were not tested. Generated benchmark Sudokus admit completions;
a resource stop measures this BFS implementation's difficulty reaching them.

For search-tree benchmarking, completing the requested depth budget and finding
a goal are separate results. At depth zero, exploring the root can finish within
the budget while finding no solution.

## 10. Interpret termination correctly

| Outcome | Safe conclusion |
| --- | --- |
| Solved and independently validated | The returned complete candidate satisfies the checked rules |
| A valid partial Golfers prefix is retained | That many complete weeks work; the larger target may remain unresolved |
| Exhaustive search fails | No solution exists for this instance under the model and sound pruning |
| Mathematical upper bound is exceeded | The target is impossible by the bound, without searching every candidate |
| Node/time/frontier limit reached | The search did not finish; no infeasibility conclusion follows |
| No goal in a truncated tree | No goal was found within the chosen exploration limits |

To prove a maximum, combine a feasible witness with an upper bound that matches
it. Five, seven or nine feasible Golfers weeks are not a proof that ten is
impossible. The separately checked ten-week reference matches the upper bound.

## 11. Know the files and how to check the project

| File or folder | Role |
| --- | --- |
| `main.py` | CLI entry point that dispatches to a chosen task |
| `social_golfers.py` | Original numeric DFS and Golfers CLI |
| `golfers_explore.py` | Optional enhanced DFS, restarts and best-prefix retention |
| `sudoku.py` | Actual FIFO BFS solver |
| `latin_square.py` | IDDFS and depth-limited backtracking |
| `search_trees/` | Chosen problem instances and tree construction |
| `validate_*.py` | Independent checks of schedules, grids or solution paths |
| `benchmarks.py` | Seeded parameter sweeps and measurement summaries |
| `data/` | Example puzzles and the attributed published golf witness |
| `results/` | Saved measured outputs and readable trees |
| `tests/` | Automated checks, including failure cases and corrupted outputs |
| `reproduce.py` | Regenerate outputs and run verification/tests |
| `verify_results.py` | Check saved outputs without repeating the searches |
| `ui_server.py`, `demo_runner.py`, `ui/` | Local browser demonstration |
| `report.md`, `docs/SOURCES.md` | Technical explanation, measurements, attribution and assumptions |

An **independent validator** reconstructs the rules from the output rather than
trusting the solver's internal tracking structures. For example, the Golfers
validator counts pairs from the returned schedule instead of inspecting the
DFS bit masks. A bug in pair-mask undo could therefore be caught by validation.

A **test** checks expected behavior. We test more than successful examples:
invalid inputs, contradictory clues, impossible instances, limits, restoration
of search state and rejection of deliberately corrupted outputs.

```sh
python3 -m unittest discover -s tests -v
python3 verify_results.py
```

The current suite has 39 tests. To regenerate all measurements as well:

```sh
python3 reproduce.py
```

Regeneration updates files in `results/`; changed timing values are normal.
A passing validator is evidence of validity for its checked constraints, not a
guarantee that an instructor agrees with every modelling assumption.

## 12. A practical learning and presentation sequence

Start small enough to predict the next step before running the program.

1. Draw the four-player, three-week Golfers example by hand. List every pair.
2. Run the small DFS example below and distinguish rejection from backtracking.
3. Draw a small abstract tree and write the DFS, BFS and IDDFS visit orders.
4. Follow Easy Sudoku's dequeue/enqueue events; explain why queued boards are separate.
5. Run a 2×2 Latin Square with literal deepening; explain every depth limit.
6. Follow the two-move 8-Puzzle tree and one repeated-state reference.
7. Show a budget-stopped run and explain why it is not an impossibility proof.
8. Present enhanced Golfers strategies separately from the baseline and published witness.

Useful demonstration commands:

```sh
python3 main.py golfers --groups 3 --players-per-group 2 --weeks 5 --trace
python3 main.py sudoku --difficulty easy
python3 main.py latin --size 2 --literal-deepening
python3 main.py trees --problem 8-puzzle
python3 main.py golfers --strategy structured --weeks 9
```

In the UI you can slow the trace, edit Sudoku clues and stop a run. Turn trace
delays off when discussing measured performance. For Golfers' larger search,
Push 32 players selects the explicitly enhanced strategy and preserves best
complete schedules while searching toward ten.

A short opening explanation you can adapt:

> This assignment compares three search orders on constraint problems. I model
> decisions as variables with domains, define the constraints and goal, and then
> explore valid successors using DFS, BFS or IDDFS. The interface shows actual
> execution events. Independent validators check returned solutions. I distinguish
> feasibility, measured performance and mathematical optimality, and label the
> additional Golfers search modes separately from the baseline algorithm.

## 13. Practice questions

Try answering these without looking at the code or the answer key.

1. What is the difference between a Sudoku variable, its domain and a board state?
2. Is zero in the Sudoku solution domain? Why is it stored in the board?
3. Why is a partial board with zero conflicts not necessarily a solution?
4. What makes the Sudoku solver BFS rather than DFS?
5. What exactly must Golfers backtracking undo?
6. Why does BFS not gain a shallower-solution advantage in our Sudoku model?
7. Why does fixing Latin Square's border change the search depth?
8. Does a frontier limit prove that a 55-blank Sudoku is unsolvable?
9. What proves that eleven Golfers weeks are impossible? What proves ten possible?
10. What is the difference between the nine-week enhanced result and the published ten-week result?
11. Why are repeated states shown as reference leaves in the generated trees?
12. Why can two puzzles with the same number of blanks have different runtimes?

## 14. Answer key

1. A variable is a cell's digit decision; its domain is 1..9; a state is a whole
   partial board containing many assigned and unassigned cells.
2. No. Zero is an unassigned marker, not a legal digit in a completed Sudoku.
3. Empty decisions still need values, and requirements such as fixed clues must
   also hold. A zero conflict score on partial data is insufficient.
4. It expands the oldest queued board using FIFO order rather than following a
   recursive branch to its end.
5. Membership and any recorded pair information added by that choice. Undoing
   only one of these would corrupt later search branches.
6. Every goal requires filling all e initial blanks, so all goals have depth e.
7. The fixed border is assigned before search, leaving (n−1)² free cells instead
   of n². Depth counts assignments made by the search.
8. No. It proves only that the selected queue budget was reached. Our generated
   benchmark boards admit completions by construction.
9. A player has 31 possible partners and needs three new ones per week, so at
   most ten weeks fit. The independently validated ten-week witness proves
   attainability; together these facts prove the maximum.
10. Nine is generated locally by an explicitly structure-guided extra mode.
    Ten is a separately attributed published witness; it was not found by our DFS.
11. Different paths can reach the same state. References preserve the edges while
    avoiding repeated expansion and cycles.
12. The placement and values of clues change legal choices and dead ends; blank
    count describes only one aspect of the input.

