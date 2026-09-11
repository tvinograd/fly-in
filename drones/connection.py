"""+++"""


class Connection:
    """+++"""
    def __init__(
            self,
            zone_a: str,
            zone_b: str,
            max_link_capacity: int = 1
    ) -> None:
        """+++"""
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
        """+++"""
        return frozenset((self.zone_a, self.zone_b))

    @property
    def name(self) -> str:
        """+++"""
        return f"{self.zone_a}-{self.zone_b}"

    def other_end(self, zone_name: str) -> str:
        """+++"""
        if zone_name == self.zone_a:
            return self.zone_b
        if zone_name == self.zone_b:
            return self.zone_a
        raise ValueError(
            f"'{zone_name}' is not an endpoint of connection {self.name}"
        )

    def has_capacity(self) -> bool:
        """+++"""
        return len(self.occupants) < self.max_link_capacity

    def add_drone(self, drone_id: str) -> None:
        """+++"""
        if not self.has_capacity():
            raise ValueError(
                f"Connection '{self.name}' is at capacity "
                f"({self.max_link_capacity})"
            )
        self.occupants.add(drone_id)

    def remove_drone(self, drone_id: str) -> None:
        """+++"""
        self.occupants.discard(drone_id)
