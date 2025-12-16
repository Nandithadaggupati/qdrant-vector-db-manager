import json
from typing import Optional, List

from qdrant_client import QdrantClient
from qdrant_client.models import Filter
from src.config import settings


def export_collection(
    collection: str,
    output_path: str,
    batch_size: int = 100,
    scroll_filter: Optional[Filter] = None,
) -> None:
    client = QdrantClient(
        host=settings.qdrant_host,
        port=settings.qdrant_port,
    )

    offset = None
    total = 0

    with open(output_path, "w", encoding="utf-8") as f:
        while True:
            points, offset = client.scroll(
                collection_name=collection,
                scroll_filter=scroll_filter,
                limit=batch_size,
                with_payload=True,
                with_vectors=True,
                offset=offset,
            )

            if not points:
                break

            for p in points:
                record = {
                    "id": p.id,
                    "vector": p.vector,
                    "payload": p.payload,
                }
                f.write(json.dumps(record) + "\n")
                total += 1

            if offset is None:
                break

    print(f"Exported {total} points from '{collection}' to {output_path}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        print("Usage: python export_collection.py <collection_name> <output_file.jsonl>")
        sys.exit(1)

    export_collection(sys.argv[1], sys.argv[2])
