import sys
from src.vector_db_manager import VectorDBManager


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: list_snapshots.py <collection_name>")
        raise SystemExit(1)

    collection = sys.argv[1]
    manager = VectorDBManager()
    snaps = manager.list_snapshots(collection)
    print("Snapshots:", snaps)


if __name__ == "__main__":
    main()
