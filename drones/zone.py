"""+++"""

from enum import Enum
from typing import Optional


class ZoneType(Enum):
    """+++"""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    @property
    def movement_cost(self) -> int:
        """+++"""
        if self is ZoneType.RESTRICTED:
            return 2
        return 1


class Zone:
    """+++"""
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        zone_type: ZoneType = ZoneType.NORMAL,
        max_drones: int = 1,
        color: Optional[str] = None,
    ) -> None:
        """+++"""
        if max_drones < 1:
            raise ValueError(
                f"max_drones must be a positive integer, got {max_drones}"
            )
        self.name = name
        self.x = x
        self.y = y
        self.zone_type = zone_type
        self.max_drones = max_drones
        self.color = color
        self.occupants: set[str] = set()

    def is_blocked(self) -> bool:
        """+++"""
        return self.zone_type is ZoneType.BLOCKED

    def has_capacity(self) -> bool:
        """+++"""
        return len(self.occupants) < self.max_drones

    def add_drone(self, drone_id: str) -> None:
        """+++"""
        if not self.has_capacity():
            raise ValueError(
                f"Zone '{self.name}' is at capacity ({self.max_drones})"
            )
        self.occupants.add(drone_id)

    def remove_drone(self, drone_id: str) -> None:
        """+++"""
        self.occupants.discard(drone_id)
