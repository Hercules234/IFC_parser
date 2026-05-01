from pathlib import Path
import sys
from typing import Generator
from dataclasses import dataclass
import re


@dataclass
class RawEntity:
    entity_id: int
    ifc_type: str
    attributes: list[str]


class IFCFileNotFoundError(Exception):
    """
    Error that is raised when no file is provided
    """

    pass


class IFCParseError(Exception):
    """
    Error shown if trying to parse line that seems
    like a valid ifc-entity but is indeed not the case
    """

    pass


ENTITY_PATTERN = re.compile(r"^#(\d+)=\s*([A-Z0-9]+)\((.*)\);?\s*$", re.DOTALL)


def split_attributes(raw_string: str) -> list[str]:
    counter = 0
    attributes_list = []
    current = ""
    for char in raw_string:
        if not char == ",":
            current += char
        if char == "(":
            counter += 1
        if char == ")":
            counter -= 1
        if char == ",":
            if counter == 0:
                attributes_list.append(current)
                current = ""
            else:
                current += ","
                pass

    attributes_list.append(current)
    return attributes_list


def parse_line(line: str) -> RawEntity | None:
    # Take a line in and .ifc file and parse it into the correct output
    if not line.startswith("#"):
        return None
    else:
        matches = ENTITY_PATTERN.search(line)
        if matches:
            entity_id = int(matches.group(1))
            ifc_type = matches.group(2)
            attributes = split_attributes(matches.group(3))
            return RawEntity(entity_id, ifc_type, attributes)
        else:
            raise IFCParseError("Line could not be parsed")


def parse_file(filepath: str) -> Generator[RawEntity, None, None]:

    path = Path(filepath)
    if not path.exists():
        raise IFCFileNotFoundError

    else:
        with open(path, "r") as file:
            for row in file:
                try:
                    entity = parse_line(row)
                    if entity:
                        yield entity
                    else:
                        pass
                except IFCParseError:
                    print("warning message", file=sys.stderr)
                    continue
