"""+++"""

from drones.connection import Connection
from drones.drone import Drone
from drones.network import Network
from drones.zone import Zone, ZoneType


class Simulator:
    """+++"""
    def __init__(
            self, network: Network, drone_paths: list[list[str]]
    ):
        """+++"""
        self.network = network
        self.drones = [
            Drone(f"D{i + 1}", path) for i, path in enumerate(drone_paths)
        ]
        self._transit_connections: dict[str, Connection] = {}
        self.turn_states: list[dict[str, int]] = []

    def run(self) -> list[str]:
        """+++"""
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
        """+++"""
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
        """+++"""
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
        """+++"""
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
        """+++"""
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
        """+++"""
        old_zone_name = drone.current_zone
        if old_zone_name != start_zone_name:
            self.network.get_zone(old_zone_name).remove_drone(drone.drone_id)

        if next_zone.name != end_zone_name:
            next_zone.add_drone(drone.drone_id)

        connection.add_drone(drone.drone_id)
        drone.move_to_next_zone()

    def _snapshot(self) -> dict[str, int]:
        """+++"""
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
