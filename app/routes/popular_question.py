"""
API routes for popular questions.

This module defines the API endpoints for retrieving popular questions.
"""

import logging
from fastapi import APIRouter, HTTPException, status, Depends, Query
from app.models.popular_question import (
    PopularQuestion,
    PopularQuestionsResponse
)
from app.auth import verify_api_key

logger = logging.getLogger(__name__)

# Create router for popular questions
router = APIRouter(
    prefix="/popular-questions",
    tags=["popular-questions"],
    responses={
        404: {"description": "Not found"},
        500: {"description": "Internal server error"},
        501: {"description": "Not implemented"}
    }
)


@router.get("/docsets/{docset_id}", response_model=PopularQuestionsResponse)
def get_popular_questions(
    docset_id: str,
    workspace_id: str = Query(..., description="ID of the workspace"),
    agent_id: str = Query(..., description="ID of the agent"),
    user_id: str = Query(..., description="ID of the user"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of popular questions to return (default: 10, max: 100)"),
    api_key: str = Depends(verify_api_key)
):
    """
    Get popular questions for a specific docset.
    
    Returns the most frequently asked questions for a docset, workspace, agent, and user.
    Questions are ordered by frequency (most asked first).
    
    **Path Parameters:**
    - `docset_id` (str): ID of the docset to get popular questions for
    
    **Query Parameters:**
    - `workspace_id` (str, required): ID of the workspace
    - `agent_id` (str, required): ID of the agent
    - `user_id` (str, required): ID of the user
    - `limit` (int, optional): Maximum number of questions to return (default: 10, max: 100)
    
    **Returns:**
    - `PopularQuestionsResponse` containing:
      - `questions`: List of popular questions with the following fields:
        - `id`: Unique identifier for the question
        - `question`: The question text
        - `frequency`: Number of times this question has been asked
        - `docset_id`: ID of the docset
        - `workspace_id`: ID of the workspace
        - `agent_id`: ID of the agent
        - `user_id`: ID of the user
        - `last_asked_at`: ISO 8601 formatted timestamp when last asked
        - `created_at`: ISO 8601 formatted timestamp when first asked
      - `total`: Total number of popular questions returned
      - `docset_id`: ID of the docset
      - `workspace_id`: ID of the workspace
      - `agent_id`: ID of the agent
      - `user_id`: ID of the user
    
    **Ordering:**
    - Questions are ordered by `frequency` in descending order (most asked first)
    - If frequencies are equal, ordered by `last_asked_at` in descending order (most recent first)
    
    **Example Request:**
    ```
    GET /popular-questions/docsets/docset-123?workspace_id=workspace-789&agent_id=agent-456&user_id=user-001&limit=10
    X-API-Key: your-api-key
    ```
    
    **Example Response:**
    ```json
    {
      "questions": [
        {
          "id": 1,
          "question": "How do I reset my password?",
          "frequency": 45,
          "docset_id": "docset-123",
          "workspace_id": "workspace-789",
          "agent_id": "agent-456",
          "user_id": "user-001",
          "last_asked_at": "2025-11-11T10:30:00Z",
          "created_at": "2025-11-01T08:00:00Z"
        },
        {
          "id": 2,
          "question": "What are the system requirements?",
          "frequency": 38,
          "docset_id": "docset-123",
          "workspace_id": "workspace-789",
          "agent_id": "agent-456",
          "user_id": "user-001",
          "last_asked_at": "2025-11-11T09:15:00Z",
          "created_at": "2025-11-02T10:00:00Z"
        },
        {
          "id": 3,
          "question": "How do I install the application?",
          "frequency": 32,
          "docset_id": "docset-123",
          "workspace_id": "workspace-789",
          "agent_id": "agent-456",
          "user_id": "user-001",
          "last_asked_at": "2025-11-10T14:20:00Z",
          "created_at": "2025-11-01T12:00:00Z"
        }
      ],
      "total": 3,
      "docset_id": "docset-123",
      "workspace_id": "workspace-789",
      "agent_id": "agent-456",
      "user_id": "user-001"
    }
    ```
    
    **Error Responses:**
    - `404 Not Found`: Docset not found or user doesn't have access
    - `422 Unprocessable Entity`: Invalid input parameters
    - `500 Internal Server Error`: Server error occurred
    - `501 Not Implemented`: Endpoint is not yet implemented (current status)
    
    **Implementation Notes:**
    - This endpoint is currently a specification only and needs implementation
    - The implementation should:
      1. Validate that the docset exists
      2. Verify that the workspace_id, agent_id, and user_id have access to the docset
      3. Query the database for popular questions ordered by frequency
      4. Apply the limit parameter
      5. Return the questions in the specified format
      6. Consider caching popular questions for performance
    
    **Business Rules:**
    - Questions are tracked per user, so different users may have different popular questions
    - Frequency is incremented each time a user asks the same or similar question
    - Questions with frequency = 0 should not be returned
    - The limit parameter controls pagination (default: 10, max: 100)
    """
    logger.info(
        f"Getting popular questions for docset: {docset_id}, "
        f"workspace: {workspace_id}, agent: {agent_id}, user: {user_id}, limit: {limit}"
    )
    
    # This is a specification endpoint - not yet implemented
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="This endpoint is not yet implemented. This is a specification only."
    )

