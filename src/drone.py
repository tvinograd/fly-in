"""A single drone and its progress along its path."""

from typing import Optional


class Drone:
    """A drone following a fixed path from the start to the end zone.

    Attributes:
        drone_id: Name used in the output, e.g. ``D1``.
        path: Zone names from the start to the end.
        position_index: Index in ``path`` of the zone the drone is in (or
            has just left, while in transit).
        in_transit: True while flying toward a restricted zone.
        transit_turns_remaining: Turns left before landing.
    """
    def __init__(self, drone_id: str, path: list[str]) -> None:
        """Create a drone at the first zone of its path.

        Raises:
            ValueError: The path is empty.
        """
        if not path:
            raise ValueError(f"Drone {drone_id} was given an empty path")
        self.drone_id = drone_id
        self.path = path
        self.position_index = 0
        self.in_transit = False
        self.transit_turns_remaining = 0

    @property
    def current_zone(self) -> str:
        """The zone the drone is in (or has just left, while in transit)."""
        return self.path[self.position_index]

    @property
    def next_zone(self) -> Optional[str]:
        """The next zone on the path, or None once delivered."""
        if self.is_delivered:
            return None
        return self.path[self.position_index + 1]

    @property
    def is_delivered(self) -> bool:
        """True once the drone has reached the last zone of its path."""
        return self.position_index == len(self.path) - 1

    def move_to_next_zone(self) -> None:
        """Advance one zone along the path.

        Raises:
            ValueError: The drone is already delivered.
        """
        if self.is_delivered:
            raise ValueError(f"Drone {self.drone_id} is already delivered")
        self.position_index += 1

    def begin_transit(self, turns: int) -> None:
        """Take off toward a restricted zone.

        Args:
            turns: Turns still to fly after the take-off turn (1 for a
                restricted zone, which takes 2 turns in total).

        Raises:
            ValueError: The drone is already in transit.
        """
        if self.in_transit:
            raise ValueError(f"Drone '{self.drone_id}' is already mid-transit")
        self.in_transit = True
        self.transit_turns_remaining = turns

    def advance_transit(self) -> bool:
        """Spend one turn of the flight.

        Returns:
            True if the drone landed in its next zone this turn.

        Raises:
            ValueError: The drone is not in transit.
        """
        if not self.in_transit:
            raise ValueError(f"Drone '{self.drone_id}' is not mid-transit")
        self.transit_turns_remaining -= 1
        if self.transit_turns_remaining <= 0:
            self.position_index += 1
            self.in_transit = False
            return True
        return False
