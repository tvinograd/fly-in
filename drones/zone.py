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
