"""
Knowledge Update Models

This module defines the data models for knowledge updates on docsets.
Knowledge updates track changes to documentation within a docset.
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, field_validator
from enum import Enum


class UpdateType(str, Enum):
    """Enum for knowledge update types."""
    NEW = "new"
    UPDATED = "updated"
    DELETED = "deleted"


class KnowledgeUpdateBase(BaseModel):
    """Base model for knowledge update."""
    title: str = Field(..., description="Title of the knowledge update")
    description: str = Field(..., description="Description of what was updated")
    update_type: UpdateType = Field(..., description="Type of update: 'new', 'updated', or 'deleted'")

    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        """Validate that title is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty or contain only whitespace')
        return v.strip()

    @field_validator('description')
    @classmethod
    def validate_description(cls, v):
        """Validate that description is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Description cannot be empty or contain only whitespace')
        return v.strip()


class KnowledgeUpdate(KnowledgeUpdateBase):
    """Model for knowledge update response."""
    id: int = Field(..., description="Unique identifier for the knowledge update")
    docset_id: str = Field(..., description="ID of the docset this update belongs to")
    agent_id: str = Field(..., description="ID of the agent associated with this update")
    workspace_id: str = Field(..., description="ID of the workspace this update belongs to")
    timestamp: datetime = Field(..., description="Timestamp when the update was created")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class KnowledgeUpdateListResponse(BaseModel):
    """Response model for list of knowledge updates."""
    updates: List[KnowledgeUpdate] = Field(
        ...,
        description="List of knowledge updates, ordered by timestamp (most recent first)"
    )
    total: int = Field(..., description="Total number of updates returned")
    docset_id: str = Field(..., description="ID of the docset these updates belong to")
    agent_id: str = Field(..., description="ID of the agent")
    workspace_id: str = Field(..., description="ID of the workspace")

