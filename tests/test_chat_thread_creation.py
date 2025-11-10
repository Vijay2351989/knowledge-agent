import pytest
from unittest.mock import Mock, patch, MagicMock
from app.services.chat_storage import ChatStorage
from app.services.chat_service import ChatService
from app.routes.chat import create_chat_thread
from app.models.chat import ChatThreadCreateRequest
from datetime import datetime


class TestChatStorage:
    """Test ChatStorage class for database operations."""

    @patch('app.services.chat_storage.psycopg2.connect')
    def test_create_thread_success(self, mock_connect):
        """Test successful thread creation."""
        # Mock database connection and cursor
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        # Mock the database response
        mock_cursor.fetchone.return_value = (
            1,  # id
            1,  # user_id
            5,  # workspace_id
            3,  # agent_id
            "Python Questions",  # title
            "Questions about Python programming",  # description
            0,  # message_count
            datetime(2024, 1, 15, 10, 30, 0),  # created_at
            datetime(2024, 1, 15, 10, 30, 0)   # updated_at
        )

        # Create storage and test
        storage = ChatStorage()
        thread_data = {
            'user_id': 1,
            'workspace_id': 5,
            'agent_id': 3,
            'title': 'Python Questions',
            'description': 'Questions about Python programming'
        }

        result = storage.create_thread(thread_data)

        # Assertions
        assert result is not None
        assert result['id'] == 1
        assert result['user_id'] == 1
        assert result['workspace_id'] == 5
        assert result['agent_id'] == 3
        assert result['title'] == 'Python Questions'
        assert result['description'] == 'Questions about Python programming'
        assert result['message_count'] == 0
        assert result['created_at'] is not None
        assert result['updated_at'] is not None

        # Verify database calls
        mock_conn.cursor.assert_called_once()
        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('app.services.chat_storage.psycopg2.connect')
    def test_create_thread_with_none_agent_id(self, mock_connect):
        """Test thread creation with optional agent_id as None."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        mock_cursor.fetchone.return_value = (
            2, 1, 5, None, "General Questions", None, 0,
            datetime(2024, 1, 15, 10, 30, 0),
            datetime(2024, 1, 15, 10, 30, 0)
        )

        storage = ChatStorage()
        thread_data = {
            'user_id': 1,
            'workspace_id': 5,
            'agent_id': None,
            'title': 'General Questions',
            'description': None
        }

        result = storage.create_thread(thread_data)

        assert result is not None
        assert result['id'] == 2
        assert result['agent_id'] is None
        assert result['description'] is None

    @patch('app.services.chat_storage.psycopg2.connect')
    def test_get_thread_by_id_success(self, mock_connect):
        """Test successful thread retrieval by ID."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        mock_cursor.fetchone.return_value = (
            1, 1, 5, 3, "Python Questions", "Questions about Python programming", 5,
            datetime(2024, 1, 15, 10, 30, 0),
            datetime(2024, 1, 15, 10, 30, 0)
        )

        storage = ChatStorage()
        result = storage.get_thread_by_id(1)

        assert result is not None
        assert result['id'] == 1
        assert result['message_count'] == 5

    @patch('app.services.chat_storage.psycopg2.connect')
    def test_get_thread_by_id_not_found(self, mock_connect):
        """Test thread retrieval when thread doesn't exist."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = None

        storage = ChatStorage()
        result = storage.get_thread_by_id(999)

        assert result is None


class TestChatService:
    """Test ChatService class."""

    @patch.object(ChatStorage, 'create_thread')
    def test_create_thread(self, mock_create):
        """Test service layer thread creation."""
        mock_create.return_value = {
            'id': 1,
            'user_id': 1,
            'workspace_id': 5,
            'agent_id': 3,
            'title': 'Python Questions',
            'description': 'Questions about Python programming',
            'message_count': 0,
            'created_at': '2024-01-15T10:30:00',
            'updated_at': '2024-01-15T10:30:00'
        }

        service = ChatService()
        thread_data = {
            'user_id': 1,
            'workspace_id': 5,
            'agent_id': 3,
            'title': 'Python Questions',
            'description': 'Questions about Python programming'
        }

        result = service.create_thread(thread_data)

        assert result is not None
        assert result['id'] == 1
        assert result['title'] == 'Python Questions'
        mock_create.assert_called_once_with(thread_data)

    @patch.object(ChatStorage, 'get_thread_by_id')
    def test_get_thread(self, mock_get):
        """Test service layer thread retrieval."""
        mock_get.return_value = {
            'id': 1,
            'user_id': 1,
            'workspace_id': 5,
            'agent_id': 3,
            'title': 'Python Questions',
            'description': 'Questions about Python programming',
            'message_count': 5,
            'created_at': '2024-01-15T10:30:00',
            'updated_at': '2024-01-15T10:30:00'
        }

        service = ChatService()
        result = service.get_thread(1)

        assert result is not None
        assert result['id'] == 1
        mock_get.assert_called_once_with(1)


class TestChatRoutes:
    """Test chat API routes."""

    @patch.object(ChatService, 'create_thread')
    def test_create_chat_thread_endpoint(self, mock_create):
        """Test POST /threads endpoint."""
        mock_create.return_value = {
            'id': 1,
            'user_id': 1,
            'workspace_id': 5,
            'agent_id': 3,
            'title': 'Python Questions',
            'description': 'Questions about Python programming',
            'message_count': 0,
            'created_at': '2024-01-15T10:30:00',
            'updated_at': '2024-01-15T10:30:00'
        }

        # Create request object
        request = ChatThreadCreateRequest(
            title='Python Questions',
            description='Questions about Python programming',
            user_id=1,
            workspace_id=5,
            agent_id=3
        )

        # Call endpoint (mocking API key verification)
        result = create_chat_thread(request, api_key='test-key')

        assert result is not None
        assert result['id'] == 1
        assert result['title'] == 'Python Questions'
        assert result['user_id'] == 1
        assert result['workspace_id'] == 5
        assert result['agent_id'] == 3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

