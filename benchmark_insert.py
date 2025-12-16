import time
import random
from typing import List

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from src.config import settings


def random_vector(dim: int) -> List[float]:
    return [random.random() for _ in range(dim)]


def run_benchmark(
    collection: str = "benchmark_collection",
    vector_size: int = 128,
    n_points: int = 10_000,
    batch_size: int = 500,
) -> None:
    client = QdrantClient(
        host=settings.qdrant_host,
        port=settings.qdrant_port,
    )

    # Create / recreate collection
    client.recreate_collection(
        collection_name=collection,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )

    print(f"Benchmark: inserting {n_points} points (dim={vector_size}) into '{collection}'")

    start = time.time()
    next_id = 1

    while next_id <= n_points:
        batch_points: List[PointStruct] = []
        for _ in range(batch_size):
            if next_id > n_points:
                break
            batch_points.append(
                PointStruct(
                    id=next_id,
                    vector=random_vector(vector_size),
                    payload={"source": "benchmark"},
                )
            )
            next_id += 1

        client.upsert(
            collection_name=collection,
            points=batch_points,
        )

    end = time.time()
    elapsed = end - start
    rps = n_points / elapsed if elapsed > 0 else 0.0

    print(f"Inserted {n_points} points in {elapsed:.2f} seconds (~{rps:.1f} points/sec)")


if __name__ == "__main__":
    run_benchmark()
