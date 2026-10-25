"""+++"""
import sys

from drones.parser import ParseError, Parser
from drones.pathfinder import PathFinder
from drones.simulator import Simulator
from drones.display import render


def main() -> None:
    """+++"""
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
        path = PathFinder.find_shortest_path(network)
    except ValueError as error:
        print(f"Error computing path: {error}", file=sys.stderr)
        sys.exit(1)

    simulator = Simulator(network, path, nb_drones)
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
        render(network, turn_lines, simulator.turn_states)


if __name__ == "__main__":
    main()
