"""
Category Routes

This module defines the API endpoints for categories within docsets.
"""

import logging
from fastapi import APIRouter, HTTPException, status, Depends, Query
from app.auth import verify_api_key
from app.models.category import (
    Category,
    CategoryListResponse,
    CategoryCreate
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)



# ============================================================================
# CATEGORY ENDPOINTS
# ============================================================================

@router.get("/docsets/{docset_id}", response_model=CategoryListResponse)
def get_docset_categories(
    docset_id: str,
    workspace_id: str = Query(..., description="ID of the workspace"),
    agent_id: str = Query(..., description="ID of the agent"),
    api_key: str = Depends(verify_api_key)
):
    """
    Get all categories for a specific docset.

    Returns all categories associated with a docset, workspace, and agent.
    Each category includes the count of documents associated with it.

    **Path Parameters:**
    - `docset_id` (str): ID of the docset to get categories for

    **Query Parameters:**
    - `workspace_id` (str, required): ID of the workspace
    - `agent_id` (str, required): ID of the agent

    **Returns:**
    - `CategoryListResponse` containing:
      - `categories`: List of categories with the following fields:
        - `id`: Unique identifier for the category
        - `title`: Title of the category
        - `document_count`: Number of documents in this category
        - `docset_id`: ID of the docset
        - `workspace_id`: ID of the workspace
        - `agent_id`: ID of the agent
        - `created_at`: ISO 8601 formatted timestamp when created
        - `updated_at`: ISO 8601 formatted timestamp when last updated
      - `total`: Total number of categories returned
      - `docset_id`: ID of the docset
      - `workspace_id`: ID of the workspace
      - `agent_id`: ID of the agent
    
    **Errors:**
    - 400: Invalid parameters
    - 404: Docset not found
    - 500: Internal server error
    
    **Requires:** X-API-Key header
    
    **Example Request:**
    ```
    GET /categories/docsets/docset-123?workspace_id=workspace-789&agent_id=agent-456
    X-API-Key: your-api-key
    ```

    **Example Response:**
    ```json
    {
      "categories": [
        {
          "id": 1,
          "title": "API Documentation",
          "document_count": 15,
          "docset_id": "docset-123",
          "workspace_id": "workspace-789",
          "agent_id": "agent-456",
          "created_at": "2025-11-10T10:00:00Z",
          "updated_at": "2025-11-11T10:30:00Z"
        },
        {
          "id": 2,
          "title": "Installation Guides",
          "document_count": 8,
          "docset_id": "docset-123",
          "workspace_id": "workspace-789",
          "agent_id": "agent-456",
          "created_at": "2025-11-10T11:00:00Z",
          "updated_at": "2025-11-11T09:15:00Z"
        },
        {
          "id": 3,
          "title": "Security Best Practices",
          "document_count": 12,
          "docset_id": "docset-123",
          "workspace_id": "workspace-789",
          "agent_id": "agent-456",
          "created_at": "2025-11-10T12:00:00Z",
          "updated_at": "2025-11-11T08:00:00Z"
        }
      ],
      "total": 3,
      "docset_id": "docset-123",
      "workspace_id": "workspace-789",
      "agent_id": "agent-456"
    }
    ```
    
    **Implementation Notes:**
    - This endpoint is currently a specification only and needs implementation
    - The implementation should:
      1. Validate that the docset exists
      2. Verify that the workspace_id and agent_id have access to the docset
      3. Query the database for all categories for the docset
      4. Calculate document counts for each category
      5. Return the categories in the specified format
    """
    # TODO: Implement the actual logic
    # This is just a specification - implementation needed
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="This endpoint is not yet implemented. This is a specification only."
    )


@router.post("/docsets/{docset_id}", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(
    docset_id: str,
    category: CategoryCreate,
    api_key: str = Depends(verify_api_key)
):
    """
    Create a new category for a docset.

    Creates a new category associated with a docset, workspace, and agent.
    The category will initially have a document count of 0.

    **Path Parameters:**
    - `docset_id` (str): ID of the docset to create a category for

    **Request Body:**
    - `title` (str, required): Title of the category (cannot be empty)
    - `docset_id` (str, required): ID of the docset (must match path parameter)
    - `workspace_id` (str, required): ID of the workspace
    - `agent_id` (str, required): ID of the agent
    
    **Returns:**
    - `Category` object with all fields including generated id, document_count (0), and timestamps
    
    **Errors:**
    - 400: Invalid request body or docset_id mismatch
    - 404: Docset not found
    - 409: Category with the same title already exists for this docset
    - 500: Internal server error
    
    **Requires:** X-API-Key header
    
    **Example Request:**
    ```json
    {
      "title": "Troubleshooting Guides",
      "docset_id": "docset-123",
      "workspace_id": "workspace-789",
      "agent_id": "agent-456"
    }
    ```

    **Example Response:**
    ```json
    {
      "id": 4,
      "title": "Troubleshooting Guides",
      "document_count": 0,
      "docset_id": "docset-123",
      "workspace_id": "workspace-789",
      "agent_id": "agent-456",
      "created_at": "2025-11-11T10:30:00Z",
      "updated_at": "2025-11-11T10:30:00Z"
    }
    ```
    
    **Implementation Notes:**
    - This endpoint is currently a specification only and needs implementation
    - The implementation should:
      1. Validate that docset_id in path matches docset_id in request body
      2. Validate that the docset exists
      3. Verify that the workspace_id and agent_id have access to the docset
      4. Check if a category with the same title already exists for this docset
      5. Create the category in the database with document_count = 0
      6. Return the created category with generated id and timestamps
    """
    # TODO: Implement the actual logic
    # This is just a specification - implementation needed
    
    # Validate that docset_id in path matches docset_id in request body
    if docset_id != category.docset_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Docset ID in path ({docset_id}) does not match docset ID in request body ({category.docset_id})"
        )
    
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="This endpoint is not yet implemented. This is a specification only."
    )

