"""Models package for the Knowledge Agent application."""

from app.models.chat import (
    ChatThread,
    ChatThreadCreateRequest,
    ChatThreadUpdate,
    ChatMessage,
    ChatMessageCreate,
    ChatMessageUpdate,
    MessageResponsePair,
    ChatThreadWithMessages,
    AssistantResponse,
    AssistantMessageWithConfidence
)

from app.models.knowledge_update import (
    KnowledgeUpdate,
    KnowledgeUpdateListResponse,
    UpdateType
)

from app.models.category import (
    Category,
    CategoryCreate,
    CategoryListResponse
)

from app.models.popular_question import (
    PopularQuestion,
    PopularQuestionsResponse
)

__all__ = [
    # Chat models
    'ChatThread',
    'ChatThreadCreateRequest',
    'ChatThreadUpdate',
    'ChatMessage',
    'ChatMessageCreate',
    'ChatMessageUpdate',
    'MessageResponsePair',
    'ChatThreadWithMessages',
    'AssistantResponse',
    'AssistantMessageWithConfidence',
    # Knowledge update models
    'KnowledgeUpdate',
    'KnowledgeUpdateListResponse',
    'UpdateType',
    # Category models
    'Category',
    'CategoryCreate',
    'CategoryListResponse',
    # Popular question models
    'PopularQuestion',
    'PopularQuestionsResponse'
]
