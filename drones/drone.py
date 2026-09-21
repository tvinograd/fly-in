"""+++"""

from typing import Optional


class Drone:
    """+++"""
    def __init__(self, drone_id: str, path: list[str]) -> None:
        """+++"""
        if not path:
            raise ValueError(f"Drone {drone_id} was given an empty path")
        self.drone_id = drone_id
        self.path = path
        self.position_index = 0
        self.in_transit = False
        self.transit_turns_remaining = 0

    @property
    def current_zone(self) -> str:
        """+++"""
        return self.path[self.position_index]

    @property
    def next_zone(self) -> Optional[str]:
        """+++"""
        if self.is_delivered:
            return None
        return self.path[self.position_index + 1]

    @property
    def is_delivered(self) -> bool:
        """+++"""
        return self.position_index == len(self.path) - 1

    def move_to_next_zone(self) -> None:
        """+++"""
        if self.is_delivered:
            raise ValueError(f"Drone {self.drone_id} is already delivered")
        self.position_index += 1

    def begin_transit(self, turns: int) -> None:
        if self.in_transit:
            raise ValueError(f"Drone '{self.drone_id}' is already mid-transit")
        self.in_transit = True
        self.transit_turns_remaining = turns

    def advance_transit(self) -> bool:
        if not self.in_transit:
            raise ValueError(f"Drone '{self.drone_id}' is not mid-transit")
        self.transit_turns_remaining -= 1
        if self.transit_turns_remaining <= 0:
            self.position_index += 1
            self.in_transit = False
            return True
        return False
