"""Parser for the map file format described in the subject."""

from typing import Optional

from drones.connection import Connection
from drones.network import Network
from drones.zone import Zone, ZoneType


class ParseError(Exception):
    """Error in the map file, carrying the line where it was found."""
    def __init__(self, line_number: Optional[int], message: str) -> None:
        """Build the error message.

        Args:
            line_number: Line of the problem, or None if no line applies
                (e.g. empty file, missing start or end zone).
            message: Human-readable cause.
        """
        self.line_number = line_number
        if line_number is None:
            super().__init__(message)
        else:
            super().__init__(f"Line {line_number}: {message}")


class Parser:
    """Reads a map file and builds a Network from it."""

    MAX_DRONES = 5000

    @staticmethod
    def parse(filepath: str) -> tuple[Network, int]:
        """Parse a map file.

        Args:
            filepath: Path to the map file.

        Returns:
            The network and the number of drones.

        Raises:
            ParseError: The file breaks a format rule; the message gives the
                line and the cause.
            OSError: The file cannot be opened.
            UnicodeDecodeError: The file is not valid text.
        """
        network = Network()
        nb_drones: Optional[int] = None

        with open(filepath, "r") as f:
            raw_lines = f.readlines()

        for line_number, raw_line in enumerate(raw_lines, start=1):
            line = Parser._strip_comment(raw_line).strip()
            if not line:
                continue

            if nb_drones is None:
                nb_drones = Parser._parse_drone_count(line, line_number)
                continue

            try:
                if line.startswith("start_hub:"):
                    zone = Parser._parse_hub_line(
                        line[len("start_hub:"):], line_number
                    )
                    network.add_zone(zone, is_start=True)
                elif line.startswith("end_hub:"):
                    zone = Parser._parse_hub_line(
                        line[len("end_hub:"):], line_number
                    )
                    network.add_zone(zone, is_end=True)
                elif line.startswith("hub:"):
                    zone = Parser._parse_hub_line(
                        line[len("hub:"):], line_number
                    )
                    network.add_zone(zone)
                elif line.startswith("connection:"):
                    connection = Parser._parse_connection_line(
                        line[len("connection:"):], line_number
                    )
                    network.add_connection(connection)
                else:
                    raise ParseError(
                        line_number, f"Unrecognized line: '{line}'"
                    )
            except ValueError as e:
                # Network rejects duplicates/undefined zones with ValueError
                raise ParseError(line_number, str(e)) from None

        if nb_drones is None:
            raise ParseError(None, "File is empty or missing nb_drones")

        try:
            network.validate()
        except ValueError as e:
            raise ParseError(None, str(e)) from None
        return network, nb_drones

    @staticmethod
    def _strip_comment(raw_line: str) -> str:
        """Return the line without anything from the first '#' on."""
        hash_index = raw_line.find("#")
        if hash_index == -1:
            return raw_line
        return raw_line[:hash_index]

    @staticmethod
    def _parse_drone_count(line: str, line_number: int) -> int:
        """Parse the ``nb_drones: <positive_integer>`` line.

        Args:
            line: The line, comment and whitespace already removed.
            line_number: Line number for error messages.

        Returns:
            The number of drones.

        Raises:
            ParseError: The line is not ``nb_drones:`` or the value is not a
                positive integer up to ``MAX_DRONES``.
        """
        if not line.startswith("nb_drones:"):
            raise ParseError(
                line_number, "First line must define 'nb_drones: <number>'"
            )
        value_text = line[len("nb_drones:"):].strip()
        if not value_text:
            raise ParseError(line_number, "nb_drones has no value")
        try:
            value = int(value_text)
        except ValueError:
            raise ParseError(
                line_number, f"nb_drones must be an integer, got {value_text}"
            ) from None
        if value < 1:
            raise ParseError(
                line_number, "nb_drones must be a positive integer"
            )
        if value > Parser.MAX_DRONES:
            raise ParseError(
                line_number,
                f"nb_drones must be at most {Parser.MAX_DRONES}, got {value}"
            )
        return value

    @staticmethod
    def _split_metadata(
        content: str, line_number: int, allowed_keys: tuple[str, ...]
    ) -> tuple[str, dict[str, str]]:
        """Split ``<main part> [key=value ...]`` into its two parts.

        Args:
            content: Text after the line prefix.
            line_number: Line number for error messages.
            allowed_keys: Keys this kind of line may use.

        Returns:
            The text before the brackets, and the metadata as a dict (empty if
            there are no brackets).

        Raises:
            ParseError: The block does not end with ']', there is more than
                one block, a tag is not ``key=value`` with both parts
                non-empty, or a key is unknown or repeated.
        """
        content = content.strip()
        if "[" not in content:
            return content, {}
        if not content.endswith("]"):
            raise ParseError(
                line_number, "Metadata block must end with ']'"
            )
        open_index = content.index("[")
        main_part = content[:open_index].strip()
        meta_text = content[open_index + 1:-1].strip()
        if "[" in meta_text or "]" in meta_text:
            raise ParseError(
                line_number, "Only one metadata block [...] is allowed"
            )

        metadata: dict[str, str] = {}
        if meta_text:
            for tag in meta_text.split():
                try:
                    key, value = tag.split("=")
                except ValueError:
                    raise ParseError(
                        line_number, f"Invalid metadata tag: {tag}"
                    ) from None
                if not key or not value:
                    raise ParseError(
                        line_number, f"Invalid metadata tag: {tag}"
                    )
                if key not in allowed_keys:
                    raise ParseError(
                        line_number, f"Unknown metadata key: '{key}'"
                    )
                if key in metadata:
                    raise ParseError(
                        line_number, f"Duplicate metadata key: '{key}'"
                    )
                metadata[key] = value
        return main_part, metadata

    @staticmethod
    def _parse_hub_line(content: str, line_number: int) -> Zone:
        """Parse ``<name> <x> <y> [metadata]`` into a Zone.

        Args:
            content: Text after ``hub:``, ``start_hub:`` or ``end_hub:``.
            line_number: Line number for error messages.

        Returns:
            The new zone.

        Raises:
            ParseError: Wrong number of fields, a dash in the name, non-integer
                coordinates, unknown zone type or invalid max_drones.
        """
        main_part, metadata = Parser._split_metadata(
            content, line_number, ("zone", "color", "max_drones")
        )
        parts = main_part.split()
        if len(parts) != 3:
            raise ParseError(
                line_number, f"Expected '<name> <x> <y>', got '{main_part}'"
            )
        name, x_text, y_text = parts
        if "-" in name:
            raise ParseError(
                line_number, f"Zone name '{name}' must not contain '-'"
            )

        try:
            x = int(x_text)
            y = int(y_text)
        except ValueError:
            raise ParseError(
                line_number, "Zone coordinates must be integers"
            ) from None

        zone_type = ZoneType.NORMAL
        if "zone" in metadata:
            raw_type = metadata["zone"]
            try:
                zone_type = ZoneType(raw_type)
            except ValueError:
                raise ParseError(
                    line_number, f"Invalid zone type: '{raw_type}'"
                ) from None

        color = metadata.get("color")

        max_drones = 1
        if "max_drones" in metadata:
            try:
                max_drones = int(metadata["max_drones"])
            except ValueError:
                raise ParseError(
                    line_number, "max_drones must be an integer"
                ) from None

        try:
            return Zone(
                name=name,
                x=x,
                y=y,
                zone_type=zone_type,
                max_drones=max_drones,
                color=color,
            )
        except ValueError as e:
            raise ParseError(line_number, str(e))

    @staticmethod
    def _parse_connection_line(content: str, line_number: int) -> Connection:
        """Parse ``<zone1>-<zone2> [metadata]`` into a Connection.

        Args:
            content: Text after ``connection:``.
            line_number: Line number for error messages.

        Returns:
            The new connection (its zones are checked later by Network).

        Raises:
            ParseError: The endpoints are not exactly two names, or
                max_link_capacity is invalid.
        """
        main_part, metadata = Parser._split_metadata(
            content, line_number, ("max_link_capacity",)
        )
        try:
            zone_a, zone_b = main_part.split("-")
        except ValueError:
            raise ParseError(
                line_number, f"Invalid connection endpoints: '{main_part}'"
            ) from None
        zone_a = zone_a.strip()
        zone_b = zone_b.strip()
        if not zone_a or not zone_b:
            raise ParseError(
                line_number, f"Invalid connection endpoints: '{main_part}'"
            )

        max_link_capacity = 1
        if "max_link_capacity" in metadata:
            try:
                max_link_capacity = int(metadata["max_link_capacity"])
            except ValueError:
                raise ParseError(
                    line_number, "max_link_capacity must be an integer"
                ) from None

        try:
            return Connection(
                zone_a=zone_a,
                zone_b=zone_b,
                max_link_capacity=max_link_capacity
            )
        except ValueError as e:
            raise ParseError(line_number, str(e))
