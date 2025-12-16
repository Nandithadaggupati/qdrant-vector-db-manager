import sys
from src.vector_db_manager import VectorDBManager


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: restore_collection.py <collection_name> <snapshot_name>")
        raise SystemExit(1)

    collection = sys.argv[1]
    snapshot_name = sys.argv[2]

    manager = VectorDBManager()
    manager.restore_collection_from_snapshot(collection, snapshot_name)
    print(f"Restored collection '{collection}' from snapshot '{snapshot_name}'")


if __name__ == "__main__":
    main()
