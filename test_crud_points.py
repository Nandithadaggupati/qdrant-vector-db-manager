from src.vector_db_manager import VectorDBManager
from src.models import VectorMetadata, VectorRecord


def main() -> None:
    manager = VectorDBManager()

    manager.create_collection("test_points", vector_size=4, distance="cosine")

    meta = VectorMetadata(
        document_id="doc-1",
        source="demo",
        tags=["test", "example"],
        created_at="2025-12-15T14:00:00Z",
    )
    record = VectorRecord(
        id="dummy-uuid",
        vector=[0.1, 0.2, 0.3, 0.4],
        metadata=meta,
    )

    manager.upsert_point("test_points", record)
    print("Inserted one point")

    manager.delete_by_document_id("test_points", "doc-1")
    print("Deleted by document_id")

    manager.delete_collection("test_points")
    print("Deleted collection")


if __name__ == "__main__":
    main()
