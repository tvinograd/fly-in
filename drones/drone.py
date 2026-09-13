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

# Include transit logic
