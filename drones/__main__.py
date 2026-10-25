"""Entry point: ``python3 -m drones <map_file>``.

Parses the map, plans the drone paths, runs the simulation and prints one
line per turn on stdout. When stderr is a terminal, a colored turn-by-turn
view is also printed there.
"""
import sys

from drones.parser import ParseError, Parser
from drones.pathfinder import PathFinder
from drones.simulator import Simulator
from drones.display import Display


def main() -> None:
    """Run the whole program for the map given on the command line.

    Every expected error (unreadable file, invalid map, no path, deadlock) is
    printed to stderr and the program exits with status 1.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 -m drones <map_file>", file=sys.stderr)
        sys.exit(1)

    map_file = sys.argv[1]

    try:
        network, nb_drones = Parser.parse(map_file)
    except OSError as e:
        print(f"Error: cannot read '{map_file}': {e.strerror}",
              file=sys.stderr)
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"Error: '{map_file}' is not a valid text file",
              file=sys.stderr)
        sys.exit(1)
    except ParseError as e:
        print(f"Error parsing map file: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        paths = PathFinder.find_paths(network, nb_drones)
    except ValueError as error:
        print(f"Error computing path: {error}", file=sys.stderr)
        sys.exit(1)

    drone_paths = PathFinder.assign_paths(network, paths, nb_drones)
    simulator = Simulator(network, drone_paths)
    try:
        turn_lines = simulator.run()
    except RuntimeError as error:
        print(f"Simulation error: {error}", file=sys.stderr)
        sys.exit(1)

    for line in turn_lines:
        print(line)

    if sys.stderr.isatty():
        print(file=sys.stderr)
        print("Visual Representation:", file=sys.stderr)
        Display.render(network, turn_lines, simulator.turn_states)


if __name__ == "__main__":
    main()
