"""Path planning: shortest paths and spreading drones over them."""

import heapq
from typing import Optional

from drones.network import Network
from drones.zone import ZoneType


class PathFinder:
    """Finds paths from the start to the end zone and assigns drones.

    There is one strategy: Dijkstra on movement costs, repeated to find paths
    that share no zones, then a greedy assignment of drones to those paths.
    """

    @staticmethod
    def find_paths(network: Network, nb_drones: int) -> list[list[str]]:
        """Find paths that share no zones except the start and the end.

        Runs Dijkstra, forbids the middle zones of the path found, and repeats
        until no path is left or there is one path per drone. Drones on
        different paths can then never block each other.

        Args:
            network: The parsed network.
            nb_drones: Number of drones (more paths than drones are useless).

        Returns:
            The paths, shortest first.

        Raises:
            ValueError: There is no path at all from the start to the end.
        """
        paths = [PathFinder.find_shortest_path(network)]
        excluded = set(paths[0][1:-1])
        while len(paths) < nb_drones:
            try:
                path = PathFinder.find_shortest_path(network, excluded)
            except ValueError:
                break
            if path in paths:  # direct start-end link found again
                break
            paths.append(path)
            excluded.update(path[1:-1])
        return paths

    @staticmethod
    def assign_paths(
        network: Network, paths: list[list[str]], nb_drones: int
    ) -> list[list[str]]:
        """Choose a path for each drone.

        Drones on one path leave one turn apart, so the k-th drone on a path
        arrives at about ``cost + k``. Each drone, in order, takes the path
        where it would arrive earliest; on a tie it takes the first (shortest)
        path.

        Args:
            network: The parsed network, used for zone costs.
            paths: Paths from ``find_paths``, shortest first.
            nb_drones: Number of drones.

        Returns:
            One path per drone, in drone order (D1 first).
        """
        costs = [
            sum(network.get_zone(z).zone_type.movement_cost for z in p[1:])
            for p in paths
        ]
        loads = [0] * len(paths)
        drone_paths: list[list[str]] = []
        for _ in range(nb_drones):
            best = min(range(len(paths)), key=lambda i: costs[i] + loads[i])
            loads[best] += 1
            drone_paths.append(paths[best])
        return drone_paths

    @staticmethod
    def find_shortest_path(
        network: Network, excluded: Optional[set[str]] = None
    ) -> list[str]:
        """Find the cheapest path from the start to the end with Dijkstra.

        The distance is ``(turns, -priority zones)``: fewer turns always wins,
        and on equal turns the path through more priority zones wins. Blocked
        zones and zones in ``excluded`` are skipped.

        Args:
            network: The parsed network.
            excluded: Zone names the path must avoid.

        Returns:
            Zone names from the start to the end.

        Raises:
            ValueError: The end zone cannot be reached.
        """
        network.validate()
        start = network.start_zone
        end = network.end_zone
        assert start is not None and end is not None  # network.validate()

        distances: dict[str, tuple[int, int]] = {start: (0, 0)}
        previous: dict[str, str] = {}
        visited: set[str] = set()
        heap: list[tuple[int, int, str]] = [(0, 0, start)]

        while heap:
            turns, priority_bonus, current_zone = heapq.heappop(heap)

            if current_zone in visited:
                continue
            visited.add(current_zone)

            if current_zone == end:
                break

            for neighbor_name, _ in network.get_neighbors(current_zone):
                neighbor_zone = network.get_zone(neighbor_name)
                if neighbor_zone.is_blocked():
                    continue
                if excluded and neighbor_name in excluded:
                    continue

                is_priority = neighbor_zone.zone_type is ZoneType.PRIORITY
                new_distance = (
                    turns + neighbor_zone.zone_type.movement_cost,
                    priority_bonus - (1 if is_priority else 0),
                )
                if (neighbor_name not in distances
                        or new_distance < distances[neighbor_name]):
                    distances[neighbor_name] = new_distance
                    previous[neighbor_name] = current_zone
                    heapq.heappush(
                        heap, (new_distance[0], new_distance[1], neighbor_name)
                    )

        if end not in visited:
            raise ValueError(
                f"No path exists from '{start}' to '{end}'"
            )

        return PathFinder._reconstruct_path(previous, start, end)

    @staticmethod
    def _reconstruct_path(
        previous: dict[str, str], start: str, end: str
    ) -> list[str]:
        """Rebuild the path by following ``previous`` back from the end.

        Args:
            previous: For each reached zone, the zone it was reached from.
            start: Start zone name.
            end: End zone name.

        Returns:
            Zone names from the start to the end.
        """
        path = [end]
        while path[-1] != start:
            path.append(previous[path[-1]])
        path.reverse()
        return path
