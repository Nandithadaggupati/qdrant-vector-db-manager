from src.vector_db_manager import VectorDBManager
from src.models import VectorMetadata, VectorRecord


def main() -> None:
    manager = VectorDBManager()

    manager.create_collection("test_search", vector_size=4, distance="cosine")

    records = []
    for i in range(3):
        meta = VectorMetadata(
            document_id=f"doc-{i}",
            source="demo",
            tags=["search", f"idx-{i}"],
            created_at="2025-12-15T14:00:00Z",
        )
        rec = VectorRecord(
            id=f"dummy-{i}",
            vector=[0.1 * (i + 1), 0.2, 0.3, 0.4],
            metadata=meta,
        )
        records.append(rec)

    manager.upsert_points_batch("test_search", records)
    print("Inserted batch")

    results = manager.search(
        collection="test_search",
        query_vector=[0.15, 0.2, 0.3, 0.4],
        top_k=2,
        source="demo",
    )
    print("Search results:", results)

    # manager.delete_collection("test_search")
    # print("Deleted test_search")



if __name__ == "__main__":
    main()
