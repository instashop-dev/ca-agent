from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import uuid4
import os
import aiofiles

from apps.api.src.core.database import get_db
from apps.api.src.core.config import settings
from apps.api.src.core.models import Document, DocumentType
from apps.api.src.api.v1.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    DocumentUploadResponse,
)

router = APIRouter()


def get_document_type_from_mime(mime_type: str) -> DocumentType:
    if "pdf" in mime_type.lower():
        return DocumentType.NOTICE
    return DocumentType.SUPPORTING


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type: DocumentType = DocumentType.NOTICE,
    db: AsyncSession = Depends(get_db),
):
    file_id = uuid4()
    file_ext = os.path.splitext(file.filename)[1]
    safe_filename = f"{file_id}{file_ext}"
    
    os.makedirs(settings.storage.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.storage.upload_dir, safe_filename)
    
    async with aiofiles.open(file_path, "wb") as f:
        content = await file.read()
        await f.write(content)
    
    document = Document(
        id=file_id,
        filename=safe_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        mime_type=file.content_type or "application/octet-stream",
        document_type=document_type,
    )
    
    db.add(document)
    await db.commit()
    await db.refresh(document)
    
    return DocumentUploadResponse(
        id=document.id,
        filename=document.original_filename,
        file_path=document.file_path,
        file_size=document.file_size,
        mime_type=document.mime_type,
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    skip: int = 0,
    limit: int = 20,
    document_type: DocumentType | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Document)
    
    if document_type:
        query = query.where(Document.document_type == document_type)
    
    query = query.offset(skip).limit(limit).order_by(Document.created_at.desc())
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return DocumentListResponse(
        items=[DocumentResponse.model_validate(d) for d in documents],
        total=len(documents),
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    return DocumentResponse.model_validate(document)


@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    if not os.path.exists(document.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on disk",
        )
    
    return FileResponse(
        path=document.file_path,
        filename=document.original_filename,
        media_type=document.mime_type,
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    await db.delete(document)
    await db.commit()