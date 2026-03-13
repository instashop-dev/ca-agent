from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from apps.api.src.core.database import get_db
from apps.api.src.core.models import Notice, NoticeIssue
from apps.api.src.api.v1.schemas.notice import (
    NoticeCreate,
    NoticeResponse,
    NoticeListResponse,
    NoticeUpdate,
    IssueCreate,
    IssueResponse,
    IssueUpdate,
)

router = APIRouter()


@router.post("/", response_model=NoticeResponse, status_code=status.HTTP_201_CREATED)
async def create_notice(
    notice_data: NoticeCreate,
    db: AsyncSession = Depends(get_db),
):
    notice = Notice(
        notice_type=notice_data.notice_type,
        pan=notice_data.pan,
        assessment_year=notice_data.assessment_year,
        financial_year=notice_data.financial_year,
    )
    db.add(notice)
    await db.commit()
    await db.refresh(notice)
    return notice


@router.get("/", response_model=NoticeListResponse)
async def list_notices(
    skip: int = 0,
    limit: int = 20,
    status_filter: str | None = None,
    pan: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Notice)
    
    if status_filter:
        query = query.where(Notice.status == status_filter)
    if pan:
        query = query.where(Notice.pan == pan)
    
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    query = query.offset(skip).limit(limit).order_by(Notice.created_at.desc())
    result = await db.execute(query)
    notices = result.scalars().all()
    
    return NoticeListResponse(
        items=[NoticeResponse.model_validate(n) for n in notices],
        total=total or 0,
    )


@router.get("/{notice_id}", response_model=NoticeResponse)
async def get_notice(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notice).where(Notice.id == notice_id)
    )
    notice = result.scalar_one_or_none()
    
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notice not found",
        )
    
    return NoticeResponse.model_validate(notice)


@router.patch("/{notice_id}", response_model=NoticeResponse)
async def update_notice(
    notice_id: str,
    notice_data: NoticeUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notice).where(Notice.id == notice_id)
    )
    notice = result.scalar_one_or_none()
    
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notice not found",
        )
    
    update_data = notice_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(notice, field, value)
    
    await db.commit()
    await db.refresh(notice)
    
    return NoticeResponse.model_validate(notice)


@router.delete("/{notice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notice(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notice).where(Notice.id == notice_id)
    )
    notice = result.scalar_one_or_none()
    
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notice not found",
        )
    
    await db.delete(notice)
    await db.commit()


@router.post("/{notice_id}/issues", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
async def create_issue(
    notice_id: str,
    issue_data: IssueCreate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notice).where(Notice.id == notice_id)
    )
    notice = result.scalar_one_or_none()
    
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notice not found",
        )
    
    issue = NoticeIssue(
        notice_id=notice.id,
        issue_number=issue_data.issue_number,
        title=issue_data.title,
        description=issue_data.description,
        issue_type=issue_data.issue_type,
        section_reference=issue_data.section_reference,
        is_document_request=issue_data.is_document_request,
        checklist_items=issue_data.checklist_items,
        raw_text_segment=issue_data.raw_text_segment,
    )
    db.add(issue)
    await db.commit()
    await db.refresh(issue)
    
    return IssueResponse.model_validate(issue)


@router.get("/{notice_id}/issues", response_model=list[IssueResponse])
async def list_issues(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(NoticeIssue)
        .where(NoticeIssue.notice_id == notice_id)
        .order_by(NoticeIssue.issue_number)
    )
    issues = result.scalars().all()
    
    return [IssueResponse.model_validate(i) for i in issues]


@router.patch("/{notice_id}/issues/{issue_id}", response_model=IssueResponse)
async def update_issue(
    notice_id: str,
    issue_id: str,
    issue_data: IssueUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(NoticeIssue)
        .where(NoticeIssue.id == issue_id, NoticeIssue.notice_id == notice_id)
    )
    issue = result.scalar_one_or_none()
    
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found",
        )
    
    update_data = issue_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(issue, field, value)
    
    await db.commit()
    await db.refresh(issue)
    
    return IssueResponse.model_validate(issue)