# Active Context: Tax Notice Agent MVP

## Current State

**Project Status**: Phase 0 - Foundation in progress

The project is being built as a modular monorepo with:
- Python FastAPI backend (`apps/api`)
- Next.js frontend (`apps/web`)
- Modular packages for domain-specific functionality

## Recently Completed

- [x] Initial Python/FastAPI backend project setup
- [x] PostgreSQL database models with SQLAlchemy 2.x
- [x] Core domain models (Notice, Document, NoticeIssue, EvidenceSpan, etc.)
- [x] API routes (health, notices, documents, knowledge)
- [x] Docker and docker-compose setup
- [x] Configuration management with Pydantic Settings

## Current Structure

```
/apps
  /api                    # FastAPI backend
    /src
      /core               # Config, Database, Models, Logging
      /api/v1             # API Routes and Schemas
    pyproject.toml
    Dockerfile
    config.toml
  /web                    # Next.js frontend (to be built)
/packages                 # Modular packages (to be filled)
/infrastructure           # Docker, Terraform configs
docker-compose.yml
```

## Quick Start (Backend Only)

### Prerequisites
- Python 3.12
- PostgreSQL (or Docker)

### Run Locally
```bash
cd apps/api
pip install -r requirements.txt  # or use poetry
uvicorn apps.api.src.main:app --reload
```

### With Docker
```bash
docker-compose up -d
```

## Available API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/v1/health | Health check |
| POST | /api/v1/notices | Create notice |
| GET | /api/v1/notices | List notices |
| GET | /api/v1/notices/{id} | Get notice |
| POST | /api/v1/documents/upload | Upload document |
| POST | /api/v1/knowledge/sources | Create knowledge source |

## Pending Work

- [ ] Phase 1: Document ingestion and PDF extraction
- [ ] Phase 2: OCR abstraction for scanned documents
- [ ] Phase 3: Notice parsing and metadata extraction
- [ ] Phase 4: Multi-issue segmentation
- [ ] Phase 5-11: Continue with remaining phases

## Session History

| Date | Changes |
|------|---------|
| Initial | Base Next.js template started |
| Today | Phase 0 foundation - backend setup complete |