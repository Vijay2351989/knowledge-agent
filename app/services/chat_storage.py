import psycopg2
from psycopg2 import sql
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from app.config.db_config import DatabaseConfig

logger = logging.getLogger(__name__)


class ChatStorage:
    """PostgreSQL-based chat storage for threads and messages."""

    def __init__(self, config: DatabaseConfig = None):
        self.config = config or DatabaseConfig()
        self.db_name = "knowledge_management"

    def _get_connection(self):
        """Get a database connection."""
        try:
            conn = psycopg2.connect(
                self.config.get_connection_string(self.db_name)
            )
            return conn
        except psycopg2.Error as e:
            logger.error(f"Failed to connect to database: {e}")
            raise

    def create_thread(self, thread_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new chat thread in the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO chat_threads (user_id, workspace_id, agent_id, title, description, message_count, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, user_id, workspace_id, agent_id, title, description, message_count, status, created_at, updated_at
            """, (
                thread_data['user_id'],
                thread_data['workspace_id'],
                thread_data.get('agent_id'),
                thread_data['title'],
                thread_data.get('description'),
                0,  # message_count starts at 0
                'in_progress'  # New threads start as in_progress
            ))

            result = cursor.fetchone()
            conn.commit()

            if result:
                return {
                    'id': result[0],
                    'user_id': result[1],
                    'workspace_id': result[2],
                    'agent_id': result[3],
                    'title': result[4],
                    'description': result[5],
                    'message_count': result[6],
                    'status': result[7],
                    'created_at': result[8].isoformat() if result[8] else None,
                    'updated_at': result[9].isoformat() if result[9] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error creating chat thread: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def get_thread_by_id(self, thread_id: int) -> Optional[Dict[str, Any]]:
        """Get a chat thread by ID from the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, user_id, workspace_id, agent_id, title, description, message_count, status, created_at, updated_at
                FROM chat_threads
                WHERE id = %s
            """, (thread_id,))

            result = cursor.fetchone()

            if result:
                return {
                    'id': result[0],
                    'user_id': result[1],
                    'workspace_id': result[2],
                    'agent_id': result[3],
                    'title': result[4],
                    'description': result[5],
                    'message_count': result[6],
                    'status': result[7],
                    'created_at': result[8].isoformat() if result[8] else None,
                    'updated_at': result[9].isoformat() if result[9] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error fetching chat thread: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def get_threads_by_workspace(
        self,
        user_id: str,
        workspace_id: str,
        agent_id: str,
        page: int = 1,
        page_size: int = 10
    ) -> Dict[str, Any]:
        """Get chat threads for a specific user in a workspace and agent.

        Args:
            user_id: User ID (external system identifier)
            workspace_id: Workspace ID (external system identifier)
            agent_id: Agent ID (external system identifier)
            page: Page number (1-indexed)
            page_size: Number of threads per page

        Returns:
            Dictionary containing paginated threads and metadata
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Build query with required filters for user, workspace, and agent
            where_clause = "WHERE user_id = %s AND workspace_id = %s AND agent_id = %s"
            params = [user_id, workspace_id, agent_id]

            # Get total count
            cursor.execute(f"SELECT COUNT(*) FROM chat_threads {where_clause}", params)
            total = cursor.fetchone()[0]

            # Get paginated results
            offset = (page - 1) * page_size
            cursor.execute(f"""
                SELECT id, user_id, workspace_id, agent_id, title, description, message_count, status, created_at, updated_at
                FROM chat_threads
                {where_clause}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, params + [page_size, offset])

            results = cursor.fetchall()
            threads = []

            for result in results:
                threads.append({
                    'id': result[0],
                    'user_id': result[1],
                    'workspace_id': result[2],
                    'agent_id': result[3],
                    'title': result[4],
                    'description': result[5],
                    'message_count': result[6],
                    'status': result[7],
                    'created_at': result[8].isoformat() if result[8] else None,
                    'updated_at': result[9].isoformat() if result[9] else None
                })

            return {
                'threads': threads,
                'total': total,
                'page': page,
                'page_size': page_size
            }
        except psycopg2.Error as e:
            logger.error(f"Error fetching chat threads: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def get_all_threads(
        self,
        page: int = 1,
        page_size: int = 10
    ) -> Dict[str, Any]:
        """Get all chat threads across the entire system with pagination."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get total count of all threads
            cursor.execute("SELECT COUNT(*) FROM chat_threads")
            total = cursor.fetchone()[0]

            # Get paginated results
            offset = (page - 1) * page_size
            cursor.execute("""
                SELECT id, user_id, workspace_id, agent_id, title, description, message_count, status, created_at, updated_at
                FROM chat_threads
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, (page_size, offset))

            results = cursor.fetchall()
            threads = []

            for result in results:
                threads.append({
                    'id': result[0],
                    'user_id': result[1],
                    'workspace_id': result[2],
                    'agent_id': result[3],
                    'title': result[4],
                    'description': result[5],
                    'message_count': result[6],
                    'status': result[7],
                    'created_at': result[8].isoformat() if result[8] else None,
                    'updated_at': result[9].isoformat() if result[9] else None
                })

            return {
                'threads': threads,
                'total': total,
                'page': page,
                'page_size': page_size
            }
        except psycopg2.Error as e:
            logger.error(f"Error fetching all chat threads: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def update_thread(self, thread_id: int, thread_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a chat thread in the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Build dynamic update query
            update_fields = []
            values = []

            if 'title' in thread_data and thread_data['title'] is not None:
                update_fields.append('title = %s')
                values.append(thread_data['title'])

            if 'description' in thread_data and thread_data['description'] is not None:
                update_fields.append('description = %s')
                values.append(thread_data['description'])

            if 'agent_id' in thread_data and thread_data['agent_id'] is not None:
                update_fields.append('agent_id = %s')
                values.append(thread_data['agent_id'])

            if 'status' in thread_data and thread_data['status'] is not None:
                update_fields.append('status = %s')
                values.append(thread_data['status'])

            if not update_fields:
                return self.get_thread_by_id(thread_id)

            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            values.append(thread_id)

            query = f"""
                UPDATE chat_threads
                SET {', '.join(update_fields)}
                WHERE id = %s
                RETURNING id, user_id, workspace_id, agent_id, title, description, message_count, status, created_at, updated_at
            """

            cursor.execute(query, values)
            result = cursor.fetchone()
            conn.commit()

            if result:
                return {
                    'id': result[0],
                    'user_id': result[1],
                    'workspace_id': result[2],
                    'agent_id': result[3],
                    'title': result[4],
                    'description': result[5],
                    'message_count': result[6],
                    'status': result[7],
                    'created_at': result[8].isoformat() if result[8] else None,
                    'updated_at': result[9].isoformat() if result[9] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error updating chat thread: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def archive_other_threads(
        self,
        user_id: str,
        workspace_id: str,
        agent_id: Optional[str],
        exclude_thread_id: Optional[int] = None
    ) -> int:
        """Archive all other threads for the same user, workspace and agent combination.

        Args:
            user_id: User ID (external system identifier)
            workspace_id: Workspace ID (external system identifier)
            agent_id: Agent ID (external system identifier)
            exclude_thread_id: Thread ID to exclude from archiving (optional, used when updating existing thread)

        Returns:
            Number of threads archived
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Build query to archive other threads
            # Always filter by user_id, workspace_id, agent_id, and status
            where_clause = "WHERE user_id = %s AND workspace_id = %s AND status = 'in_progress' AND agent_id = %s"
            params = [user_id, workspace_id, agent_id]

            # Exclude specific thread if provided
            if exclude_thread_id is not None:
                where_clause += " AND id != %s"
                params.append(exclude_thread_id)

            cursor.execute(f"""
                UPDATE chat_threads
                SET status = 'archived', updated_at = CURRENT_TIMESTAMP
                {where_clause}
            """, params)

            conn.commit()
            archived_count = cursor.rowcount
            logger.info(f"Archived {archived_count} threads for user_id={user_id}, workspace_id={workspace_id}, agent_id={agent_id}")
            return archived_count
        except psycopg2.Error as e:
            logger.error(f"Error archiving other threads: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def create_message(
        self,
        thread_id: int,
        content: str,
        role: str,
        confidence_level: Optional[float] = None,
        parent_message_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Create a new chat message in the database and increment thread message_count.

        Args:
            thread_id: ID of the thread
            content: Message content
            role: Role of sender ('user' or 'assistant')
            confidence_level: Optional confidence level (0.0-1.0)
            parent_message_id: Optional ID of parent message for linking responses

        Returns:
            Dictionary with created message details including id, thread_id, content, role,
            confidence_level, parent_message_id, and created_at
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Insert the message
            cursor.execute("""
                INSERT INTO chat_messages (thread_id, content, role, confidence_level, parent_message_id, is_flagged)
                VALUES (%s, %s, %s, %s, %s, FALSE)
                RETURNING id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
            """, (
                thread_id,
                content,
                role,
                confidence_level,
                parent_message_id
            ))

            result = cursor.fetchone()

            # Increment message_count in chat_threads
            cursor.execute("""
                UPDATE chat_threads
                SET message_count = message_count + 1, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (thread_id,))

            conn.commit()

            if result:
                return {
                    'id': result[0],
                    'thread_id': result[1],
                    'content': result[2],
                    'role': result[3],
                    'confidence_level': result[4],
                    'parent_message_id': result[5],
                    'is_flagged': result[6],
                    'created_at': result[7].isoformat() if result[7] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error creating chat message: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def get_messages_by_thread(self, thread_id: int) -> List[Dict[str, Any]]:
        """Get all messages for a specific thread."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
                FROM chat_messages
                WHERE thread_id = %s
                ORDER BY created_at ASC
            """, (thread_id,))

            results = cursor.fetchall()
            messages = []

            for result in results:
                messages.append({
                    'id': result[0],
                    'thread_id': result[1],
                    'content': result[2],
                    'role': result[3],
                    'confidence_level': result[4],
                    'parent_message_id': result[5],
                    'is_flagged': result[6],
                    'created_at': result[7].isoformat() if result[7] else None
                })

            return messages
        except psycopg2.Error as e:
            logger.error(f"Error fetching messages for thread: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def get_message_pairs_by_thread(
        self,
        thread_id: int,
        page: int = 1,
        page_size: int = 50
    ) -> Dict[str, Any]:
        """Get message-response pairs for a thread with pagination.

        Pairs user messages with their corresponding assistant responses via parent_message_id.

        Args:
            thread_id: ID of the thread
            page: Page number (1-indexed)
            page_size: Number of message pairs per page

        Returns:
            Dictionary containing:
                - pairs: List of message-response pairs
                - total: Total number of user messages (pairs)
                - page: Current page number
                - page_size: Items per page
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get total count of user messages (each pair starts with a user message)
            cursor.execute("""
                SELECT COUNT(*) FROM chat_messages
                WHERE thread_id = %s AND role = 'user'
            """, (thread_id,))
            total = cursor.fetchone()[0]

            # Get paginated user messages
            offset = (page - 1) * page_size
            cursor.execute("""
                SELECT id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
                FROM chat_messages
                WHERE thread_id = %s AND role = 'user'
                ORDER BY created_at ASC
                LIMIT %s OFFSET %s
            """, (thread_id, page_size, offset))

            user_messages = cursor.fetchall()
            pairs = []

            # For each user message, find its corresponding assistant response
            for user_msg in user_messages:
                user_msg_id = user_msg[0]

                # Get the assistant response that has this user message as parent
                cursor.execute("""
                    SELECT id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
                    FROM chat_messages
                    WHERE thread_id = %s AND parent_message_id = %s AND role = 'assistant'
                    ORDER BY created_at ASC
                    LIMIT 1
                """, (thread_id, user_msg_id))

                assistant_msg = cursor.fetchone()

                # Create message pair
                pair = {
                    'user_message': {
                        'id': user_msg[0],
                        'thread_id': user_msg[1],
                        'content': user_msg[2],
                        'role': user_msg[3],
                        'confidence_level': user_msg[4],
                        'parent_message_id': user_msg[5],
                        'is_flagged': user_msg[6],
                        'created_at': user_msg[7].isoformat() if user_msg[7] else None
                    },
                    'assistant_response': None
                }

                # Add assistant response if it exists
                if assistant_msg:
                    pair['assistant_response'] = {
                        'id': assistant_msg[0],
                        'thread_id': assistant_msg[1],
                        'content': assistant_msg[2],
                        'role': assistant_msg[3],
                        'confidence_level': assistant_msg[4],
                        'parent_message_id': assistant_msg[5],
                        'is_flagged': assistant_msg[6],
                        'created_at': assistant_msg[7].isoformat() if assistant_msg[7] else None
                    }

                pairs.append(pair)

            return {
                'pairs': pairs,
                'total': total,
                'page': page,
                'page_size': page_size
            }

        except psycopg2.Error as e:
            logger.error(f"Error fetching message pairs for thread: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def get_recent_message_pairs_by_thread(
        self,
        thread_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get the most recent message-response pairs for a thread.

        Pairs user messages with their corresponding assistant responses via parent_message_id.

        Args:
            thread_id: ID of the thread
            limit: Number of most recent message pairs to return (default: 10)

        Returns:
            List of message-response pairs, ordered by creation time (oldest first)
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get the most recent user messages (limit)
            cursor.execute("""
                SELECT id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
                FROM chat_messages
                WHERE thread_id = %s AND role = 'user'
                ORDER BY created_at DESC
                LIMIT %s
            """, (thread_id, limit))

            user_messages = cursor.fetchall()
            pairs = []

            # For each user message, find its corresponding assistant response
            for user_msg in user_messages:
                user_msg_id = user_msg[0]

                # Get the assistant response that has this user message as parent
                cursor.execute("""
                    SELECT id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
                    FROM chat_messages
                    WHERE thread_id = %s AND parent_message_id = %s AND role = 'assistant'
                    ORDER BY created_at ASC
                    LIMIT 1
                """, (thread_id, user_msg_id))

                assistant_msg = cursor.fetchone()

                # Create message pair
                pair = {
                    'user_message': {
                        'id': user_msg[0],
                        'thread_id': user_msg[1],
                        'content': user_msg[2],
                        'role': user_msg[3],
                        'confidence_level': user_msg[4],
                        'parent_message_id': user_msg[5],
                        'is_flagged': user_msg[6],
                        'created_at': user_msg[7].isoformat() if user_msg[7] else None
                    },
                    'assistant_response': None
                }

                # Add assistant response if it exists
                if assistant_msg:
                    pair['assistant_response'] = {
                        'id': assistant_msg[0],
                        'thread_id': assistant_msg[1],
                        'content': assistant_msg[2],
                        'role': assistant_msg[3],
                        'confidence_level': assistant_msg[4],
                        'parent_message_id': assistant_msg[5],
                        'is_flagged': assistant_msg[6],
                        'created_at': assistant_msg[7].isoformat() if assistant_msg[7] else None
                    }

                pairs.append(pair)

            # Reverse to get oldest first
            pairs.reverse()
            return pairs

        except psycopg2.Error as e:
            logger.error(f"Error fetching recent message pairs for thread: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def update_message_flag(self, message_id: int, is_flagged: bool) -> Optional[Dict[str, Any]]:
        """Update the is_flagged property of a message.

        Args:
            message_id: ID of the message to update
            is_flagged: Boolean flag value

        Returns:
            Dictionary with updated message details or None if message not found

        Raises:
            psycopg2.Error: If database operation fails
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE chat_messages
                SET is_flagged = %s
                WHERE id = %s
                RETURNING id, thread_id, content, role, confidence_level, parent_message_id, is_flagged, created_at
            """, (is_flagged, message_id))

            result = cursor.fetchone()
            conn.commit()

            if result:
                return {
                    'id': result[0],
                    'thread_id': result[1],
                    'content': result[2],
                    'role': result[3],
                    'confidence_level': result[4],
                    'parent_message_id': result[5],
                    'is_flagged': result[6],
                    'created_at': result[7].isoformat() if result[7] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error updating message flag: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def delete_thread(self, thread_id: int) -> bool:
        """Delete a chat thread and all its associated messages from the database.

        This method deletes:
        1. All chat messages associated with the thread (via CASCADE DELETE)
        2. The thread itself

        The database enforces CASCADE DELETE on the foreign key constraint:
        chat_messages.thread_id REFERENCES chat_threads(id) ON DELETE CASCADE

        Args:
            thread_id: The ID of the thread to delete

        Returns:
            bool: True if thread was deleted, False if thread didn't exist

        Raises:
            psycopg2.Error: If database operation fails
        """
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Delete the thread - CASCADE DELETE will automatically delete all associated messages
            cursor.execute("DELETE FROM chat_threads WHERE id = %s", (thread_id,))
            conn.commit()

            # Return True if a row was deleted, False if thread didn't exist
            return cursor.rowcount > 0
        except psycopg2.Error as e:
            logger.error(f"Error deleting chat thread: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

