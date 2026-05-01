from ifc_parser import parse_line
from ifc_parser import RawEntity
from ifc_parser import IFCParseError
import pytest


def test_parse_line_01():
    line = "#47=IFCBUILDINGSTOREY('1xS3BCk291UvhgP2dvNsgp',#33,'T/FDN',$,$,#46,$,$,.ELEMENT.,-1.25);"
    assert parse_line(line) == RawEntity(
        entity_id=47,
        ifc_type="IFCBUILDINGSTOREY",
        attributes=[
            "'1xS3BCk291UvhgP2dvNsgp'",
            "#33",
            "'T/FDN'",
            "$",
            "$",
            "#46",
            "$",
            "$",
            ".ELEMENT.",
            "-1.25",
        ],
    )


def test_parse_line_02():
    line = "#21824=IFCPROPERTYSET('2CBxxbobP58PHA2C_NExJj',#33,'Pset_DoorCommon',$,(#21822,#3801,#21823));"
    assert parse_line(line) == RawEntity(
        entity_id=21824,
        ifc_type="IFCPROPERTYSET",
        attributes=[
            "'2CBxxbobP58PHA2C_NExJj'",
            "#33",
            "'Pset_DoorCommon'",
            "$",
            "(#21822,#3801,#21823)",
        ],
    )


def test_parse_line_03():
    line = "ISO-10303-21;"
    assert parse_line(line) == None


def test_parse_line_04():
    line = "FILE_DESCRIPTION(('ViewDefinition [CoordinationView]'),'2;1');"
    assert parse_line(line) == None


def test_parse_line_05():
    line = "#23985=IFCPOLYLOOP((#23912,#23929,#23942,#23913"
    with pytest.raises(IFCParseError):
        parse_line(line)


def test_parse_line_06():
    line = "#23988=IFCCONNECTEDFACESET((#23928,#23945,#23948,#23951,#23954,#23957,#23960,#23963,#23966,#23969,#23972,#23975,#23978,#23981,#23984,#23987));"
    assert parse_line(line) == RawEntity(
        entity_id=23988,
        ifc_type="IFCCONNECTEDFACESET",
        attributes=[
            "(#23928,#23945,#23948,#23951,#23954,#23957,#23960,#23963,#23966,#23969,#23972,#23975,#23978,#23981,#23984,#23987)"
        ],
    )
