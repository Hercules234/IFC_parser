from models import IFCEntity, IFCWall, IFCSpace, IFCSlab, IFCStorey, create_entity
from ifc_parser import RawEntity


def test_attribute_01():
    entity = IFCEntity(
        24596,
        "IFCWALLSTANDARDCASE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )
    assert entity.get_attribute(0) == "0iEHWY1$XA8eQeeULq4jZ1"


def test_attribute_02():
    entity = IFCEntity(
        24596,
        "IFCWALLSTANDARDCASE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )
    assert entity.get_attribute(9) == None


def test_string_01():
    entity = IFCEntity(
        24596,
        "IFCWALLSTANDARDCASE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )
    assert entity.clean_string("'0iEHWY1$XA8eQeeULq4jZ1'") == "0iEHWY1$XA8eQeeULq4jZ1"


def test_string_02():
    entity = IFCEntity(
        24596,
        "IFCWALLSTANDARDCASE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )
    assert entity.clean_string("$") == None


def test_factory_function_01():

    raw = RawEntity(
        24596,
        "IFCWALLSTANDARDCASE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )

    entity = create_entity(raw)
    assert isinstance(entity, IFCWall)


def test_factory_function_02():

    raw = RawEntity(
        24596,
        "IFCPROPERTYSINGLEVALUE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )

    entity = create_entity(raw)
    assert isinstance(entity, IFCEntity)


def test_to_dict():
    entity = IFCEntity(
        24596,
        "IFCWALLSTANDARDCASE",
        [
            "0iEHWY1$XA8eQeeULq4jZ1",
            "#33",
            "Basic Wall:Interior - Furring (152 mm Stud):189074",
            "$",
            "Basic Wall:Interior - Furring (152 mm Stud):187795",
            "#24572",
            "#24595",
            "189074",
        ],
    )
    entity_dict = {
        "id": 24596,
        "ifc_type": "IFCWALLSTANDARDCASE",
        "global_id": "0iEHWY1$XA8eQeeULq4jZ1",
        "name": "Basic Wall:Interior - Furring (152 mm Stud):189074",
        "description": None,
    }

    assert entity.to_dict() == entity_dict
