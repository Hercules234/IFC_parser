import sqlite3
from models import IFCEntity, IFCWall, IFCSpace, IFCDoor, IFCWindow, IFCSlab, IFCStorey
from typing import Generator


class IFCDatabase:

    def __init__(self, db_path: str = "ifc_model.db") -> None:
        self.connection = sqlite3.connect(db_path)
        self.cursor = self.connection.cursor()
        self.cursor.execute(
            """CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY,
    ifc_type TEXT NOT NULL,
    global_id TEXT,
    name TEXT,
    description TEXT
)"""
        )
        self.cursor.execute(
            """CREATE TABLE IF NOT EXISTS properties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id INTEGER NOT NULL REFERENCES entities(id),
    property_name TEXT NOT NULL,
    property_value TEXT
)"""
        )
        self.cursor.execute(
            """CREATE TABLE IF NOT EXISTS relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    relating_id INTEGER NOT NULL REFERENCES entities(id),
    related_id INTEGER NOT NULL REFERENCES entities(id),
    relationship_type TEXT NOT NULL
)"""
        )
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(ifc_type)"
        )
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(name)"
        )
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_properties_entity ON properties(entity_id)"
        )
        self.connection.commit()

    def insert_entity(self, entity: IFCEntity) -> None:
        data = entity.to_dict()
        self.cursor.execute(
            "INSERT INTO entities (id, ifc_type, global_id, name, description) VALUES(?, ?, ?, ?, ?)",
            (
                data["id"],
                data["ifc_type"],
                data["global_id"],
                data["name"],
                data["description"],
            ),
        )

    def insert_many(self, entities: Generator) -> int:
        count = 0
        for entity in entities:
            self.insert_entity(entity)
            count += 1
        self.connection.commit()
        return count

    # Instance methods for querring the actual data
    def get_by_type(self, ifc_type: str) -> list[dict]:
        self.cursor.execute("SELECT * FROM entities WHERE ifc_type = ? ", (ifc_type,))
        return self.cursor.fetchall()

    def get_by_id(self, entity_id: int) -> dict | None:
        self.cursor.execute("SELECT * FROM entities where id = ?", (entity_id,))
        return self.cursor.fetchone()

    def search_by_name(self, pattern: str) -> list[dict]:
        self.cursor.execute(
            "SELECT * FROM entities where name LIKE ?", (f"%{pattern}%",)
        )
        return self.cursor.fetchall()

    def get_type_summary(self) -> list[dict]:
        self.cursor.execute(
            "SELECT ifc_type, COUNT(*) as count FROM entities GROUP BY ifc_type"
        )
        return self.cursor.fetchall()

    def get_properties(self, entity_id: int) -> list[dict]:
        self.cursor.execute(
            "SELECT * FROM properties where entity_id = ?", (entity_id,)
        )
        return self.cursor.fetchall()

    # Two remaining methods
    def clear(self) -> None:
        self.cursor.execute("DELETE from relationships")
        self.cursor.execute("DELETE from properties")
        self.cursor.execute("DELETE from entities")

    def close(self) -> None:
        self.connection.close()
