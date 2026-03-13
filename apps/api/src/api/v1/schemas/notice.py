from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from enum import Enum


class NoticeStatus(str, Enum):
    DRAFT = "draft"
    PROCESSING = "processing"
    ISSUES_IDENTIFIED = "issues_identified"
    DRAFTING = "drafting"
    READY_FOR_REVIEW = "ready_for_review"
    APPROVED = "approved"
    EXPORTED = "exported"


class NoticeType(str, Enum):
    SECTION_139_1 = "section_139_1"
    SECTION_143_1 = "section_143_1"
    SECTION_154 = "section_154"
    SECTION_245 = "section_245"
    SECTION_248 = "section_248"
    SECTION_263 = "section_263"
    SECTION_264 = "section_264"
    OTHER = "other"


class NoticeCreate(BaseModel):
    notice_type: Optional[NoticeType] = None
    pan: Optional[str] = None
    assessment_year: Optional[str] = None
    financial_year: Optional[str] = None


class NoticeResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    status: NoticeStatus
    notice_type: Optional[NoticeType] = None
    pan: Optional[str] = None
    din: Optional[str] = None
    assessment_year: Optional[str] = None
    financial_year: Optional[str] = None
    notice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    is_document_only: bool = False
    is_checklist_mode: bool = False
    
    model_config = {"from_attributes": True}


class NoticeListResponse(BaseModel):
    items: list[NoticeResponse]
    total: int


class NoticeUpdate(BaseModel):
    status: Optional[NoticeStatus] = None
    notice_type: Optional[NoticeType] = None
    pan: Optional[str] = None
    din: Optional[str] = None
    assessment_year: Optional[str] = None
    financial_year: Optional[str] = None
    notice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    is_document_only: Optional[bool] = None
    is_checklist_mode: Optional[bool] = None


class IssueStatus(str, Enum):
    IDENTIFIED = "identified"
    EVIDENCE_MAPPED = "evidence_mapped"
    DRAFTING = "drafting"
    DRAFTED = "drafted"
    READY_FOR_REVIEW = "ready_for_review"
    APPROVED = "approved"


class IssueCreate(BaseModel):
    notice_id: UUID
    issue_number: int
    title: str
    description: Optional[str] = None
    issue_type: Optional[str] = None
    section_reference: Optional[str] = None
    is_document_request: bool = False
    checklist_items: Optional[list] = None
    raw_text_segment: Optional[str] = None


class IssueResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    notice_id: UUID
    issue_number: int
    status: IssueStatus
    title: str
    description: Optional[str] = None
    issue_type: Optional[str] = None
    section_reference: Optional[str] = None
    is_document_request: bool
    checklist_items: Optional[list] = None
    raw_text_segment: Optional[str] = None
    
    model_config = {"from_attributes": True}


class IssueUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    issue_type: Optional[str] = None
    section_reference: Optional[str] = None
    is_document_request: Optional[bool] = None
    checklist_items: Optional[list] = None
    status: Optional[IssueStatus] = None