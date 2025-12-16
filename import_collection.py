import json
from typing import Iterable, List

from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

from src.config import settings


def import_collection(
    collection: str,
    input_path: str,
    batch_size: int = 100,
) -> None:
    client = QdrantClient(
        host=settings.qdrant_host,
        port=settings.qdrant_port,
    )

    def batched(iterable: Iterable, n: int) -> Iterable[List]:
        batch: List = []
        for item in iterable:
            batch.append(item)
            if len(batch) == n:
                yield batch
                batch = []
        if batch:
            yield batch

    with open(input_path, "r", encoding="utf-8") as f:
        all_points = []
        for line in f:
            data = json.loads(line)
            all_points.append(
                PointStruct(
                    id=data["id"],
                    vector=data["vector"],
                    payload=data["payload"],
                )
            )

    total = 0
    for batch in batched(all_points, batch_size):
        client.upsert(
            collection_name=collection,
            points=batch,
        )
        total += len(batch)

    print(f"Imported {total} points into '{collection}' from {input_path}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        print("Usage: python import_collection.py <collection_name> <input_file.jsonl>")
        sys.exit(1)

    import_collection(sys.argv[1], sys.argv[2])
