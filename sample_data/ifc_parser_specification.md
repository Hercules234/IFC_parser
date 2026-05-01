# IFC Lite File Parser — Project Specification

## Purpose of this document

This is the complete technical specification for the IFC Lite File Parser — a consolidation project built after completing CS50x and CS50P. It is not a portfolio project. Its purpose is to stress-test and consolidate everything learned across both courses by building a real, non-trivial program against a real file format used in the architecture and construction industry.

Open this document in a new Claude chat when you need help thinking through a problem during the build. Paste the relevant section as context. This prevents cluttering the main curriculum chat.

---

## What the program does — plain English

An IFC file is a plain text file that describes a building — every wall, door, window, space, structural element, and their relationships to each other. The file format is called STEP (ISO 10303) and looks like this:

```
#1= IFCPROJECT('0YvctVUKr4IQVsica5SKIO',$,'My House',$,$,$,$,(#20),#7);
#45= IFCWALL('def456',$,'Wall-North',$,$,#120,#130,$);
#120= IFCLOCALPLACEMENT($,#121);
#200= IFCSPACE('abc789',$,'Living Room',$,$,#201,#202,'ELEMENT',$);
```

Every line is one building entity. Every entity has:

- A unique numeric ID prefixed with # (e.g. #45)
- A type name in uppercase (e.g. IFCWALL)
- A list of attributes in brackets, comma separated
- Attribute types: strings in single quotes, numbers, empty values ($), entity references (#123), lists in brackets

The program reads this file, parses it into Python objects, stores the data in a local SQLite database, and lets the user query it through both a command-line interface and a minimal Flask web interface.

---

## Why this program — the engineering context

IFC (Industry Foundation Classes) is the open standard for BIM (Building Information Modelling) data exchange. Every major BIM tool — Revit, ArchiCAD, Vectorworks, Tekla — exports IFC. A parser that reads IFC can read data from any of these tools without requiring them installed.

This program is the first step toward the larger AEC software goals in the curriculum. Understanding how IFC data is structured at the file level — not just calling a library that handles it — gives the developer a depth of understanding that makes every subsequent AEC data tool more correct and more debuggable.

---

## Technical constraints and rules

- **Python only** — no third-party BIM libraries (no IfcOpenShell, no ifcopenshell-util). The point is to build the parsing logic from scratch.
- **Standard library only for parsing and database** — re, sqlite3, argparse, pathlib, dataclasses. Flask for the web interface only.
- **Generator-based file reading** — the parser must read the IFC file line by line using a generator. Never load the entire file into a list or string. Real IFC files are 50–500MB.
- **Custom exceptions** — errors must raise specific custom exception classes, never generic Exception or silent failures.
- **Type hints on every function** — every function signature must have type hints. No exceptions.
- **Docstrings on every class and public method** — brief but present.
- **Pytest throughout** — unit tests for the parser layer minimum. Target 10+ tests before moving to layer two.
- **Separation of concerns** — four distinct layers with clean boundaries. No layer imports from a layer it shouldn't know about.

---

## Architecture — the four layers

### Layer 1 — Parser (`parser.py`)

**Single responsibility:** Read an IFC file and produce raw parsed data.
**Knows about:** The IFC STEP file format.
**Does not know about:** Databases, Flask, object models.

### Layer 2 — Object Model (`models.py`)

**Single responsibility:** Represent building entities as typed Python objects.
**Knows about:** What IFC entity types mean semantically.
**Does not know about:** File format, databases, Flask.

### Layer 3 — Database (`database.py`)

**Single responsibility:** Store and retrieve entity data from SQLite.
**Knows about:** SQLite schema, query methods.
**Does not know about:** IFC file format, Flask.

### Layer 4 — Interfaces (`cli.py`, `app.py`)

**Single responsibility:** Accept user input, return results.
**Knows about:** Argparse, Flask, how to call database methods.
**Does not know about:** Parsing or IFC format internals.

---

## Layer 1 — Parser specification

### File: `parser.py`

### Data structures produced

Each parsed entity is a Python dataclass:

```python
from dataclasses import dataclass

@dataclass
class RawEntity:
    entity_id: int
    ifc_type: str
    attributes: list[str]
```

The `attributes` list contains each attribute as a raw string — not further interpreted. Interpretation happens in Layer 2.

### Custom exceptions

```python
class IFCParseError(Exception):
    """Raised when a line cannot be parsed as a valid IFC entity."""
    pass

class IFCFileNotFoundError(Exception):
    """Raised when the specified IFC file does not exist."""
    pass
```

### Functions to implement

**`parse_line(line: str) -> RawEntity | None`**

Takes one line of text. Returns a RawEntity if the line is a valid entity definition. Returns None if the line is a comment, blank, or a header line (like ISO-10303-21 or END-ISO-10303-21 or DATA; or ENDSEC;). Raises IFCParseError if the line looks like an entity but cannot be parsed correctly.

The outer structure regex:

```python
import re
ENTITY_PATTERN = re.compile(r'^#(\d+)=\s*([A-Z0-9]+)\((.*)\);?\s*$', re.DOTALL)
```

Group 1 = entity ID (integer)
Group 2 = IFC type name (uppercase string)
Group 3 = raw attribute string (everything inside the outer brackets)

**`split_attributes(raw: str) -> list[str]`**

Takes the raw attribute string from group 3 above and splits it into individual attributes. This is the hardest function in the parser. The challenge: attributes are comma-separated, but some attributes are lists themselves (enclosed in brackets) which contain commas that must NOT be treated as delimiters.

Example input: `'Wall-001',$,#120,(#130,#131),2.5`
Expected output: `["'Wall-001'", "$", "#120", "(#130,#131)", "2.5"]`

Algorithm: iterate character by character, track bracket depth. When bracket depth is greater than zero, commas are inside a list and should not split. When bracket depth is zero, commas are delimiters.

**`parse_file(filepath: str) -> Generator[RawEntity, None, None]`**

Opens the IFC file and yields RawEntity objects one at a time using a generator. Never loads the entire file. Skips None returns from parse_line. Raises IFCFileNotFoundError if the file does not exist. For lines that raise IFCParseError, prints a warning to stderr and continues — do not abort the entire parse for one bad line.

```python
def parse_file(filepath: str) -> Generator[RawEntity, None, None]:
    """Lazily parse an IFC file, yielding one RawEntity per valid entity line."""
    ...
```

### Pytest tests to write (minimum 10)

1. Basic entity line parses correctly — correct ID, type, and attribute count
2. Entity with empty attribute ($) parses correctly
3. Entity with nested list attribute parses correctly — list stays as one attribute
4. Entity with entity reference (#123) parses correctly
5. Entity with string containing a comma parses correctly — comma inside quotes does not split
6. Comment line (starting with /\*) returns None
7. Blank line returns None
8. Header line (ISO-10303-21;) returns None
9. Malformed line with no closing bracket raises IFCParseError
10. Malformed line with wrong format raises IFCParseError
11. Large attribute list (15+ attributes) splits into correct count
12. Attribute string with nested brackets two levels deep handles correctly

---

## Layer 2 — Object model specification

### File: `models.py`

### Base class

```python
class IfcEntity:
    """Base class for all IFC building entities."""

    def __init__(self, entity_id: int, ifc_type: str, attributes: list[str]) -> None:
        self.entity_id = entity_id
        self.ifc_type = ifc_type
        self.attributes = attributes

    def __repr__(self) -> str:
        return f"#{self.entity_id} {self.ifc_type}"

    def get_attribute(self, index: int) -> str | None:
        """Safely get attribute by index. Returns None if index out of range."""
        ...

    def clean_string(self, raw: str) -> str | None:
        """Remove IFC string quotes and return clean string. Returns None for $ values."""
        ...

    def to_dict(self) -> dict:
        """Return dictionary representation for serialisation."""
        ...
```

### Subclasses to implement

**`IfcWall(IfcEntity)`**
Properties: `global_id`, `name`, `description`
IFC attribute positions: global_id at index 0, name at index 2, description at index 3

**`IfcSpace(IfcEntity)`**
Properties: `global_id`, `name`, `long_name`
IFC attribute positions: global_id at index 0, name at index 2, long_name at index 4

**`IfcDoor(IfcEntity)`**
Properties: `global_id`, `name`, `description`
Same attribute positions as IfcWall

**`IfcWindow(IfcEntity)`**
Properties: `global_id`, `name`, `description`
Same attribute positions as IfcWall

**`IfcSlab(IfcEntity)`**
Properties: `global_id`, `name`, `predefined_type`
predefined_type at index 9

**`IfcStorey(IfcEntity)`** (maps to IFCBUILDINGSTOREY in IFC files)
Properties: `global_id`, `name`, `elevation`
elevation at index 9 (a numeric value)
global

### Factory function

```python
def create_entity(raw: RawEntity) -> IfcEntity:
    """
    Create the appropriate IfcEntity subclass from a RawEntity.
    Falls back to base IfcEntity for unknown types.
    """
    TYPE_MAP = {
        "IFCWALL": IfcWall,
        "IFCWALLSTANDARDCASE": IfcWall,
        "IFCSPACE": IfcSpace,
        "IFCDOOR": IfcDoor,
        "IFCWINDOW": IfcWindow,
        "IFCSLAB": IfcSlab,
        "IFCBUILDINGSTOREY": IfcStorey,
    }
    cls = TYPE_MAP.get(raw.ifc_type, IfcEntity)
    return cls(raw.entity_id, raw.ifc_type, raw.attributes)
```

---

## Layer 3 — Database specification

### File: `database.py`

### SQLite schema

```sql
CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY,
    ifc_type TEXT NOT NULL,
    global_id TEXT,
    name TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS properties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id INTEGER NOT NULL REFERENCES entities(id),
    property_name TEXT NOT NULL,
    property_value TEXT
);

CREATE TABLE IF NOT EXISTS relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    relating_id INTEGER NOT NULL REFERENCES entities(id),
    related_id INTEGER NOT NULL REFERENCES entities(id),
    relationship_type TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(ifc_type);
CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(name);
CREATE INDEX IF NOT EXISTS idx_properties_entity ON properties(entity_id);
```

Note on indexes: idx_entities_type makes queries like "get all walls" O(log n) instead of O(n). Without this index the database scans every row. On a model with 50,000 entities this is the difference between 2ms and 200ms per query.

### Class to implement

```python
class IFCDatabase:
    """SQLite storage layer for parsed IFC entities."""

    def __init__(self, db_path: str = "ifc_model.db") -> None:
        """Connect to SQLite database and create schema if not exists."""
        ...

    def insert_entity(self, entity: IfcEntity) -> None:
        """Insert a single entity into the database."""
        ...

    def insert_many(self, entities: Generator) -> int:
        """Insert all entities from a generator. Returns count of inserted rows."""
        ...

    def get_by_type(self, ifc_type: str) -> list[dict]:
        """Return all entities of a given IFC type."""
        ...

    def get_by_id(self, entity_id: int) -> dict | None:
        """Return a single entity by its IFC numeric ID."""
        ...

    def search_by_name(self, pattern: str) -> list[dict]:
        """Return entities whose name matches a SQL LIKE pattern. Use % as wildcard."""
        ...

    def get_type_summary(self) -> list[dict]:
        """Return count of each entity type in the model, sorted by count descending."""
        ...

    def get_properties(self, entity_id: int) -> list[dict]:
        """Return all properties for a given entity."""
        ...

    def clear(self) -> None:
        """Delete all data from all tables. Used when loading a new file."""
        ...

    def close(self) -> None:
        """Close the database connection."""
        ...
```

---

## Layer 4 — Interface specifications

### File: `cli.py`

Command-line interface using argparse. All commands operate on the database — parsing is a separate step from querying.

**Commands:**

```
python cli.py load --file path/to/model.ifc
    Parses the IFC file and loads all entities into the database.
    Prints count of loaded entities on success.
    Clears existing data before loading.

python cli.py summary
    Prints count of each entity type in the model.
    Output format: one type per line — "IFCWALL: 47"

python cli.py query --type IFCWALL
    Returns all entities of the given type.
    Prints ID and name for each.

python cli.py query --id 45
    Returns the entity with the given numeric ID.
    Prints all available fields.

python cli.py search --name "Wall*"
    Returns entities whose name matches the pattern.
    * is converted to % for SQL LIKE.

python cli.py properties --id 45
    Returns all properties stored for the given entity ID.
```

Error handling: all errors print a clean message to stderr and exit with code 1. No Python tracebacks visible to the user.

### File: `app.py`

Flask web interface. Minimal — no CSS framework, no JavaScript. Plain HTML with Jinja2 templates.

**Routes:**

`GET /`
Renders index.html — a form with:

- Dropdown: query type (By Type / By ID / Search by Name / Summary)
- Text input: parameter (type name, ID number, or name pattern)
- Submit button

`POST /query`
Receives form data. Calls appropriate database method. Renders results.html with an HTML table of results.

**Templates:**

`templates/index.html` — form page
`templates/results.html` — results table with a Back link to index

No styling required. Readable HTML is sufficient.

---

## File structure

```
ifc_parser/
├── parser.py          # Layer 1 — IFC file parser
├── models.py          # Layer 2 — Python object model
├── database.py        # Layer 3 — SQLite storage
├── cli.py             # Layer 4a — command-line interface
├── app.py             # Layer 4b — Flask web interface
├── templates/
│   ├── index.html
│   └── results.html
├── tests/
│   ├── test_parser.py
│   └── test_models.py
├── sample_data/
│   └── (place sample IFC files here)
└── README.md
```

---

## Build sequence — strict order

**Do not skip steps. Do not build layer 2 before layer 1 tests pass.**

1. Create the file structure above. All files empty.
2. Write `RawEntity` dataclass and custom exceptions in `parser.py`.
3. Write `parse_line()` function. Do not write `parse_file()` yet.
4. Write all 10+ pytest tests in `tests/test_parser.py`. Run them. They will fail.
5. Fix `parse_line()` until all tests pass.
6. Write `split_attributes()`. Add tests for it. Get them passing.
7. Write `parse_file()` generator. Test manually in a Python REPL with a sample IFC file.
8. Write `IfcEntity` base class in `models.py`.
9. Write `IfcWall` and `IfcSpace` subclasses. Test manually.
10. Write remaining subclasses and `create_entity()` factory.
11. Write `IFCDatabase` class in `database.py`. Test `insert_entity()` and `get_by_type()` manually.
12. Write remaining database query methods.
13. Connect layers: write `load` command in `cli.py` which calls `parse_file()` then `insert_many()`.
14. Write remaining CLI commands.
15. Write Flask routes and templates in `app.py`.
16. End-to-end test: load a real IFC file via CLI, query it via CLI, query it via Flask interface.
17. Write README explaining architecture decisions and how to run the program.

---

## Where to get sample IFC files

buildingSMART publishes free official sample files:
https://www.buildingsmart.org/standards/bsi-standards/industry-foundation-classes/

Start with the smallest available file — typically a simple residential or office model. Confirm your parser loads it without errors before testing on larger files.

Alternatively search GitHub for "sample ifc file" — many open source BIM tools include test IFC files in their repositories.

---

## Concepts from CS50x and CS50P — where each appears

| Concept                        | Course | Where used in this project                          |
| ------------------------------ | ------ | --------------------------------------------------- |
| Regular expressions            | CS50P  | `parse_line()` — outer structure extraction         |
| Generators / yield             | CS50P  | `parse_file()` — lazy file reading                  |
| Custom exceptions              | CS50P  | `IFCParseError`, `IFCFileNotFoundError`             |
| OOP / classes                  | CS50P  | `IfcEntity` and all subclasses                      |
| Inheritance                    | CS50P  | `IfcWall`, `IfcSpace` etc extending `IfcEntity`     |
| Properties                     | CS50P  | `name`, `global_id` etc on subclasses               |
| Type hints                     | CS50P  | Every function signature throughout                 |
| Docstrings                     | CS50P  | Every class and public method                       |
| Pytest / unit tests            | CS50P  | `tests/test_parser.py`, `tests/test_models.py`      |
| Argparse                       | CS50P  | `cli.py` — all command definitions                  |
| List comprehensions            | CS50P  | Attribute processing in `split_attributes()`        |
| File I/O                       | CS50P  | Opening and reading the IFC file                    |
| Dataclasses                    | CS50P  | `RawEntity`                                         |
| Big-O / algorithmic complexity | CS50x  | Database index decisions — comments explaining why  |
| Data structures                | CS50x  | How the entity graph is represented and traversed   |
| SQL                            | CS50x  | Entire `database.py` — schema, inserts, queries     |
| Flask                          | CS50x  | `app.py` — routes and Jinja2 templates              |
| Memory thinking                | CS50x  | Why generator not list for large file reading       |
| Algorithmic decomposition      | CS50x  | The bracket-depth algorithm in `split_attributes()` |

---

## How to use this document in a new chat

Open a new Claude chat. Paste the following as your opening message:

---

_"I am building the IFC Lite File Parser project — a Python consolidation project combining concepts from CS50x and CS50P. Here is the complete specification: [paste this document]. I am currently on step [X] of the build sequence. I am stuck on [specific problem]. Here is the code I have written so far: [paste your code]. What is the correct way to think through this problem?"_

---

Always include: which step you are on, what specific problem you are stuck on, and the code you have written so far. The more precise your question, the more useful the answer.

---

## Definition of done

The project is complete when all of the following are true:

- `python cli.py load --file sample.ifc` loads a real IFC file with no errors and reports the correct entity count
- `python cli.py summary` shows a breakdown of entity types matching what a BIM tool would report
- `python cli.py query --type IFCWALL` returns all walls with correct names and IDs
- `python cli.py search --name "Wall*"` returns matching entities correctly
- All 10+ pytest tests pass with `pytest tests/`
- The Flask interface at `http://localhost:5000` serves the form and returns correct results
- Every function has type hints and a docstring
- The README explains the four-layer architecture and the key engineering decisions made
- Reading the code top to bottom, every decision is explainable

---

_Specification version 1.0 — IFC Lite Parser consolidation project_
_Built after completing CS50x and CS50P as part of AEC Software Developer curriculum_
