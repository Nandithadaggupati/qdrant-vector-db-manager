import sys
from src.vector_db_manager import VectorDBManager


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: backup_collection.py <collection_name>")
        raise SystemExit(1)

    collection = sys.argv[1]
    manager = VectorDBManager()
    snap_info = manager.snapshot_collection(collection)
    print("Created snapshot:", snap_info)


if __name__ == "__main__":
    main()
