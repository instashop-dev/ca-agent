import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import String, Text, DateTime, Enum as SQLEnum, ForeignKey, Integer, Float, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.api.src.core.database import Base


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


class IssueStatus(str, Enum):
    IDENTIFIED = "identified"
    EVIDENCE_MAPPED = "evidence_mapped"
    DRAFTING = "drafting"
    DRAFTED = "drafted"
    READY_FOR_REVIEW = "ready_for_review"
    APPROVED = "approved"


class DocumentType(str, Enum):
    NOTICE = "notice"
    REPLY = "reply"
    LAW_PDF = "law_pdf"
    CASE_LAW = "case_law"
    SUPPORTING = "supporting"
    KNOWLEDGE_SOURCE = "knowledge_source"


class EvidenceType(str, Enum):
    EXTRACTED_TEXT = "extracted_text"
    OCR_TEXT = "ocr_text"
    CITATION = "citation"
    REFERENCE = "reference"


class Notice(Base):
    __tablename__ = "notices"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    status: Mapped[NoticeStatus] = mapped_column(SQLEnum(NoticeStatus), default=NoticeStatus.DRAFT)
    notice_type: Mapped[Optional[NoticeType]] = mapped_column(SQLEnum(NoticeType), nullable=True)
    
    document_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    din: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    assessment_year: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    financial_year: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    notice_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    raw_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parsed_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    is_document_only: Mapped[bool] = mapped_column(Boolean, default=False)
    is_checklist_mode: Mapped[bool] = mapped_column(Boolean, default=False)
    
    issues: Mapped[list["NoticeIssue"]] = relationship("NoticeIssue", back_populates="notice", cascade="all, delete-orphan")
    documents: Mapped[list["NoticeDocument"]] = relationship("NoticeDocument", back_populates="notice", cascade="all, delete-orphan")
    drafts: Mapped[list["DraftVersion"]] = relationship("DraftVersion", back_populates="notice", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    filename: Mapped[str] = mapped_column(String(255))
    original_filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(512))
    file_size: Mapped[int] = mapped_column(Integer)
    mime_type: Mapped[str] = mapped_column(String(50))
    
    document_type: Mapped[DocumentType] = mapped_column(SQLEnum(DocumentType))
    
    is_scanned: Mapped[bool] = mapped_column(Boolean, default=False)
    extraction_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    extraction_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    page_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    doc_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    notices: Mapped[list["Notice"]] = relationship("Notice", back_populates="document")
    notice_documents: Mapped[list["NoticeDocument"]] = relationship("NoticeDocument", back_populates="document")


class NoticeDocument(Base):
    __tablename__ = "notice_documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    notice_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("notices.id"))
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"))
    
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    document_order: Mapped[int] = mapped_column(Integer, default=0)
    
    notice: Mapped["Notice"] = relationship("Notice", back_populates="notice_documents")
    document: Mapped["Document"] = relationship("Document", back_populates="notice_documents")


class NoticeIssue(Base):
    __tablename__ = "notice_issues"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    notice_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("notices.id"))
    
    issue_number: Mapped[int] = mapped_column(Integer)
    status: Mapped[IssueStatus] = mapped_column(SQLEnum(IssueStatus), default=IssueStatus.IDENTIFIED)
    
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    issue_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    section_reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    is_document_request: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_items: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    
    raw_text_segment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_page: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    end_page: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    start_line: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    end_line: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    notice: Mapped["Notice"] = relationship("Notice", back_populates="issues")
    evidence_spans: Mapped[list["EvidenceSpan"]] = relationship("EvidenceSpan", back_populates="issue", cascade="all, delete-orphan")
    retrieved_authorities: Mapped[list["RetrievedAuthority"]] = relationship("RetrievedAuthority", back_populates="issue", cascade="all, delete-orphan")
    drafts: Mapped[list["IssueDraft"]] = relationship("IssueDraft", back_populates="issue", cascade="all, delete-orphan")


class EvidenceSpan(Base):
    __tablename__ = "evidence_spans"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    issue_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("notice_issues.id"))
    
    evidence_type: Mapped[EvidenceType] = mapped_column(SQLEnum(EvidenceType))
    
    content: Mapped[str] = mapped_column(Text)
    source_document_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    page_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    line_start: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    line_end: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_x0: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_y0: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_x1: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_y1: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    
    issue: Mapped["NoticeIssue"] = relationship("NoticeIssue", back_populates="evidence_spans")


class RetrievedAuthority(Base):
    __tablename__ = "retrieved_authorities"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    issue_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("notice_issues.id"))
    knowledge_source_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("knowledge_sources.id"), nullable=True)
    
    source_type: Mapped[str] = mapped_column(String(50))
    source_name: Mapped[str] = mapped_column(String(255))
    citation: Mapped[str] = mapped_column(Text)
    relevance_score: Mapped[float] = mapped_column(Float)
    
    snippet: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    
    is_used_in_draft: Mapped[bool] = mapped_column(Boolean, default=False)
    
    issue: Mapped["NoticeIssue"] = relationship("NoticeIssue", back_populates="retrieved_authorities")
    knowledge_source: Mapped[Optional["KnowledgeSource"]] = relationship("KnowledgeSource", back_populates="retrieved_authorities")


class DraftVersion(Base):
    __tablename__ = "draft_versions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    notice_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("notices.id"))
    
    version_number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(50), default="draft")
    
    overall_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    document_checklist: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    document_status: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    is_current: Mapped[bool] = mapped_column(Boolean, default=False)
    
    notice: Mapped["Notice"] = relationship("Notice", back_populates="drafts")
    issue_drafts: Mapped[list["IssueDraft"]] = relationship("IssueDraft", back_populates="draft_version")


class IssueDraft(Base):
    __tablename__ = "issue_drafts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    issue_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("notice_issues.id"))
    draft_version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("draft_versions.id"))
    
    response_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    legal_arguments: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    evidence_references: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    suggested_documents: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    approval_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    issue: Mapped["NoticeIssue"] = relationship("NoticeIssue", back_populates="drafts")
    draft_version: Mapped["DraftVersion"] = relationship("DraftVersion", back_populates="issue_drafts")


class KnowledgeSource(Base):
    __tablename__ = "knowledge_sources"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    name: Mapped[str] = mapped_column(String(255))
    source_type: Mapped[str] = mapped_column(String(50))
    source_category: Mapped[str] = mapped_column(String(50))
    
    document_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    indexed: Mapped[bool] = mapped_column(Boolean, default=False)
    
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    retrieved_authorities: Mapped[list["RetrievedAuthority"]] = relationship("RetrievedAuthority", back_populates="knowledge_source")


class HistoricalResponse(Base):
    __tablename__ = "historical_responses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    pan: Mapped[str] = mapped_column(String(20))
    assessment_year: Mapped[str] = mapped_column(String(10))
    notice_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    notice_document_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    response_document_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    notice_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    response_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    is_successful: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    event_type: Mapped[str] = mapped_column(String(100))
    entity_type: Mapped[str] = mapped_column(String(50))
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    action: Mapped[str] = mapped_column(String(100))
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)


class ReviewDecision(Base):
    __tablename__ = "review_decisions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    draft_version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("draft_versions.id"))
    issue_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("notice_issues.id"), nullable=True)
    
    decision: Mapped[str] = mapped_column(String(50))
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewer_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)


class KanoonCredentials(Base):
    __tablename__ = "kanoon_credentials"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    api_key: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_verified: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)