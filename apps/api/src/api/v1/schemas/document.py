from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    NOTICE = "notice"
    REPLY = "reply"
    LAW_PDF = "law_pdf"
    CASE_LAW = "case_law"
    SUPPORTING = "supporting"
    KNOWLEDGE_SOURCE = "knowledge_source"


class DocumentResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    filename: str
    original_filename: str
    file_path: str
    file_size: int
    mime_type: str
    document_type: DocumentType
    is_scanned: bool
    extraction_method: Optional[str] = None
    extracted_text: Optional[str] = None
    extraction_confidence: Optional[float] = None
    page_count: Optional[int] = None
    
    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int


class DocumentUploadResponse(BaseModel):
    id: UUID
    filename: str
    file_path: str
    file_size: int
    mime_type: str