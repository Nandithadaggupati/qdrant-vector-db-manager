from typing import Any, Dict, List, Iterable, Optional

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    ScoredPoint,
)

from src.config import settings
from src.models import VectorRecord


class VectorDBManager:
    def __init__(self) -> None:
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )

    def create_collection(self, name: str, vector_size: int, distance: str) -> None:
        distance_map = {
            "cosine": Distance.COSINE,
            "dot": Distance.DOT,
            "euclidean": Distance.EUCLID,
        }
        dist_enum = distance_map.get(distance.lower())
        if dist_enum is None:
            raise ValueError(f"Unsupported distance metric: {distance}")

        self.client.recreate_collection(
            collection_name=name,
            vectors_config=VectorParams(size=vector_size, distance=dist_enum),
        )

    def list_collections(self) -> List[str]:
        collections = self.client.get_collections()
        return [c.name for c in collections.collections]

    def get_collection_info(self, name: str) -> Dict[str, Any]:
        info = self.client.get_collection(collection_name=name)
        return {
            "status": str(info.status),
        }

    def delete_collection(self, name: str) -> None:
        self.client.delete_collection(collection_name=name)

    def upsert_point(self, collection: str, record: VectorRecord) -> None:
        point = PointStruct(
            id=1,  # demo: fixed integer ID
            vector=record.vector,
            payload=record.metadata.model_dump(),
        )
        self.client.upsert(
            collection_name=collection,
            points=[point],
        )

    def upsert_points_batch(self, collection: str, records: Iterable[VectorRecord]) -> None:
        points: List[PointStruct] = []
        next_id = 1
        for record in records:
            points.append(
                PointStruct(
                    id=next_id,
                    vector=record.vector,
                    payload=record.metadata.model_dump(),
                )
            )
            next_id += 1
        self.client.upsert(
            collection_name=collection,
            points=points,
        )

    def get_point_by_id(self, collection: str, point_id: str) -> Optional[dict]:
        result = self.client.retrieve(
            collection_name=collection,
            ids=[point_id],
            with_payload=True,
            with_vectors=True,
        )
        if not result:
            return None
        point = result[0]
        return {
            "id": point.id,
            "vector": point.vector,
            "payload": point.payload,
        }

    def delete_points(self, collection: str, ids: Iterable[str]) -> None:
        self.client.delete(
            collection_name=collection,
            points=list(ids),
        )

    def delete_by_document_id(self, collection: str, document_id: str) -> None:
        cond = FieldCondition(
            key="document_id",
            match=MatchValue(value=document_id),
        )
        self.client.delete(
            collection_name=collection,
            points_selector=Filter(must=[cond]),
        )

    def search(
        self,
        collection: str,
        query_vector: List[float],
        top_k: int = 5,
        document_id: Optional[str] = None,
        source: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        must_conditions: List[FieldCondition] = []

        if document_id is not None:
            must_conditions.append(
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id),
                )
            )

        if source is not None:
            must_conditions.append(
                FieldCondition(
                    key="source",
                    match=MatchValue(value=source),
                )
            )

        query_filter: Optional[Filter] = None
        if must_conditions:
            query_filter = Filter(must=must_conditions)

        results: List[ScoredPoint] = self.client.query_points(
            collection_name=collection,
            query=query_vector,
            query_filter=query_filter,
            limit=top_k,
        ).points

        output: List[Dict[str, Any]] = []
        for point in results:
            output.append(
                {
                    "id": point.id,
                    "score": point.score,
                    "payload": point.payload,
                }
            )
        return output

    def snapshot_collection(self, collection: str) -> Dict[str, Any]:
        return self.client.create_snapshot(
            collection_name=collection
        ).dict()

    def list_snapshots(self, collection: str) -> List[Dict[str, Any]]:
        snapshots = self.client.list_snapshots(collection_name=collection)
        return [s.dict() for s in snapshots]

    def delete_snapshot(self, collection: str, snapshot_name: str) -> None:
        self.client.delete_snapshot(
            collection_name=collection,
            snapshot_name=snapshot_name,
        )

    # NOTE: Restore from snapshot is environment-dependent and requires
    # a URL-accessible snapshot location. Implementation is left as
    # future work due to qdrant-client + HTTP restore semantics.
    #
    # def restore_collection_from_snapshot(self, collection: str, snapshot_name: str) -> None:
    #     ...
