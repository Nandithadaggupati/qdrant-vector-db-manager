from typing import List, Optional

from pydantic import BaseModel, Field


class VectorMetadata(BaseModel):
    document_id: str = Field(..., description="Logical ID of the document")
    source: str = Field(..., description="Source of the document, e.g. 'web', 'pdf'")
    tags: List[str] = Field(default_factory=list, description="List of tags")
    created_at: Optional[str] = Field(
        default=None,
        description="ISO timestamp string, e.g. '2025-12-15T18:30:00Z'",
    )


class VectorRecord(BaseModel):
    id: str = Field(..., description="UUID of the vector/point")
    vector: List[float] = Field(..., description="Dense embedding vector")
    metadata: VectorMetadata
