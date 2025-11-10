from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime


class ChatThreadBase(BaseModel):
    """Base model for chat thread."""
    title: str = Field(..., description="Title of the chat thread")
    description: Optional[str] = Field(None, description="Optional description of the chat thread")
    user_id: str = Field(..., description="ID of the user who owns this thread (from external system)")
    workspace_id: str = Field(..., description="ID of the workspace this thread belongs to")
    agent_id: str = Field(..., description="ID of the agent this thread is associated with")

    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        """Validate that title is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('user_id')
    @classmethod
    def validate_user_id(cls, v):
        """Validate that user_id is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('user_id cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('workspace_id')
    @classmethod
    def validate_workspace_id(cls, v):
        """Validate that workspace_id is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('workspace_id cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('agent_id')
    @classmethod
    def validate_agent_id(cls, v):
        """Validate that agent_id is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('agent_id cannot be empty or contain only whitespace')
        return v.strip()


class ChatThreadCreate(ChatThreadBase):
    """Model for creating a new chat thread."""
    pass


class ChatThreadUpdate(BaseModel):
    """Model for updating a chat thread.

    Only title, description, and status can be updated.
    user_id, workspace_id, and agent_id are immutable and cannot be changed.
    """
    title: Optional[str] = Field(None, description="Updated title of the chat thread (cannot be empty if provided)")
    description: Optional[str] = Field(None, description="Updated description of the chat thread (cannot be empty if provided)")
    status: Optional[str] = Field(None, description="Updated status of the thread: 'in_progress' or 'archived'")

    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        """Validate that title is not empty or just whitespace if provided."""
        if v is not None and (not v or not v.strip()):
            raise ValueError('Title cannot be empty or contain only whitespace')
        return v.strip() if v else None

    @field_validator('description')
    @classmethod
    def validate_description(cls, v):
        """Validate that description is not empty or just whitespace if provided."""
        if v is not None and (not v or not v.strip()):
            raise ValueError('Description cannot be empty or contain only whitespace')
        return v.strip() if v else None

    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        """Validate that status is one of the allowed values if provided."""
        if v is not None and v not in ['in_progress', 'archived']:
            raise ValueError("Status must be 'in_progress' or 'archived'")
        return v


class ChatThread(ChatThreadBase):
    """Model for chat thread response."""
    id: int = Field(..., description="Unique identifier for the chat thread")
    created_at: datetime = Field(..., description="Timestamp when the thread was created")
    updated_at: datetime = Field(..., description="Timestamp when the thread was last updated")
    message_count: int = Field(default=0, description="Number of messages in this thread")
    status: str = Field(default="archived", description="Status of the thread: 'in_progress' or 'archived'")

    class Config:
        from_attributes = True


class ChatThreadCreateRequest(BaseModel):
    """Request model for creating a new chat thread."""
    title: str = Field(..., description="Title of the chat thread")
    description: Optional[str] = Field(None, description="Optional description of the chat thread")
    user_id: str = Field(..., description="ID of the user creating this thread (from external system)")
    workspace_id: str = Field(..., description="ID of the workspace this thread belongs to")
    agent_id: str = Field(..., description="ID of the agent this thread is associated with")

    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        """Validate that title is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('user_id')
    @classmethod
    def validate_user_id(cls, v):
        """Validate that user_id is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('user_id cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('workspace_id')
    @classmethod
    def validate_workspace_id(cls, v):
        """Validate that workspace_id is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('workspace_id cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('agent_id')
    @classmethod
    def validate_agent_id(cls, v):
        """Validate that agent_id is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('agent_id cannot be empty or contain only whitespace')
        return v.strip()


class ChatMessageBase(BaseModel):
    """Base model for chat message."""
    content: str = Field(..., description="Content of the message")
    role: str = Field(..., description="Role of the sender: 'user' or 'assistant'")
    is_flagged: bool = Field(default=False, description="Whether this message is flagged for review")

    @field_validator('content')
    @classmethod
    def validate_content(cls, v):
        """Validate that content is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Content cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('role')
    @classmethod
    def validate_role(cls, v):
        """Validate that role is one of the allowed values."""
        if v not in ['user', 'assistant']:
            raise ValueError("Role must be 'user' or 'assistant'")
        return v


class ChatMessageCreate(BaseModel):
    """Model for creating a new chat message.

    Only accepts content and role. Other fields like is_flagged are set by the system.
    """
    content: str = Field(..., description="Content of the message")
    role: str = Field(..., description="Role of the sender: 'user' or 'assistant'")

    @field_validator('content')
    @classmethod
    def validate_content(cls, v):
        """Validate that content is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Content cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('role')
    @classmethod
    def validate_role(cls, v):
        """Validate that role is one of the allowed values."""
        if v not in ['user', 'assistant']:
            raise ValueError("Role must be 'user' or 'assistant'")
        return v


class ChatMessageUpdate(BaseModel):
    """Model for updating a chat message."""
    is_flagged: bool = Field(..., description="Flag status of the message")


class ChatMessage(ChatMessageBase):
    """Model for chat message response."""
    id: int = Field(..., description="Unique identifier for the message")
    thread_id: int = Field(..., description="ID of the chat thread this message belongs to")
    created_at: datetime = Field(..., description="Timestamp when the message was created")

    class Config:
        from_attributes = True


class AssistantResponse(ChatMessageBase):
    """Model for assistant response message."""
    id: int = Field(..., description="Unique identifier for the response message")
    thread_id: int = Field(..., description="ID of the chat thread this response belongs to")
    created_at: datetime = Field(..., description="Timestamp when the response was created")
    confidence_level: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Confidence level of the response (0.0 to 1.0). "
                    "0.0 = low confidence, 1.0 = high confidence"
    )

    class Config:
        from_attributes = True


class MessageResponsePair(BaseModel):
    """Model for a user message paired with its assistant response."""
    user_message: ChatMessage = Field(..., description="The user's message")
    assistant_response: Optional[AssistantResponse] = Field(
        None,
        description="The assistant's response to the user message. None if no response yet."
    )


class ChatThreadWithMessages(ChatThread):
    """Model for chat thread with all its message-response pairs."""
    message_pairs: List[MessageResponsePair] = Field(
        default_factory=list,
        description="List of message-response pairs in this thread, ordered by creation time"
    )

    class Config:
        from_attributes = True


class AssistantMessageWithConfidence(BaseModel):
    """Model for assistant message with confidence level."""
    content: str = Field(..., description="Content of the assistant's response")
    confidence_level: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence level of the response (0.0 to 1.0). "
                    "0.0-0.33 = low confidence, 0.34-0.66 = medium confidence, 0.67-1.0 = high confidence"
    )
    confidence_category: str = Field(
        ...,
        description="Confidence category: 'low', 'medium', or 'high' based on confidence_level"
    )


class ChatResponse(BaseModel):
    """Model for chat response from assistant."""
    message_pair: MessageResponsePair = Field(
        ...,
        description="The message-response pair containing user message and assistant response"
    )
    thread_id: int = Field(..., description="ID of the chat thread")
    confidence: Optional[AssistantMessageWithConfidence] = Field(
        None,
        description="Confidence information for the assistant's response"
    )


class ChatHistoryResponse(BaseModel):
    """Model for paginated chat history response."""
    threads: List[ChatThread] = Field(..., description="List of chat threads")
    total: int = Field(..., description="Total number of threads")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")

