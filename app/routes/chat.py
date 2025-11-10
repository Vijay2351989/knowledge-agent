import logging
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List
from app.models.chat import (
    ChatThread,
    ChatThreadCreate,
    ChatThreadCreateRequest,
    ChatThreadUpdate,
    ChatMessage,
    ChatMessageCreate,
    ChatMessageUpdate,
    ChatThreadWithMessages,
    ChatResponse,
    ChatHistoryResponse,
    AssistantMessageWithConfidence,
    AssistantResponse,
    MessageResponsePair
)
from app.auth import verify_api_key
from app.services.chat_service import ChatService
from app.services.assistant import AssistantService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])
chat_service = ChatService()
assistant_service = AssistantService()


# ============================================================================
# CHAT THREAD ENDPOINTS
# ============================================================================

@router.post("/threads", response_model=ChatThread, status_code=status.HTTP_201_CREATED)
def create_chat_thread(
    thread: ChatThreadCreateRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Create a new chat thread.

    **Request Body:**
    - `title` (str, required): Title of the chat thread (cannot be empty)
    - `description` (str, optional): Description of the chat thread
    - `user_id` (str, required): ID of the user creating this thread (from external system, cannot be empty)
    - `workspace_id` (str, required): ID of the workspace this thread belongs to (cannot be empty)
    - `agent_id` (str, required): ID of the agent this thread is associated with (cannot be empty)

    **Returns:**
    - ChatThread object with id, user_id, workspace_id, agent_id, created_at, updated_at, and message_count

    **Requires:** X-API-Key header

    **Example Request:**
    ```json
    {
      "title": "Python Questions",
      "description": "Questions about Python programming",
      "user_id": "user_123",
      "workspace_id": "ws_5",
      "agent_id": "agent_3"
    }
    ```
    """
    try:
        # If description is not provided, use title as description
        description = thread.description if thread.description else thread.title

        # Prepare thread data for storage
        thread_data = {
            'user_id': thread.user_id,
            'workspace_id': thread.workspace_id,
            'agent_id': thread.agent_id,
            'title': thread.title,
            'description': description
        }

        # Create thread in database
        created_thread = chat_service.create_thread(thread_data)

        if not created_thread:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create chat thread"
            )

        logger.info(f"Created chat thread: {created_thread['id']} with title: {thread.title}")
        return created_thread
    except Exception as e:
        logger.error(f"Error creating chat thread: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating chat thread: {str(e)}"
        )


@router.get("/threads/all", response_model=ChatHistoryResponse)
def get_all_threads(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of threads per page"),
    api_key: str = Depends(verify_api_key)
):
    """
    Get all chat threads across the entire system with pagination.

    **Query Parameters:**
    - `page` (int, default=1): Page number for pagination
    - `page_size` (int, default=10, max=100): Number of threads per page

    **Returns:**
    - ChatHistoryResponse containing:
      - `threads`: List of all ChatThread objects
      - `total`: Total number of threads in the system
      - `page`: Current page number
      - `page_size`: Items per page

    **Requires:** X-API-Key header

    **Example Requests:**
    - Get all threads (first page):
      `GET /api/chat/threads/all?page=1&page_size=10`

    - Get all threads (second page with 20 items per page):
      `GET /api/chat/threads/all?page=2&page_size=20`

    **Errors:**
    - 500: Internal server error
    """
    try:
        # Fetch all threads from service
        result = chat_service.get_all_threads(
            page=page,
            page_size=page_size
        )

        # Convert thread dictionaries to ChatThread models
        threads = [ChatThread(**thread) for thread in result['threads']]

        # Return ChatHistoryResponse
        return ChatHistoryResponse(
            threads=threads,
            total=result['total'],
            page=result['page'],
            page_size=result['page_size']
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching all chat threads: {str(e)}"
        )


@router.get("/threads", response_model=ChatHistoryResponse)
def get_chat_threads(
    user_id: str = Query(..., description="ID of the user"),
    workspace_id: str = Query(..., description="ID of the workspace"),
    agent_id: str = Query(..., description="ID of the agent"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of threads per page"),
    api_key: str = Depends(verify_api_key)
):
    """
    Get all chat threads for a user in a specific workspace and agent.

    **Query Parameters:**
    - `user_id` (str, required): ID of the user
    - `workspace_id` (str, required): ID of the workspace
    - `agent_id` (str, required): ID of the agent
    - `page` (int, default=1): Page number for pagination
    - `page_size` (int, default=10, max=100): Number of threads per page

    **Returns:**
    - ChatHistoryResponse containing:
      - `threads`: List of ChatThread objects filtered by user, workspace, and agent
      - `total`: Total number of threads matching the filters
      - `page`: Current page number
      - `page_size`: Items per page

    **Requires:** X-API-Key header

    **Example Requests:**
    - Get all threads for user "user_123" in workspace "ws_5" with agent "agent_3":
      `GET /api/chat/threads?user_id=user_123&workspace_id=ws_5&agent_id=agent_3`

    - Get threads (second page with 20 items per page):
      `GET /api/chat/threads?user_id=user_123&workspace_id=ws_5&agent_id=agent_3&page=2&page_size=20`

    **Errors:**
    - 400: Missing required parameters (user_id, workspace_id, or agent_id)
    """
    try:
        # Fetch threads from service
        result = chat_service.get_threads(
            user_id=user_id,
            workspace_id=workspace_id,
            agent_id=agent_id,
            page=page,
            page_size=page_size
        )

        # Convert thread dictionaries to ChatThread models
        threads = [ChatThread(**thread) for thread in result['threads']]

        # Return ChatHistoryResponse
        return ChatHistoryResponse(
            threads=threads,
            total=result['total'],
            page=result['page'],
            page_size=result['page_size']
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching chat threads: {str(e)}"
        )


@router.get("/threads/{thread_id}", response_model=ChatThread)
def get_chat_thread(
    thread_id: int,
    api_key: str = Depends(verify_api_key)
):
    """
    Get a specific chat thread metadata.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread

    **Returns:**
    - ChatThread object containing:
      - `id`: Thread ID
      - `user_id`: User who owns this thread
      - `workspace_id`: Workspace ID
      - `agent_id`: Agent/Topic ID
      - `title`: Thread title
      - `description`: Thread description
      - `message_count`: Total number of messages in this thread
      - `status`: Thread status ('in_progress' or 'archived')
      - `created_at`: Thread creation timestamp
      - `updated_at`: Thread last update timestamp

    **Errors:**
    - 404: Thread not found

    **Requires:** X-API-Key header

    **Note:** To fetch messages in this thread, use the GET /threads/{thread_id}/messages endpoint with pagination.

    **Example Response:**
    ```json
    {
      "id": 42,
      "user_id": "user_123",
      "workspace_id": "ws_5",
      "agent_id": "agent_3",
      "title": "Python Questions",
      "description": "Questions about Python programming",
      "message_count": 5,
      "status": "in_progress",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:35:00"
    }
    ```
    """
    try:
        # Fetch thread metadata only
        result = chat_service.get_thread(thread_id)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )

        # Return ChatThread with metadata only
        return ChatThread(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching chat thread: {str(e)}"
        )


@router.put("/threads/{thread_id}", response_model=ChatThread)
def update_chat_thread(
    thread_id: int,
    thread_update: ChatThreadUpdate,
    api_key: str = Depends(verify_api_key)
):
    """
    Update a chat thread's title, description, or status.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread

    **Request Body:**
    - `title` (str, optional): New title for the thread (cannot be empty if provided)
    - `description` (str, optional): New description for the thread
    - `status` (str, optional): New status for the thread ('in_progress' or 'archived')

    **Note:** user_id, workspace_id, and agent_id are immutable and cannot be updated.

    **Important:** When updating status to 'in_progress', all other threads for the same
    user, workspace, and agent combination will be automatically archived.

    **Returns:**
    - Updated ChatThread object

    **Errors:**
    - 404: Thread not found
    - 400: Invalid status value

    **Requires:** X-API-Key header

    **Example Request:**
    ```json
    {
      "title": "Updated Title",
      "description": "Updated description",
      "status": "in_progress"
    }
    ```
    """
    try:
        # Prepare update data - only allow title, description, and status
        update_data = {}

        # Add optional fields if provided
        if thread_update.title is not None:
            update_data['title'] = thread_update.title
        if thread_update.description is not None:
            update_data['description'] = thread_update.description
        if thread_update.status is not None:
            update_data['status'] = thread_update.status

        # If no fields to update, return the current thread
        if not update_data:
            current_thread = chat_service.get_thread(thread_id)
            if not current_thread:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Chat thread with ID {thread_id} not found"
                )
            return ChatThread(**current_thread)

        # Get current thread to access user_id, workspace_id, agent_id for status update logic
        current_thread = chat_service.get_thread(thread_id)
        if not current_thread:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )

        # Add immutable fields for status update logic
        update_data['user_id'] = current_thread['user_id']
        update_data['workspace_id'] = current_thread['workspace_id']
        update_data['agent_id'] = current_thread['agent_id']

        # Update thread with status change logic
        updated_thread = chat_service.update_thread_with_status(thread_id, update_data)

        if not updated_thread:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )

        # Convert to ChatThread model
        return ChatThread(**updated_thread)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating chat thread: {str(e)}"
        )


@router.delete("/threads/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chat_thread(
    thread_id: int,
    api_key: str = Depends(verify_api_key)
):
    """
    Delete a chat thread and all its messages.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread to delete

    **Returns:**
    - 204 No Content on success

    **Errors:**
    - 404: Thread not found
    - 500: Internal server error

    **Requires:** X-API-Key header

    **Example Request:**
    ```bash
    curl -X DELETE "http://localhost:8000/api/chat/threads/1" \
      -H "X-API-Key: your-api-key"
    ```

    **Note:** Deleting a thread will also delete all messages associated with it
    due to the CASCADE DELETE constraint on the database.
    """
    try:
        # Check if thread exists first
        thread = chat_service.get_thread(thread_id)
        if not thread:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )

        # Delete the thread (messages are deleted via CASCADE)
        deleted = chat_service.delete_thread(thread_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting chat thread: {str(e)}"
        )


# ============================================================================
# CHAT MESSAGE ENDPOINTS
# ============================================================================

@router.post("/threads/{thread_id}/messages", response_model=MessageResponsePair, status_code=status.HTTP_201_CREATED)
def send_message(
    thread_id: int,
    message: ChatMessageCreate,
    api_key: str = Depends(verify_api_key)
):
    """
    Send a message in a chat thread and get an assistant response.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread

    **Request Body:**
    - `content` (str, required): The message content from the user
    - `role` (str, required): Should be 'user' for user messages

    **Returns:**
    - MessageResponsePair containing:
      - `user_message`: The user's ChatMessage object with:
        - `id`: Message ID
        - `thread_id`: Thread ID
        - `content`: Message content
        - `role`: 'user'
        - `is_flagged`: Whether message is flagged for review
        - `created_at`: Timestamp
      - `assistant_response`: The assistant's AssistantResponse object with:
        - `id`: Response message ID
        - `thread_id`: Thread ID
        - `content`: Response content
        - `role`: 'assistant'
        - `is_flagged`: Whether response is flagged for review
        - `created_at`: Timestamp
        - `confidence_level`: Confidence score (0.0-1.0)

    **Confidence Levels:**
    - **Low Confidence (0.0-0.33)**: Response may be uncertain or based on limited information
    - **Medium Confidence (0.34-0.66)**: Response is reasonably confident but has some uncertainty
    - **High Confidence (0.67-1.0)**: Response is highly confident and well-supported

    **Errors:**
    - 404: Thread not found
    - 400: Invalid message format or role
    - 500: Failed to save message or get assistant response

    **Requires:** X-API-Key header

    **Example Request:**
    ```json
    {
      "content": "How do I use list comprehensions?",
      "role": "user"
    }
    ```

    **Example Response:**
    ```json
    {
      "user_message": {
        "id": 1,
        "thread_id": 42,
        "content": "How do I use list comprehensions?",
        "role": "user",
        "is_flagged": false,
        "created_at": "2024-01-15T10:30:00Z"
      },
      "assistant_response": {
        "id": 2,
        "thread_id": 42,
        "content": "List comprehensions are a concise way to create lists...",
        "role": "assistant",
        "is_flagged": false,
        "created_at": "2024-01-15T10:30:05Z",
        "confidence_level": 0.85
      }
    }
    ```

    **Note:** This endpoint will:
    1. Save the user's message to the thread
    2. Process the message with the AI assistant
    3. Calculate confidence level for the response
    4. Save the assistant's response with confidence metadata
    5. Return the message-response pair
    """
    try:
        # Validate role
        if message.role not in ['user', 'assistant']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role. Must be 'user' or 'assistant'"
            )

        # Check if thread exists
        thread = chat_service.get_thread(thread_id)
        if not thread:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )

        # Send message and get all messages for the thread
        result = chat_service.send_message(
            thread_id=thread_id,
            content=message.content,
            role=message.role
        )

        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save message"
            )

        # Get all messages for the thread
        all_messages = result['all_messages']

        # Print complete message response pair for debugging
        logger.info(f"\n{'='*80}")
        logger.info(f"THREAD ID: {thread_id}")
        logger.info(f"{'='*80}")
        logger.info(f"Total messages in thread: {len(all_messages)}")
        logger.info(f"{'-'*80}")

        for msg in all_messages:
            logger.info(f"\nMessage ID: {msg['id']}")
            logger.info(f"Role: {msg['role']}")
            logger.info(f"Content: {msg['content']}")
            logger.info(f"Confidence Level: {msg['confidence_level']}")
            logger.info(f"Parent Message ID: {msg['parent_message_id']}")
            logger.info(f"Created At: {msg['created_at']}")
            logger.info(f"{'-'*80}")

        logger.info(f"{'='*80}\n")

        # Get assistance response from the assistant service
        assistance_response = assistant_service.get_assistance_response(all_messages)

        logger.info(f"Assistant Response: {assistance_response}")

        # Save assistant response to database
        # Link it to the user message via parent_message_id
        saved_assistant_response = chat_service.send_message(
            thread_id=thread_id,
            content=assistance_response['content'],
            role='assistant',
            confidence_level=assistance_response['confidence_level'],
            parent_message_id=result['message']['id']  # Link to user message
        )

        if not saved_assistant_response:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save assistant response"
            )

        logger.info(f"Saved Assistant Response: {saved_assistant_response['message']}")

        # Return the message-response pair
        return {
            "user_message": {
                "id": result['message']['id'],
                "thread_id": result['message']['thread_id'],
                "content": result['message']['content'],
                "role": result['message']['role'],
                "is_flagged": result['message'].get('is_flagged', False),
                "created_at": result['message']['created_at']
            },
            "assistant_response": {
                "id": saved_assistant_response['message']['id'],
                "thread_id": thread_id,
                "content": saved_assistant_response['message']['content'],
                "role": "assistant",
                "is_flagged": saved_assistant_response['message'].get('is_flagged', False),
                "created_at": saved_assistant_response['message']['created_at'],
                "confidence_level": saved_assistant_response['message']['confidence_level']
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending message: {str(e)}"
        )


@router.get("/threads/{thread_id}/messages", response_model=List[MessageResponsePair])
def get_thread_messages(
    thread_id: int,
    api_key: str = Depends(verify_api_key)
):
    """
    Get the last 10 message-response pairs in a chat thread.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread

    **Returns:**
    - List of up to 10 most recent MessageResponsePair objects containing:
      - `user_message`: The user's ChatMessage (includes is_flagged property)
      - `assistant_response`: The assistant's AssistantResponse (with confidence_level and is_flagged)
    - Sorted by user message creation time (oldest first)

    **Example Response:**
    ```json
    [
      {
        "user_message": {
          "id": 1,
          "thread_id": 42,
          "content": "How do I use list comprehensions?",
          "role": "user",
          "is_flagged": false,
          "created_at": "2024-01-15T10:30:00Z"
        },
        "assistant_response": {
          "id": 2,
          "thread_id": 42,
          "content": "List comprehensions are a concise way to create lists...",
          "role": "assistant",
          "is_flagged": false,
          "created_at": "2024-01-15T10:30:05Z",
          "confidence_level": 0.85
        }
      },
      {
        "user_message": {
          "id": 3,
          "thread_id": 42,
          "content": "Can you give me an example?",
          "role": "user",
          "is_flagged": true,
          "created_at": "2024-01-15T10:31:00Z"
        },
        "assistant_response": {
          "id": 4,
          "thread_id": 42,
          "content": "Sure! Here's an example: [x*2 for x in range(5)]",
          "role": "assistant",
          "is_flagged": false,
          "created_at": "2024-01-15T10:31:05Z",
          "confidence_level": 0.92
        }
      }
    ]
    ```

    **Errors:**
    - 404: Thread not found

    **Requires:** X-API-Key header
    """
    try:
        # Check if thread exists
        thread = chat_service.get_thread(thread_id)
        if not thread:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat thread with ID {thread_id} not found"
            )

        # Get the last 10 message pairs
        pairs_data = chat_service.get_recent_message_pairs(
            thread_id=thread_id,
            limit=10
        )

        if pairs_data is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to fetch message pairs"
            )

        # Convert to MessageResponsePair models
        pairs = []
        for pair_data in pairs_data:
            user_msg = ChatMessage(**pair_data['user_message'])

            assistant_response = None
            if pair_data['assistant_response']:
                assistant_response = AssistantResponse(**pair_data['assistant_response'])

            pair = MessageResponsePair(
                user_message=user_msg,
                assistant_response=assistant_response
            )
            pairs.append(pair)

        logger.info(f"Retrieved {len(pairs)} recent message pairs for thread {thread_id}")

        return pairs

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching thread messages: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching thread messages: {str(e)}"
        )


@router.get("/threads/{thread_id}/messages/{message_id}", response_model=ChatMessage)
def get_message(
    thread_id: int,
    message_id: int,
    api_key: str = Depends(verify_api_key)
):
    """
    Get a specific message from a chat thread.
    
    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread
    - `message_id` (int): ID of the message
    
    **Returns:**
    - ChatMessage object
    
    **Errors:**
    - 404: Message or thread not found, or user doesn't have access
    
    **Requires:** X-API-Key header
    """
    pass


@router.patch("/threads/{thread_id}/messages/{message_id}", response_model=ChatMessage)
def update_message(
    thread_id: int,
    message_id: int,
    update_data: ChatMessageUpdate,
    api_key: str = Depends(verify_api_key)
):
    """
    Update a message in a chat thread.

    Currently supports updating the flag status of a message.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread
    - `message_id` (int): ID of the message to update

    **Request Body:**
    - `is_flagged` (bool, required): Flag status (true or false)

    **Returns:**
    - ChatMessage object with updated is_flagged property

    **Errors:**
    - 404: Message or thread not found
    - 400: Invalid request body (only is_flagged is allowed)
    - 500: Internal server error

    **Requires:** X-API-Key header

    **Example:**
    ```
    PATCH /api/chat/threads/42/messages/123
    {
        "is_flagged": true
    }
    ```
    """
    try:
        # Update the message flag
        updated_message = chat_service.update_message_flag(message_id, update_data.is_flagged)

        if not updated_message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Message with id {message_id} not found"
            )

        # Verify the message belongs to the specified thread
        if updated_message['thread_id'] != thread_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Message {message_id} does not belong to thread {thread_id}"
            )

        return ChatMessage(**updated_message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating message: {str(e)}"
        )


@router.delete("/threads/{thread_id}/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_message(
    thread_id: int,
    message_id: int,
    api_key: str = Depends(verify_api_key)
):
    """
    Delete a specific message from a chat thread.

    **Path Parameters:**
    - `thread_id` (int): ID of the chat thread
    - `message_id` (int): ID of the message to delete

    **Returns:**
    - 204 No Content on success

    **Errors:**
    - 404: Message or thread not found, or user doesn't have access

    **Requires:** X-API-Key header
    """
    pass

