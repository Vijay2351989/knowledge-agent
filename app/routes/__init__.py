"""Routes package for the Knowledge Agent application."""

from app.routes.chat import router as chat_router
from app.routes.knowledge_update import router as knowledge_update_router
from app.routes.category import router as category_router
from app.routes.popular_question import router as popular_question_router
from app.routes.cache import router as cache_router
from app.routes.queue import router as queue_router
from app.routes.websocket import router as websocket_router

__all__ = [
    'chat_router',
    'knowledge_update_router',
    'category_router',
    'popular_question_router',
    'cache_router',
    'queue_router',
    'websocket_router'
]
