"""Zones (the nodes of the graph) and their types."""

from enum import Enum
from typing import Optional


class ZoneType(Enum):
    """The four zone types allowed in the ``zone=`` metadata."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    @property
    def movement_cost(self) -> int:
        """Turns needed to move into a zone of this type.

        Restricted costs 2, every other type 1. Priority also costs 1: the
        pathfinder prefers it on ties instead of making it cheaper. Blocked
        zones are never entered, so their cost is never used.
        """
        if self is ZoneType.RESTRICTED:
            return 2
        return 1


class Zone:
    """A node of the network and the drones currently inside it.

    Attributes:
        name: Unique zone name.
        x: X coordinate.
        y: Y coordinate.
        zone_type: Type of the zone, which sets the movement cost.
        max_drones: How many drones may be inside at the same time.
        color: Display color, or None.
        occupants: IDs of the drones inside, or flying in toward this
            restricted zone.
    """
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        zone_type: ZoneType = ZoneType.NORMAL,
        max_drones: int = 1,
        color: Optional[str] = None,
    ) -> None:
        """Create a zone; the arguments are described in the class docstring.

        Raises:
            ValueError: max_drones is less than 1.
        """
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
        """Return True if drones may never enter this zone."""
        return self.zone_type is ZoneType.BLOCKED

    def has_capacity(self) -> bool:
        """Return True if one more drone fits in this zone."""
        return len(self.occupants) < self.max_drones

    def add_drone(self, drone_id: str) -> None:
        """Put a drone in this zone.

        Raises:
            ValueError: The zone is already full.
        """
        if not self.has_capacity():
            raise ValueError(
                f"Zone '{self.name}' is at capacity ({self.max_drones})"
            )
        self.occupants.add(drone_id)

    def remove_drone(self, drone_id: str) -> None:
        """Take a drone out of this zone (no error if it is not there)."""
        self.occupants.discard(drone_id)
