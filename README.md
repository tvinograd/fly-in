*This project has been created as part of the 42 curriculum by tvinogra.*

# Fly-in

## Description

Fly-in routes a fleet of drones from a start zone to an end zone through a graph of connected zones, in as few simulation turns as possible. It respects zone types (normal, priority, restricted, blocked), zone capacity (`max_drones`) and connection capacity (`max_link_capacity`).

The program reads a map file, plans the paths, simulates the flight turn by turn and prints the moves of each turn, for example:

```
D1-roof1 D2-corridorA
D1-roof2 D2-tunnelB
D1-goal D2-goal
```

A drone flying toward a restricted zone (2 turns) appears as `D<ID>-<connection>` on the first turn.

## Instructions

Requires Python 3.10+. No runtime dependencies. `flake8` and `mypy` are only needed for linting.

```
make install                      # create .venv, install flake8 + mypy
make run                          # default map: maps/easy/01_linear_path.txt
make run MAP=maps/hard/02_capacity_hell.txt
python3 -m drones <map_file>      # same, without make
make debug                        # run under pdb
make lint                         # flake8 + mypy
make clean                        # remove caches
```

Invalid maps stop the program with a clear message on stderr (line number and cause) and exit status 1.

## Algorithm

1. **Shortest path (Dijkstra).** Moving into a zone costs 1 turn, or 2 for a restricted zone. Blocked zones are skipped. The distance is the pair `(turns, -priority zones)`: fewer turns always wins, and on equal turns the path through more priority zones wins.
2. **Several paths.** Dijkstra is run again with the zones of the paths already found forbidden, until no path is left (or there is one per drone). The paths share only the start and end zones, so drones on different paths never block each other and cannot deadlock.
3. **Assigning drones.** Drones on one path leave one turn apart, so the k-th drone on a path arrives at about `cost + k`. Each drone takes the path where it would arrive earliest. A longer path is used only when queueing on the shorter one would be slower.
4. **Simulation.** Each turn, every drone tries its next move. It moves only if the destination zone and the connection have room, otherwise it waits. A drone leaving a zone frees it for the drone behind it in the same turn. The start and end zones have no capacity limit. A restricted zone is reserved when the drone takes off, so it always lands the next turn.

Complexity: one Dijkstra run is O(V·E) here (neighbors are found by scanning the connection list), repeated at most once per path. A simulation turn is O(N·E) for N drones. Paths are computed once and never recalculated.

Limitations: each path is the best one left after removing earlier ones, not a globally optimal set, and a direct start-end connection is used as the only path.

### Results

| Map | Drones | Turns | Target |
|---|---|---|---|
| easy/01_linear_path | 2 | 4 | ≤ 6 |
| easy/02_simple_fork | 3 | 5 | ≤ 6 |
| easy/03_basic_capacity | 4 | 6 | ≤ 8 |
| medium/01_dead_end_trap | 5 | 8 | ≤ 15 |
| medium/02_circular_loop | 6 | 16 | ≤ 20 |
| medium/03_priority_puzzle | 4 | 7 | ≤ 12 |
| hard/01_maze_nightmare | 8 | 14 | ≤ 45 |
| hard/02_capacity_hell | 12 | 18 | ≤ 60 |
| hard/03_ultimate_challenge | 15 | 26 | ≤ 35 |
| challenger/01_the_impossible_dream | 25 | 67 | record 45 (optional) |

## Visual representation

When stderr is a terminal, the program prints a colored turn-by-turn view on stderr after the normal output (stdout stays in the required format):

```
Turn 2: D1-waiting_area1 D2-gate1
    Zones: start:10  gate1(1/1)  waiting_area1(1/4)
```

Each move is colored with its destination zone's `color`, and each occupied zone shows its drones against its capacity. This makes bottlenecks and waiting drones visible at a glance.

## Resources

- Dijkstra's algorithm: https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm
- Python `heapq`: https://docs.python.org/3/library/heapq.html
- ANSI color codes: https://en.wikipedia.org/wiki/ANSI_escape_code
- PEP 257 and the Google Python style guide (docstrings)

**AI usage.** Claude was used to audit the code against the subject, and to help write docstrings and README.
