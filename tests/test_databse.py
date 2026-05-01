import sqlite3
from ifc_parser import RawEntity
from models import create_entity
from models import IFCEntity

from database import IFCDatabase


def test_insert_entity(db):
    # Creat the entity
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

    db.insert_entity(entity)
    assert db.get_by_id(24596) is not None
