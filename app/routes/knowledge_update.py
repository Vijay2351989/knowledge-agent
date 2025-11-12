"""
Knowledge Update Routes

This module defines the API endpoints for knowledge updates on docsets.
"""

import logging
from fastapi import APIRouter, HTTPException, status, Depends, Query
from app.models.knowledge_update import KnowledgeUpdateListResponse
from app.auth import verify_api_key

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/knowledge-updates",
    tags=["Knowledge Updates"]
)



# ============================================================================
# KNOWLEDGE UPDATE ENDPOINTS
# ============================================================================

@router.get("/docsets/{docset_id}", response_model=KnowledgeUpdateListResponse)
def get_docset_knowledge_updates(
    docset_id: str,
    agent_id: str = Query(..., description="ID of the agent"),
    workspace_id: str = Query(..., description="ID of the workspace"),
    limit: int = Query(5, ge=1, le=100, description="Number of updates to return (default: 5, max: 100)"),
    api_key: str = Depends(verify_api_key)
):
    """
    Get the last N knowledge updates for a specific docset.
    
    Returns the most recent knowledge updates for a docset, ordered by timestamp
    (most recent first). By default, returns the last 5 updates.
    
    **Path Parameters:**
    - `docset_id` (str): ID of the docset to get updates for
    
    **Query Parameters:**
    - `agent_id` (str, required): ID of the agent
    - `workspace_id` (str, required): ID of the workspace
    - `limit` (int, optional): Number of updates to return (default: 5, min: 1, max: 100)
    
    **Returns:**
    - `KnowledgeUpdateListResponse` containing:
      - `updates`: List of knowledge updates with the following fields:
        - `id`: Unique identifier for the update
        - `title`: Title of the knowledge update
        - `description`: Description of what was updated
        - `update_type`: Type of update ('new', 'updated', or 'deleted')
        - `timestamp`: ISO 8601 formatted timestamp when the update was created
        - `docset_id`: ID of the docset
        - `agent_id`: ID of the agent
        - `workspace_id`: ID of the workspace
      - `total`: Total number of updates returned
      - `docset_id`: ID of the docset
      - `agent_id`: ID of the agent
      - `workspace_id`: ID of the workspace
    
    **Errors:**
    - 400: Invalid parameters (e.g., invalid limit value)
    - 404: Docset not found
    - 500: Internal server error
    
    **Requires:** X-API-Key header
    
    **Example Request:**
    ```
    GET /knowledge-updates/docsets/docset-123?agent_id=agent-456&workspace_id=workspace-789&limit=5
    X-API-Key: your-api-key
    ```
    
    **Example Response:**
    ```json
    {
      "updates": [
        {
          "id": 1,
          "title": "Added new API documentation",
          "description": "Comprehensive REST API documentation has been added with examples",
          "update_type": "new",
          "timestamp": "2025-11-11T10:30:00Z",
          "docset_id": "docset-123",
          "agent_id": "agent-456",
          "workspace_id": "workspace-789"
        },
        {
          "id": 2,
          "title": "Updated installation guide",
          "description": "Updated installation guide with new Windows 11 instructions",
          "update_type": "updated",
          "timestamp": "2025-11-11T09:15:00Z",
          "docset_id": "docset-123",
          "agent_id": "agent-456",
          "workspace_id": "workspace-789"
        },
        {
          "id": 3,
          "title": "Removed deprecated endpoints",
          "description": "Removed documentation for deprecated v1 API endpoints",
          "update_type": "deleted",
          "timestamp": "2025-11-11T08:00:00Z",
          "docset_id": "docset-123",
          "agent_id": "agent-456",
          "workspace_id": "workspace-789"
        }
      ],
      "total": 3,
      "docset_id": "docset-123",
      "agent_id": "agent-456",
      "workspace_id": "workspace-789"
    }
    ```
    
    **Implementation Notes:**
    - This endpoint is currently a specification only and needs implementation
    - The implementation should:
      1. Validate that the docset exists
      2. Verify that the agent_id and workspace_id have access to the docset
      3. Query the database for the last N updates for the docset
      4. Order results by timestamp descending (most recent first)
      5. Return the updates in the specified format
    """
    # TODO: Implement the actual logic
    # This is just a specification - implementation needed
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="This endpoint is not yet implemented. This is a specification only."
    )


