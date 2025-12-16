from src.vector_db_manager import VectorDBManager


def main() -> None:
    manager = VectorDBManager()
    manager.create_collection("test_collection", vector_size=4, distance="cosine")
    print("Collections:", manager.list_collections())
    info = manager.get_collection_info("test_collection")
    print("Info:", info)
    manager.delete_collection("test_collection")
    print("Deleted test_collection")


if __name__ == "__main__":
    main()
