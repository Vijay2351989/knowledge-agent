from typing import List, Optional, Dict, Any
from app.services.chat_storage import ChatStorage


class ChatService:
    """Service layer for chat operations."""

    def __init__(self):
        self.storage = ChatStorage()

    def create_thread(self, thread_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new chat thread.

        When a new thread is created, all other threads for the same user, workspace,
        and agent combination are automatically archived.
        """
        # Extract identifiers
        user_id = thread_data.get('user_id')
        workspace_id = thread_data.get('workspace_id')
        agent_id = thread_data.get('agent_id')

        # Archive all other threads for this user/workspace/agent combination
        if user_id and workspace_id:
            self.storage.archive_other_threads(
                user_id=user_id,
                workspace_id=workspace_id,
                agent_id=agent_id,
                exclude_thread_id=None  # No thread to exclude since we haven't created it yet
            )

        # Create the new thread
        return self.storage.create_thread(thread_data)

    def get_thread(self, thread_id: int) -> Optional[Dict[str, Any]]:
        """Get a chat thread by ID."""
        return self.storage.get_thread_by_id(thread_id)

    def get_threads(
        self,
        user_id: str,
        workspace_id: str,
        agent_id: str,
        page: int = 1,
        page_size: int = 10
    ) -> Dict[str, Any]:
        """Get chat threads for a user in a workspace and agent."""
        return self.storage.get_threads_by_workspace(
            user_id=user_id,
            workspace_id=workspace_id,
            agent_id=agent_id,
            page=page,
            page_size=page_size
        )

    def get_all_threads(
        self,
        page: int = 1,
        page_size: int = 10
    ) -> Dict[str, Any]:
        """Get all chat threads across the entire system with pagination."""
        return self.storage.get_all_threads(
            page=page,
            page_size=page_size
        )

    def update_thread(self, thread_id: int, thread_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a chat thread."""
        return self.storage.update_thread(thread_id, thread_data)

    def delete_thread(self, thread_id: int) -> bool:
        """Delete a chat thread."""
        return self.storage.delete_thread(thread_id)

    def get_thread_with_messages(self, thread_id: int) -> Optional[Dict[str, Any]]:
        """Get a chat thread with all its messages."""
        thread = self.storage.get_thread_by_id(thread_id)
        if not thread:
            return None

        messages = self.storage.get_messages_by_thread(thread_id)
        thread['messages'] = messages
        return thread

    def update_thread_with_status(
        self,
        thread_id: int,
        thread_data: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Update a chat thread with status change logic.

        When status is changed to 'in_progress', all other threads for the same
        user, workspace and agent combination are archived.
        """
        # If status is being changed to 'in_progress', archive other threads
        if thread_data.get('status') == 'in_progress':
            user_id = thread_data.get('user_id')
            workspace_id = thread_data.get('workspace_id')
            agent_id = thread_data.get('agent_id')

            if user_id and workspace_id:
                self.storage.archive_other_threads(
                    user_id=user_id,
                    workspace_id=workspace_id,
                    agent_id=agent_id,
                    exclude_thread_id=thread_id
                )

        # Update the thread
        return self.storage.update_thread(thread_id, thread_data)

    def send_message(
        self,
        thread_id: int,
        content: str,
        role: str,
        confidence_level: Optional[float] = None,
        parent_message_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """Send a message to a thread and get all message-response pairs.

        Args:
            thread_id: ID of the thread
            content: Message content
            role: Role of the sender ('user' or 'assistant')
            confidence_level: Optional confidence level for assistant messages
            parent_message_id: Optional parent message ID for linking responses

        Returns:
            Dictionary containing the created message and all messages for the thread
        """
        # Create the message
        message = self.storage.create_message(
            thread_id=thread_id,
            content=content,
            role=role,
            confidence_level=confidence_level,
            parent_message_id=parent_message_id
        )

        if not message:
            return None

        # Get all messages for the thread
        all_messages = self.storage.get_messages_by_thread(thread_id)

        return {
            'message': message,
            'all_messages': all_messages
        }

    def get_message_pairs(
        self,
        thread_id: int,
        page: int = 1,
        page_size: int = 50
    ) -> Optional[Dict[str, Any]]:
        """Get message-response pairs for a thread with pagination.

        Args:
            thread_id: ID of the thread
            page: Page number (1-indexed)
            page_size: Number of message pairs per page

        Returns:
            Dictionary containing paginated message-response pairs
        """
        return self.storage.get_message_pairs_by_thread(thread_id, page, page_size)

    def get_recent_message_pairs(
        self,
        thread_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get the most recent message-response pairs for a thread.

        Args:
            thread_id: ID of the thread
            limit: Number of most recent message pairs to return (default: 10)

        Returns:
            List of message-response pairs, ordered by creation time (oldest first)
        """
        return self.storage.get_recent_message_pairs_by_thread(thread_id, limit)

    def update_message_flag(self, message_id: int, is_flagged: bool) -> Optional[Dict[str, Any]]:
        """Update the is_flagged property of a message.

        Args:
            message_id: ID of the message to update
            is_flagged: Boolean flag value

        Returns:
            Dictionary with updated message details or None if message not found
        """
        return self.storage.update_message_flag(message_id, is_flagged)

