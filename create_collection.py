from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from src.config import settings


def create_collection(name: str, vector_size: int = 4, distance: str = "cosine") -> None:
    distance_map = {
        "cosine": Distance.COSINE,
        "dot": Distance.DOT,
        "euclidean": Distance.EUCLID,
    }
    dist_enum = distance_map.get(distance.lower())
    if dist_enum is None:
        raise ValueError(f"Unsupported distance metric: {distance}")

    client = QdrantClient(
        host=settings.qdrant_host,
        port=settings.qdrant_port,
    )

    client.recreate_collection(
        collection_name=name,
        vectors_config=VectorParams(size=vector_size, distance=dist_enum),
    )
    print(f"Created collection: {name}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python create_collection.py <collection_name>")
        sys.exit(1)

    create_collection(sys.argv[1])
