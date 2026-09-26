"""+++"""

import sys

from drones.network import Network

_COLOR_CODES: dict[str, int] = {
    "red": 196, "green": 46, "blue": 39, "yellow": 226, "cyan": 51,
    "magenta": 201, "orange": 208, "purple": 129, "brown": 130,
    "gold": 220, "maroon": 88, "crimson": 161, "darkred": 124,
    "lime": 118, "violet": 177, "pink": 213, "white": 15,
    "grey": 245, "black": 240,
}


def paint(text: str, color: str | None) -> str:
    """+++"""
    code = _COLOR_CODES.get((color or "").lower())
    if code is None:
        return text
    return f"\033[38;5;{code}m{text}\033[0m"


def _paint_move(network: Network, token: str) -> str:
    """+++"""
    destination = token.split("-")[-1]
    zone = network.zones.get(destination)
    return paint(token, zone.color if zone else None)


def _zone_states(network: Network, counts: dict[str, int]) -> str:
    """+++"""
    parts: list[str] = []
    for name, zone in network.zones.items():
        count = counts.get(name, 0)
        if count == 0:
            continue
        is_terminal = name in (network.start_zone, network.end_zone)
        label = f"{name}:{count}" if is_terminal \
            else f"{name}({count}/{zone.max_drones})"
        parts.append(paint(label, zone.color))
    return "  ".join(parts)


def render(
        network: Network,
        turn_lines: list[str],
        turn_states: list[dict[str, int]],
) -> None:
    """+++"""
    for number, (line, counts) in enumerate(
            zip(turn_lines, turn_states), start=1
    ):
        moves = " ".join(_paint_move(network, t) for t in line.split())
        print(f"Turn {number}: {moves}", file=sys.stderr)
        print(f"    Zones: {_zone_states(network, counts)}", file=sys.stderr)
