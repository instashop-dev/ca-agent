from .health import router as health_router
from .notices import router as notices_router
from .documents import router as documents_router
from .knowledge import router as knowledge_router

__all__ = ["health_router", "notices_router", "documents_router", "knowledge_router"]