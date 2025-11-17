"""
Queue Routes

This module defines the API endpoints for queue operations (producing messages).
"""

import logging
from typing import Any, Optional
from fastapi import APIRouter, HTTPException, status, Depends, Path, Body
from pydantic import BaseModel, Field
from app.auth import verify_api_key
from app.queue_qpid.queue_config import QueueConfig
from app.queue_qpid.producer import QueueProducer

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/queue",
    tags=["Queue"]
)


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class QueueMessageRequest(BaseModel):
    """Request model for sending a message to a queue."""
    message: Any = Field(..., description="Message to send (any JSON-serializable object or string)")
    headers: Optional[dict] = Field(None, description="Optional message headers (metadata)")

    class Config:
        json_schema_extra = {
            "example": {
                "message": {"task": "process_data", "data_id": "12345"},
                "headers": {"priority": "high", "source": "api"}
            }
        }


class QueueMessageResponse(BaseModel):
    """Response model for queue message send operation."""
    success: bool = Field(..., description="Whether the message was sent successfully")
    queue_name: str = Field(..., description="Name of the queue the message was sent to")
    message_id: Optional[str] = Field(None, description="ID of the sent message (if available)")
    message: str = Field(..., description="Success or error message")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "queue_name": "default",
                "message_id": "abc-123-def-456",
                "message": "Message sent successfully to queue 'default'"
            }
        }


# ============================================================================
# QUEUE ENDPOINTS
# ============================================================================

@router.post("/{queue_name}/messages", response_model=QueueMessageResponse, status_code=status.HTTP_201_CREATED)
def send_message_to_queue(
    queue_name: str = Path(..., description="Name of the queue to send the message to"),
    request: QueueMessageRequest = Body(...),
    api_key: str = Depends(verify_api_key)
):
    """
    Send a message to a queue.

    Sends a message to the specified queue using AMQP protocol.
    The message can be any JSON-serializable object or a string.
    Optional properties can be included for message metadata.

    **Path Parameters:**
    - `queue_name` (str): Name of the queue (e.g., 'default', 'chat')

    **Request Body:**
    - `message` (any, required): Message to send (string, dict, list, etc.)
    - `headers` (dict, optional): Message headers/metadata

    **Returns:**
    - `QueueMessageResponse` with success status and message details

    **Errors:**
    - 400: Invalid request (empty queue name or invalid message)
    - 404: Queue not found in configuration
    - 500: Internal server error (failed to send message)

    **Requires:** X-API-Key header

    **Example Request:**
    ```json
    {
      "message": {"task": "process_data", "data_id": "12345"},
      "headers": {"priority": "high", "source": "api"}
    }
    ```

    **Example Response:**
    ```json
    {
      "success": true,
      "queue_name": "default",
      "message_id": "abc-123-def-456",
      "message": "Message sent successfully to queue 'default'"
    }
    ```
    """
    try:
        # Validate queue name
        if not queue_name or not queue_name.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Queue name cannot be empty"
            )

        # Initialize queue config and producer
        config = QueueConfig()
        
        # Verify queue exists in configuration
        if queue_name not in config.get_queue_names():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Queue '{queue_name}' not found in configuration. Available queues: {', '.join(config.get_queue_names())}"
            )

        # Create producer
        producer = QueueProducer(config)

        # Send message
        logger.info(f"Sending message to queue '{queue_name}': {request.message}")

        # Send the message (headers are optional)
        # Note: QueueProducer handles JSON serialization internally
        producer.send_message(queue_name, request.message, headers=request.headers)

        logger.info(f"✓ Message sent successfully to queue '{queue_name}'")

        return QueueMessageResponse(
            success=True,
            queue_name=queue_name,
            message_id=None,  # QueueProducer doesn't return message ID currently
            message=f"Message sent successfully to queue '{queue_name}'"
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Failed to send message to queue '{queue_name}': {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send message to queue '{queue_name}': {str(e)}"
        )

