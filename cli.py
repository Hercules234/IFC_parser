import argparse
import sys
from ifc_parser import parse_file, IFCFileNotFoundError
from models import create_entity
from database import IFCDatabase


def main():
    # Boilerplate Parser object code
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    load_parser = subparsers.add_parser("load")
    load_parser.add_argument("--file", required=True)

    summary_parser = subparsers.add_parser("summary")

    query_parser = subparsers.add_parser("query")
    query_parser.add_argument("--type", required=True)

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("--name", required=True)

    properties_parser = subparsers.add_parser("properties")
    properties_parser.add_argument("--id", required=True, type=int)

    # Parse an IFC-file and store it in a database
    args = parser.parse_args()
    try:
        db = IFCDatabase()
        if args.command == "load":
            # Create an IFCDatabase instance
            db.clear()
            count = db.insert_many(create_entity(raw) for raw in parse_file(args.file))
            print(f"{count} entities was extracted and loaded into database")
        # Summary
        elif args.command == "summary":
            summary = db.get_type_summary()
            print(summary)

        # Query
        elif args.command == "query":
            grouped_entities = db.get_by_type(args.type)
            print(grouped_entities)

        # Search
        elif args.command == "search":
            grouped_entities = db.search_by_name(args.name)
            print(grouped_entities)

        # Properties
        elif args.command == "properties":
            properties = db.get_properties(args.id)
            print(properties)

    except IFCFileNotFoundError:
        sys.exit("File not found")


if __name__ == "__main__":
    main()
