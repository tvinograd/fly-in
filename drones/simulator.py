"""Turn-by-turn simulation that enforces the movement rules."""

from drones.connection import Connection
from drones.drone import Drone
from drones.network import Network
from drones.zone import Zone, ZoneType


class Simulator:
    """Moves drones along their paths one turn at a time.

    Each turn, every drone tries its next move. A move happens only if the
    destination zone and the connection have room; otherwise the drone waits.
    The start and end zones have no capacity limit. Drones are processed in
    ID order, so a drone leaving a zone frees it for the drone behind it in
    the same turn.

    Attributes:
        network: The network being simulated.
        drones: All drones, D1 first.
        turn_states: Number of drones per zone after each turn, for the
            display.
    """
    def __init__(
            self, network: Network, drone_paths: list[list[str]]
    ):
        """Create one drone per path, all in the start zone.

        Args:
            network: The parsed network.
            drone_paths: One path per drone, D1 first.
        """
        self.network = network
        self.drones = [
            Drone(f"D{i + 1}", path) for i, path in enumerate(drone_paths)
        ]
        self._transit_connections: dict[str, Connection] = {}
        self.turn_states: list[dict[str, int]] = []

    def run(self) -> list[str]:
        """Run the simulation until every drone is delivered.

        Returns:
            One output line per turn, e.g. ``D1-roof1 D2-corridorA``.

        Raises:
            RuntimeError: No drone could move during a turn (deadlock).
        """
        start_zone_name = self.network.start_zone
        end_zone_name = self.network.end_zone
        assert start_zone_name is not None and end_zone_name is not None

        turn_lines: list[str] = []

        while not all(drone.is_delivered for drone in self.drones):
            for connection in self.network.connections:
                connection.occupants.clear()

            # Re-add mid-transit drones to their connections
            for drone in self.drones:
                if drone.in_transit:
                    connection = self._transit_connections[drone.drone_id]
                    connection.add_drone(drone.drone_id)

            moves_this_turn: list[str] = []
            for drone in self.drones:
                if drone.is_delivered:
                    continue

                if drone.in_transit:
                    token = self._advance_transit(drone)
                    if token is not None:
                        moves_this_turn.append(token)
                    continue

                token = self._try_start_move(
                    drone, start_zone_name, end_zone_name
                )
                if token is not None:
                    moves_this_turn.append(token)

            if not moves_this_turn:
                raise RuntimeError(
                    "Deadlock: no drone could move this turn"
                )

            turn_lines.append(" ".join(moves_this_turn))
            self.turn_states.append(self._snapshot())

        return turn_lines

    def _advance_transit(self, drone: Drone) -> str | None:
        """Continue a drone's flight toward a restricted zone.

        Returns:
            ``D<ID>-<zone>`` if the drone landed this turn, otherwise None.
        """
        arrived = drone.advance_transit()
        if not arrived:
            return None
        del self._transit_connections[drone.drone_id]
        return f"{drone.drone_id}-{drone.current_zone}"

    def _try_start_move(
            self,
            drone: Drone,
            start_zone_name: str,
            end_zone_name: str
    ) -> str | None:
        """Move a drone to its next zone if there is room.

        A move into a restricted zone only takes off this turn and lands next
        turn. The zone is reserved at take-off, so the landing is guaranteed.

        Args:
            drone: A drone that is neither delivered nor in transit.
            start_zone_name: Start zone (no capacity limit).
            end_zone_name: End zone (no capacity limit).

        Returns:
            The output token (``D<ID>-<zone>`` or ``D<ID>-<connection>``), or
            None if the drone waits.
        """
        current_zone_name = drone.current_zone
        next_zone_name = drone.next_zone
        assert next_zone_name is not None  # is_delivered checked

        connection = self._find_connection(
            current_zone_name, next_zone_name
        )
        next_zone = self.network.get_zone(next_zone_name)
        next_zone_is_end = next_zone_name == end_zone_name

        zone_has_room = next_zone_is_end or next_zone.has_capacity()
        if not (zone_has_room and connection.has_capacity()):
            return None

        if next_zone.zone_type is ZoneType.RESTRICTED:
            self._begin_transit(
                drone, start_zone_name, end_zone_name, next_zone, connection
            )
            return f"{drone.drone_id}-{connection.name}"

        self._commit_simple_move(
            drone, start_zone_name, end_zone_name, next_zone, connection
        )
        return f"{drone.drone_id}-{next_zone_name}"

    def _find_connection(self, zone_a: str, zone_b: str) -> Connection:
        """Return the connection between two zones.

        Raises:
            ValueError: The two zones are not connected.
        """
        for neighbor_name, connection in self.network.get_neighbors(zone_a):
            if neighbor_name == zone_b:
                return connection
        raise ValueError(f"No connection between '{zone_a}' and '{zone_b}'")

    def _begin_transit(
            self,
            drone: Drone,
            start_zone_name: str,
            end_zone_name: str,
            next_zone: Zone,
            connection: Connection,
    ) -> None:
        """Take off toward a restricted zone.

        Frees the old zone, reserves the restricted zone and occupies the
        connection.

        Args:
            drone: The drone taking off.
            start_zone_name: Start zone (never counted as occupied).
            end_zone_name: End zone (never counted as occupied).
            next_zone: The restricted destination.
            connection: The connection being flown.
        """
        old_zone_name = drone.current_zone
        if old_zone_name != start_zone_name:
            self.network.get_zone(old_zone_name).remove_drone(drone.drone_id)

        if next_zone.name != end_zone_name:
            next_zone.add_drone(drone.drone_id)

        connection.add_drone(drone.drone_id)
        self._transit_connections[drone.drone_id] = connection
        drone.begin_transit(next_zone.zone_type.movement_cost - 1)

    def _commit_simple_move(
            self,
            drone: Drone,
            start_zone_name: str,
            end_zone_name: str,
            next_zone: Zone,
            connection: Connection,
    ) -> None:
        """Move a drone into a normal or priority zone in one turn.

        Args:
            drone: The drone moving.
            start_zone_name: Start zone (never counted as occupied).
            end_zone_name: End zone (never counted as occupied).
            next_zone: The destination.
            connection: The connection used.
        """
        old_zone_name = drone.current_zone
        if old_zone_name != start_zone_name:
            self.network.get_zone(old_zone_name).remove_drone(drone.drone_id)

        if next_zone.name != end_zone_name:
            next_zone.add_drone(drone.drone_id)

        connection.add_drone(drone.drone_id)
        drone.move_to_next_zone()

    def _snapshot(self) -> dict[str, int]:
        """Count the drones in each zone after this turn, for the display.

        Returns:
            Zone name to number of drones. The start counts the drones still
            waiting there; the end counts the delivered drones.
        """
        counts = {
            name: len(zone.occupants)
            for name, zone in self.network.zones.items()
        }
        start = self.network.start_zone
        end = self.network.end_zone
        assert start is not None and end is not None
        counts[start] = sum(
            1 for d in self.drones if d.position_index == 0
            and not d.in_transit
        )
        counts[end] = sum(1 for d in self.drones if d.is_delivered)
        return counts
