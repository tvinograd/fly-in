"""The graph of zones and connections."""

from typing import Optional

from drones.connection import Connection
from drones.zone import Zone


class Network:
    """All zones and connections of a map, plus the start and end zones."""
    def __init__(self) -> None:
        """Create an empty network."""
        self.zones: dict[str, Zone] = {}
        self.connections: list[Connection] = []
        self.start_zone: Optional[str] = None
        self.end_zone: Optional[str] = None

    def add_zone(
        self, zone: Zone, is_start: bool = False, is_end: bool = False
    ) -> None:
        """Add a zone, optionally marking it as the start or the end.

        Args:
            zone: The zone to add.
            is_start: True for the ``start_hub`` zone.
            is_end: True for the ``end_hub`` zone.

        Raises:
            ValueError: The name is already used, or a second start or end
                zone is defined.
        """
        if zone.name in self.zones:
            raise ValueError(f"Duplicate zone name: '{zone.name}'")
        if is_start:
            if self.start_zone is not None:
                raise ValueError(
                    "A start zone is already defined: "
                    f"'{self.start_zone}'"
                )
            self.start_zone = zone.name
        if is_end:
            if self.end_zone is not None:
                raise ValueError(
                    f"An end zone is already defined: '{self.end_zone}'"
                )
            self.end_zone = zone.name
        self.zones[zone.name] = zone

    def add_connection(self, connection: Connection) -> None:
        """Add a bidirectional connection.

        Args:
            connection: The connection to add.

        Raises:
            ValueError: An endpoint is not a defined zone, or the same two
                zones are already connected (a-b and b-a count as the same).
        """
        # Check if two endpoints exist
        for zone_name in (connection.zone_a, connection.zone_b):
            if zone_name not in self.zones:
                raise ValueError(
                    f"Connection '{connection.name}' references "
                    f"undefined zone '{zone_name}'"
                )
        # Check if an equivalent connection exists
        for existing in self.connections:
            if existing.endpoints == connection.endpoints:
                raise ValueError(
                    f"Duplicate connection: '{connection.name}' is "
                    f"equivalent to existing '{existing.name}'"
                )
        self.connections.append(connection)

    def get_zone(self, name: str) -> Zone:
        """Return the zone with this name.

        Raises:
            ValueError: No zone has this name.
        """
        if name not in self.zones:
            raise ValueError(f"No such zone: '{name}'")
        return self.zones[name]

    def get_neighbors(self, zone_name: str) -> list[tuple[str, Connection]]:
        """List the zones connected to ``zone_name``.

        Args:
            zone_name: The zone to look around.

        Returns:
            One (neighbor name, connection) pair per connection.
        """
        result: list[tuple[str, Connection]] = []
        for connection in self.connections:
            if zone_name in (connection.zone_a, connection.zone_b):
                result.append(
                    (connection.other_end(zone_name), connection)
                )
        return result

    def validate(self) -> None:
        """Check that a start and an end zone were defined.

        Raises:
            ValueError: The start or the end zone is missing.
        """
        if self.start_zone is None:
            raise ValueError("Network has no start zone defined")
        if self.end_zone is None:
            raise ValueError("Network has no end zone defined")
