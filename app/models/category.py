"""
Category Models

This module defines the data models for categories within docsets.
Categories organize documents and track document counts.
"""

from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, field_validator


class CategoryBase(BaseModel):
    """Base model for category."""
    title: str = Field(..., description="Title of the category")

    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        """Validate that title is not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty or contain only whitespace')
        return v.strip()


class Category(CategoryBase):
    """Model for category response."""
    id: int = Field(..., description="Unique identifier for the category")
    docset_id: str = Field(..., description="ID of the docset this category belongs to")
    workspace_id: str = Field(..., description="ID of the workspace")
    agent_id: str = Field(..., description="ID of the agent")
    document_count: int = Field(0, ge=0, description="Number of documents associated with this category")
    created_at: datetime = Field(..., description="Timestamp when the category was created")
    updated_at: datetime = Field(..., description="Timestamp when the category was last updated")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CategoryListResponse(BaseModel):
    """Response model for list of categories."""
    categories: List[Category] = Field(
        ...,
        description="List of categories"
    )
    total: int = Field(..., description="Total number of categories returned")
    docset_id: str = Field(..., description="ID of the docset these categories belong to")
    workspace_id: str = Field(..., description="ID of the workspace")
    agent_id: str = Field(..., description="ID of the agent")


class CategoryCreate(CategoryBase):
    """Model for creating a new category."""
    docset_id: str = Field(..., description="ID of the docset this category belongs to")
    workspace_id: str = Field(..., description="ID of the workspace")
    agent_id: str = Field(..., description="ID of the agent")

    @field_validator('docset_id', 'workspace_id', 'agent_id')
    @classmethod
    def validate_ids(cls, v):
        """Validate that IDs are not empty or just whitespace."""
        if not v or not v.strip():
            raise ValueError('ID cannot be empty or contain only whitespace')
        return v.strip()

