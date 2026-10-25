"""+++"""

import heapq

from drones.network import Network
from drones.zone import ZoneType


class PathFinder:
    """+++"""

    @staticmethod
    def find_shortest_path(network: Network) -> list[str]:
        """+++"""
        network.validate()
        start = network.start_zone
        end = network.end_zone
        assert start is not None and end is not None  # network.validate()

        # Distance is (turns, -priority zones): fewer turns always wins,
        # on equal turns the path with more priority zones wins.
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
        """+++"""
        path = [end]
        while path[-1] != start:
            path.append(previous[path[-1]])
        path.reverse()
        return path
