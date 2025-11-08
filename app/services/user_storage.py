import psycopg2
from psycopg2 import sql
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from app.config.db_config import DatabaseConfig

logger = logging.getLogger(__name__)


class UserStorage:
    """PostgreSQL-based user storage."""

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

    def create(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user in the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO users (name, email, age)
                VALUES (%s, %s, %s)
                RETURNING id, name, email, age, created_at, updated_at
            """, (user_data['name'], user_data['email'], user_data.get('age')))

            result = cursor.fetchone()
            conn.commit()

            if result:
                return {
                    'id': result[0],
                    'name': result[1],
                    'email': result[2],
                    'age': result[3],
                    'created_at': result[4].isoformat() if result[4] else None,
                    'updated_at': result[5].isoformat() if result[5] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error creating user: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def get_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get a user by ID from the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, name, email, age, created_at, updated_at
                FROM users
                WHERE id = %s
            """, (user_id,))

            result = cursor.fetchone()

            if result:
                return {
                    'id': result[0],
                    'name': result[1],
                    'email': result[2],
                    'age': result[3],
                    'created_at': result[4].isoformat() if result[4] else None,
                    'updated_at': result[5].isoformat() if result[5] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error fetching user: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def get_all(self) -> List[Dict[str, Any]]:
        """Get all users from the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, name, email, age, created_at, updated_at
                FROM users
                ORDER BY id
            """)

            results = cursor.fetchall()
            users = []

            for result in results:
                users.append({
                    'id': result[0],
                    'name': result[1],
                    'email': result[2],
                    'age': result[3],
                    'created_at': result[4].isoformat() if result[4] else None,
                    'updated_at': result[5].isoformat() if result[5] else None
                })

            return users
        except psycopg2.Error as e:
            logger.error(f"Error fetching all users: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def update(self, user_id: int, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a user in the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Build dynamic update query
            update_fields = []
            values = []

            if 'name' in user_data and user_data['name'] is not None:
                update_fields.append('name = %s')
                values.append(user_data['name'])

            if 'email' in user_data and user_data['email'] is not None:
                update_fields.append('email = %s')
                values.append(user_data['email'])

            if 'age' in user_data and user_data['age'] is not None:
                update_fields.append('age = %s')
                values.append(user_data['age'])

            if not update_fields:
                return self.get_by_id(user_id)

            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            values.append(user_id)

            query = f"""
                UPDATE users
                SET {', '.join(update_fields)}
                WHERE id = %s
                RETURNING id, name, email, age, created_at, updated_at
            """

            cursor.execute(query, values)
            result = cursor.fetchone()
            conn.commit()

            if result:
                return {
                    'id': result[0],
                    'name': result[1],
                    'email': result[2],
                    'age': result[3],
                    'created_at': result[4].isoformat() if result[4] else None,
                    'updated_at': result[5].isoformat() if result[5] else None
                }
            return None
        except psycopg2.Error as e:
            logger.error(f"Error updating user: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    def delete(self, user_id: int) -> bool:
        """Delete a user from the database."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            conn.commit()

            return cursor.rowcount > 0
        except psycopg2.Error as e:
            logger.error(f"Error deleting user: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

