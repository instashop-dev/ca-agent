from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class KnowledgeSourceCreate(BaseModel):
    name: str
    source_type: str
    source_category: str
    document_id: Optional[UUID] = None
    content: Optional[str] = None
    metadata: Optional[dict] = None


class KnowledgeSourceResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    name: str
    source_type: str
    source_category: str
    document_id: Optional[UUID] = None
    content: Optional[str] = None
    chunk_count: int
    indexed: bool
    metadata: Optional[dict] = None
    
    model_config = {"from_attributes": True}


class KanoonCredentialsCreate(BaseModel):
    api_key: str


class KanoonCredentialsResponse(BaseModel):
    id: UUID
    is_active: bool
    last_verified: Optional[datetime] = None