from ifc_parser import RawEntity


class IFCEntity:
    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        self.entity_id = entity_id
        self.ifc_type = ifc_type
        self.attributes = attributes

    def __repr__(self) -> str:
        return f"{self.entity_id} {self.ifc_type} "

    def get_attribute(self, index: int) -> str | None:
        # Use indexing to find the specific attribute from list of attributes
        try:
            return self.attributes[index]
        except IndexError:
            return None

    def clean_string(self, raw: str) -> str | None:
        # Whatever is found by index , format it by removing the quotations
        if raw is None:
            return None
        if raw == "$":
            return None
        else:
            return raw.strip("'")

    def to_dict(self) -> dict:
        # Commits data to a dictionary
        entity_dict = {
            "id": self.entity_id,
            "ifc_type": self.ifc_type,
            "global_id": self.global_id,
            "name": self.name,
            "description": self.clean_string(self.get_attribute(3)),
        }
        return entity_dict

    @property
    def global_id(self):
        return self.clean_string(self.get_attribute(0))

    @property
    def name(self):
        return self.clean_string(self.get_attribute(2))


# Subclasses will inheret from IFCEntity and call methods to define attributes
class IFCWall(IFCEntity):

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        super().__init__(entity_id, ifc_type, attributes)

    @property
    def description(self):
        return self.clean_string(self.get_attribute(3))


class IFCSpace(IFCEntity):

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        super().__init__(entity_id, ifc_type, attributes)

    @property
    def long_name(self):
        return self.clean_string(self.get_attribute(4))

    def to_dict(self) -> dict:
        entity_dict = super().to_dict()
        entity_dict["long_name"] = self.long_name
        return entity_dict


class IFCDoor(IFCEntity):

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        super().__init__(entity_id, ifc_type, attributes)

    @property
    def description(self):
        return self.clean_string(self.get_attribute(3))


class IFCWindow(IFCEntity):

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        super().__init__(entity_id, ifc_type, attributes)

    @property
    def description(self):
        return self.clean_string(self.get_attribute(3))


class IFCSlab(IFCEntity):

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        super().__init__(entity_id, ifc_type, attributes)

    @property
    def predefined_type(self):
        return self.clean_string(self.get_attribute(9))

    def to_dict(self) -> dict:
        entity_dict = super().to_dict()
        entity_dict["predefined_type"] = self.predefined_type
        return entity_dict


class IFCStorey(IFCEntity):

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        super().__init__(entity_id, ifc_type, attributes)

    @property
    def elevation(self):
        raw = self.clean_string(self.get_attribute(9))
        if raw is None:
            return None
        else:
            return float(raw)

    def to_dict(self) -> dict:
        entity_dict = super().to_dict()
        entity_dict["elevation"] = self.elevation
        return entity_dict


# Factory function for converting RawEntities into IFCEntities
def create_entity(raw: RawEntity) -> IFCEntity:

    TYPE_MAP = {
        "IFCWALL": IFCWall,
        "IFCWALLSTANDARDCASE": IFCWall,
        "IFCSPACE": IFCSpace,
        "IFCDOOR": IFCDoor,
        "IFCWINDOW": IFCWindow,
        "IFCSLAB": IFCSlab,
        "IFCBUILDINGSTOREY": IFCStorey,
    }

    cls = TYPE_MAP.get(raw.ifc_type, IFCEntity)
    return cls(raw.entity_id, raw.ifc_type, raw.attributes)
