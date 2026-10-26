"""Colored terminal view of the simulation, written to stderr."""

import sys

from drones.network import Network


class Display:
    """Prints the simulation turn by turn with the zone colors of the map."""

    _COLOR_CODES: dict[str, int] = {
        "red": 196, "green": 46, "blue": 39, "yellow": 226, "cyan": 51,
        "magenta": 201, "orange": 208, "purple": 129, "brown": 130,
        "gold": 220, "maroon": 88, "crimson": 161, "darkred": 124,
        "lime": 118, "violet": 177, "pink": 213, "white": 15,
        "grey": 245, "gray": 245, "black": 240
    }

    @staticmethod
    def paint(text: str, color: str | None) -> str:
        """Wrap text in a 256-color ANSI code.

        Args:
            text: Text to color.
            color: Color name from the map, or None.

        Returns:
            The colored text, or the text unchanged if the color is unknown.
        """
        code = Display._COLOR_CODES.get((color or "").lower())
        if code is None:
            return text
        return f"\033[38;5;{code}m{text}\033[0m"

    @staticmethod
    def _paint_move(network: Network, token: str) -> str:
        """Color an output token with the color of its destination zone."""
        destination = token.split("-")[-1]
        zone = network.zones.get(destination)
        return Display.paint(token, zone.color if zone else None)

    @staticmethod
    def _zone_states(network: Network, counts: dict[str, int]) -> str:
        """Describe the occupied zones, e.g. ``bottleneck(1/2)``.

        Args:
            network: The network, for capacities and start/end colors.
            counts: Number of drones per zone after one turn.

        Returns:
            The occupied zones, separated by two spaces.
        """
        parts: list[str] = []
        for name, zone in network.zones.items():
            count = counts.get(name, 0)
            if count == 0:
                continue
            is_terminal = name in (network.start_zone, network.end_zone)
            if is_terminal:
                label = Display.paint(f"{name}:{count}", zone.color)
            else:
                label = f"{name}({count}/{zone.max_drones})"
            parts.append(label)
        return "  ".join(parts)

    @staticmethod
    def render(
            network: Network,
            turn_lines: list[str],
            turn_states: list[dict[str, int]],
    ) -> None:
        """Print each turn's moves and the occupied zones to stderr.

        Args:
            network: The network, for colors and capacities.
            turn_lines: The output lines of the simulation.
            turn_states: Number of drones per zone after each turn.
        """
        for number, (line, counts) in enumerate(
                zip(turn_lines, turn_states), start=1
        ):
            moves = " ".join(
                Display._paint_move(network, t) for t in line.split()
            )
            zones = Display._zone_states(network, counts)
            print(f"Turn {number}: {moves}", file=sys.stderr)
            print(f"    Zones: {zones}", file=sys.stderr)
