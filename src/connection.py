"""Connections (the edges of the graph) between two zones."""


class Connection:
    """A bidirectional link between two zones and the drones on it.

    Attributes:
        zone_a: First zone name, as written in the map.
        zone_b: Second zone name, as written in the map.
        max_link_capacity: How many drones may use the link in one turn.
        occupants: IDs of the drones using the link this turn.
    """
    def __init__(
            self,
            zone_a: str,
            zone_b: str,
            max_link_capacity: int = 1
    ) -> None:
        """Create a connection.

        Raises:
            ValueError: max_link_capacity is less than 1, or both ends are
                the same zone.
        """
        if zone_a == zone_b:
            raise ValueError(f"Connection '{zone_a}-{zone_b}' links a zone "
                             "to itself")
        if max_link_capacity < 1:
            raise ValueError(
                f"max_link_capacity must be a positive integer, "
                f"got {max_link_capacity}"
            )
        self.zone_a = zone_a
        self.zone_b = zone_b
        self.max_link_capacity = max_link_capacity
        self.occupants: set[str] = set()

    @property
    def endpoints(self) -> frozenset[str]:
        """The two zone names, unordered, so a-b equals b-a."""
        return frozenset((self.zone_a, self.zone_b))

    @property
    def name(self) -> str:
        """The name used in the output: ``<zone_a>-<zone_b>``."""
        return f"{self.zone_a}-{self.zone_b}"

    def other_end(self, zone_name: str) -> str:
        """Return the zone at the other end from ``zone_name``.

        Raises:
            ValueError: ``zone_name`` is not an endpoint of this connection.
        """
        if zone_name == self.zone_a:
            return self.zone_b
        if zone_name == self.zone_b:
            return self.zone_a
        raise ValueError(
            f"'{zone_name}' is not an endpoint of connection {self.name}"
        )

    def has_capacity(self) -> bool:
        """Return True if one more drone can use the link this turn."""
        return len(self.occupants) < self.max_link_capacity

    def add_drone(self, drone_id: str) -> None:
        """Put a drone on the link.

        Raises:
            ValueError: The link is already full this turn.
        """
        if not self.has_capacity():
            raise ValueError(
                f"Connection '{self.name}' is at capacity "
                f"({self.max_link_capacity})"
            )
        self.occupants.add(drone_id)

    def remove_drone(self, drone_id: str) -> None:
        """Take a drone off the link (no error if it is not there)."""
        self.occupants.discard(drone_id)
