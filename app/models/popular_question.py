"""
Data models for popular questions.

This module defines the Pydantic models for popular questions API.
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class PopularQuestion(BaseModel):
    """Model for a popular question."""
    id: int = Field(..., description="Unique identifier for the question")
    question: str = Field(..., description="The question text")
    frequency: int = Field(..., ge=0, description="Number of times this question has been asked")
    docset_id: str = Field(..., description="ID of the docset this question belongs to")
    workspace_id: str = Field(..., description="ID of the workspace")
    agent_id: str = Field(..., description="ID of the agent")
    user_id: str = Field(..., description="ID of the user")
    last_asked_at: datetime = Field(..., description="Timestamp when the question was last asked")
    created_at: datetime = Field(..., description="Timestamp when the question was first asked")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PopularQuestionsResponse(BaseModel):
    """Response model for list of popular questions."""
    questions: List[PopularQuestion] = Field(
        ...,
        description="List of popular questions ordered by frequency (descending)"
    )
    total: int = Field(..., description="Total number of popular questions returned")
    docset_id: str = Field(..., description="ID of the docset")
    workspace_id: str = Field(..., description="ID of the workspace")
    agent_id: str = Field(..., description="ID of the agent")
    user_id: str = Field(..., description="ID of the user")

