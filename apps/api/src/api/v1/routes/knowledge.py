from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from apps.api.src.core.database import get_db
from apps.api.src.core.models import KnowledgeSource, KanoonCredentials
from apps.api.src.api.v1.schemas.knowledge import (
    KnowledgeSourceResponse,
    KnowledgeSourceCreate,
    KanoonCredentialsResponse,
    KanoonCredentialsCreate,
)

router = APIRouter()


@router.post("/sources", response_model=KnowledgeSourceResponse, status_code=status.HTTP_201_CREATED)
async def create_knowledge_source(
    source_data: KnowledgeSourceCreate,
    db: AsyncSession = Depends(get_db),
):
    source = KnowledgeSource(
        name=source_data.name,
        source_type=source_data.source_type,
        source_category=source_data.source_category,
        document_id=source_data.document_id,
        content=source_data.content,
        metadata=source_data.metadata,
    )
    db.add(source)
    await db.commit()
    await db.refresh(source)
    return KnowledgeSourceResponse.model_validate(source)


@router.get("/sources", response_model=list[KnowledgeSourceResponse])
async def list_knowledge_sources(
    skip: int = 0,
    limit: int = 20,
    source_type: str | None = None,
    source_category: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(KnowledgeSource)
    
    if source_type:
        query = query.where(KnowledgeSource.source_type == source_type)
    if source_category:
        query = query.where(KnowledgeSource.source_category == source_category)
    
    query = query.offset(skip).limit(limit).order_by(KnowledgeSource.created_at.desc())
    result = await db.execute(query)
    sources = result.scalars().all()
    
    return [KnowledgeSourceResponse.model_validate(s) for s in sources]


@router.get("/sources/{source_id}", response_model=KnowledgeSourceResponse)
async def get_knowledge_source(
    source_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(KnowledgeSource).where(KnowledgeSource.id == source_id)
    )
    source = result.scalar_one_or_none()
    
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge source not found",
        )
    
    return KnowledgeSourceResponse.model_validate(source)


@router.delete("/sources/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_knowledge_source(
    source_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(KnowledgeSource).where(KnowledgeSource.id == source_id)
    )
    source = result.scalar_one_or_none()
    
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge source not found",
        )
    
    await db.delete(source)
    await db.commit()


@router.post("/kanoon/credentials", response_model=KanoonCredentialsResponse, status_code=status.HTTP_201_CREATED)
async def set_kanoon_credentials(
    credentials_data: KanoonCredentialsCreate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(KanoonCredentials).where(KanoonCredentials.is_active == True)
    )
    existing = result.scalars().all()
    
    for cred in existing:
        cred.is_active = False
    
    credentials = KanoonCredentials(
        api_key=credentials_data.api_key,
    )
    db.add(credentials)
    await db.commit()
    await db.refresh(credentials)
    
    return KanoonCredentialsResponse(
        id=credentials.id,
        is_active=credentials.is_active,
        last_verified=credentials.last_verified,
    )


@router.get("/kanoon/credentials", response_model=KanoonCredentialsResponse | None)
async def get_kanoon_credentials(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(KanoonCredentials)
        .where(KanoonCredentials.is_active == True)
        .order_by(KanoonCredentials.created_at.desc())
    )
    credentials = result.scalar_one_or_none()
    
    if not credentials:
        return None
    
    return KanoonCredentialsResponse(
        id=credentials.id,
        is_active=credentials.is_active,
        last_verified=credentials.last_verified,
    )