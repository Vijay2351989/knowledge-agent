import psycopg2
from psycopg2 import sql
from app.config.db_config import DatabaseConfig
import logging

logger = logging.getLogger(__name__)


class DatabaseInitializer:
    """Initialize PostgreSQL database and create schemas."""
    
    def __init__(self, config: DatabaseConfig = None):
        self.config = config or DatabaseConfig()
        self.db_name = "knowledge_management"
    
    def connect_to_admin(self):
        """Connect to the default postgres database for admin operations."""
        try:
            conn = psycopg2.connect(self.config.get_admin_connection_string())
            conn.autocommit = True
            return conn
        except psycopg2.Error as e:
            logger.error(f"Failed to connect to PostgreSQL server: {e}")
            raise
    
    def database_exists(self, conn, db_name: str) -> bool:
        """Check if database exists."""
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (db_name,)
            )
            exists = cursor.fetchone() is not None
            cursor.close()
            return exists
        except psycopg2.Error as e:
            logger.error(f"Error checking if database exists: {e}")
            raise
    
    def create_database(self, conn):
        """Create the knowledge_management database if it doesn't exist."""
        try:
            if self.database_exists(conn, self.db_name):
                logger.info(f"Database '{self.db_name}' already exists.")
                return
            
            cursor = conn.cursor()
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(self.db_name)
            ))
            cursor.close()
            logger.info(f"Database '{self.db_name}' created successfully.")
        except psycopg2.Error as e:
            logger.error(f"Error creating database: {e}")
            raise
    
    def connect_to_knowledge_db(self):
        """Connect to the knowledge_management database."""
        try:
            conn = psycopg2.connect(
                self.config.get_connection_string(self.db_name)
            )
            conn.autocommit = True
            return conn
        except psycopg2.Error as e:
            logger.error(f"Failed to connect to knowledge_management database: {e}")
            raise

    def table_exists(self, conn, table_name: str) -> bool:
        """Check if a table exists in the database."""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 1 FROM information_schema.tables
                WHERE table_name = %s
            """, (table_name,))
            exists = cursor.fetchone() is not None
            cursor.close()
            return exists
        except psycopg2.Error as e:
            logger.error(f"Error checking if table exists: {e}")
            raise

    def column_exists(self, conn, table_name: str, column_name: str) -> bool:
        """Check if a column exists in a table."""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 1 FROM information_schema.columns
                WHERE table_name = %s AND column_name = %s
            """, (table_name, column_name))
            exists = cursor.fetchone() is not None
            cursor.close()
            return exists
        except psycopg2.Error as e:
            logger.error(f"Error checking if column exists: {e}")
            raise
    



    
    def migrate_drop_user_schema(self, conn):
        """Migration: Drop user schema if it exists (no longer needed)."""
        try:
            cursor = conn.cursor()

            # Check if users table exists
            if self.table_exists(conn, 'users'):
                logger.info("Dropping users table (no longer needed)...")
                cursor.execute("DROP TABLE IF EXISTS users CASCADE")
                logger.info("Users table dropped successfully.")
            else:
                logger.info("Users table does not exist, skipping drop.")

            cursor.close()
        except psycopg2.Error as e:
            logger.error(f"Error dropping user schema: {e}")
            raise

    def migrate_add_user_id_to_chat_threads(self, conn):
        """Migration: Add user_id column to chat_threads table if it doesn't exist."""
        try:
            cursor = conn.cursor()

            # Check if chat_threads table exists
            if not self.table_exists(conn, 'chat_threads'):
                logger.info("chat_threads table does not exist, skipping migration.")
                cursor.close()
                return

            # Check if user_id column already exists
            if self.column_exists(conn, 'chat_threads', 'user_id'):
                logger.info("user_id column already exists in chat_threads, skipping migration.")
                cursor.close()
                return

            logger.info("Adding user_id column to chat_threads table...")

            # Add user_id column with a default value for existing rows
            cursor.execute("""
                ALTER TABLE chat_threads
                ADD COLUMN user_id VARCHAR(255) NOT NULL DEFAULT ''
            """)

            # Create indexes for user_id
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_user_id ON chat_threads(user_id)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_user_status ON chat_threads(user_id, status)
            """)

            # Update the composite index
            cursor.execute("""
                DROP INDEX IF EXISTS idx_chat_threads_workspace_agent
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_user_workspace_agent
                ON chat_threads(user_id, workspace_id, agent_id)
            """)

            logger.info("user_id column added to chat_threads successfully.")
            cursor.close()
        except psycopg2.Error as e:
            logger.error(f"Error adding user_id to chat_threads: {e}")
            raise

    def migrate_add_is_flagged_to_chat_messages(self, conn):
        """Migration: Add is_flagged column to chat_messages table if it doesn't exist."""
        try:
            cursor = conn.cursor()
            if not self.table_exists(conn, 'chat_messages'):
                logger.info("chat_messages table does not exist, skipping migration.")
                cursor.close()
                return
            if self.column_exists(conn, 'chat_messages', 'is_flagged'):
                logger.info("is_flagged column already exists in chat_messages, skipping migration.")
                cursor.close()
                return
            logger.info("Adding is_flagged column to chat_messages table...")
            cursor.execute("""
                ALTER TABLE chat_messages
                ADD COLUMN is_flagged BOOLEAN DEFAULT FALSE
            """)

            # Create index for flagged messages
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_messages_is_flagged ON chat_messages(is_flagged)
            """)

            logger.info("is_flagged column added to chat_messages successfully.")
            cursor.close()
        except psycopg2.Error as e:
            logger.error(f"Error adding is_flagged to chat_messages: {e}")
            raise

    def migrate_convert_ids_to_varchar(self, conn):
        """Migration: Convert user_id, workspace_id, and agent_id from INTEGER to VARCHAR."""
        try:
            cursor = conn.cursor()

            if not self.table_exists(conn, 'chat_threads'):
                logger.info("chat_threads table does not exist, skipping migration.")
                cursor.close()
                return

            # Check if user_id is already VARCHAR
            cursor.execute("""
                SELECT data_type FROM information_schema.columns
                WHERE table_name = 'chat_threads' AND column_name = 'user_id'
            """)
            result = cursor.fetchone()

            if result and result[0] == 'character varying':
                logger.info("✅ user_id, workspace_id, and agent_id are already VARCHAR, skipping migration.")
                cursor.close()
                return

            if result:
                logger.info(f"⚠️  Current user_id type is {result[0]}, converting to VARCHAR...")

            logger.info("🔄 Converting user_id, workspace_id, and agent_id from INTEGER to VARCHAR...")

            # Convert the columns
            cursor.execute("""
                ALTER TABLE chat_threads
                ALTER COLUMN user_id TYPE VARCHAR(255) USING user_id::text,
                ALTER COLUMN workspace_id TYPE VARCHAR(255) USING workspace_id::text,
                ALTER COLUMN agent_id TYPE VARCHAR(255) USING agent_id::text
            """)

            logger.info("✅ ID columns converted to VARCHAR successfully.")

            # Verify the conversion
            cursor.execute("""
                SELECT data_type FROM information_schema.columns
                WHERE table_name = 'chat_threads' AND column_name = 'user_id'
            """)
            verify_result = cursor.fetchone()
            if verify_result:
                logger.info(f"✅ Verification: user_id is now {verify_result[0]}")

            cursor.close()
        except psycopg2.Error as e:
            logger.error(f"❌ Error converting ID columns to VARCHAR: {e}")
            raise

    def migrate_convert_ids_to_bigint(self, conn):
        """Migration: Convert id columns from SERIAL (INTEGER) to BIGSERIAL (BIGINT)."""
        try:
            cursor = conn.cursor()

            if not self.table_exists(conn, 'chat_threads'):
                logger.info("chat_threads table does not exist, skipping BIGINT migration.")
                cursor.close()
                return

            # Check if chat_threads.id is already BIGINT
            cursor.execute("""
                SELECT data_type FROM information_schema.columns
                WHERE table_name = 'chat_threads' AND column_name = 'id'
            """)
            result = cursor.fetchone()

            if result and result[0] == 'bigint':
                logger.info("✅ ID columns are already BIGINT, skipping migration.")
                cursor.close()
                return

            if result:
                logger.info(f"⚠️  Current id type is {result[0]}, converting to BIGINT...")

            logger.info("🔄 Converting id columns from INTEGER to BIGINT...")

            # Convert chat_threads.id to BIGINT
            cursor.execute("""
                ALTER TABLE chat_threads
                ALTER COLUMN id TYPE BIGINT
            """)

            # Convert chat_messages.id to BIGINT
            if self.table_exists(conn, 'chat_messages'):
                cursor.execute("""
                    ALTER TABLE chat_messages
                    ALTER COLUMN id TYPE BIGINT,
                    ALTER COLUMN thread_id TYPE BIGINT,
                    ALTER COLUMN parent_message_id TYPE BIGINT
                """)

            logger.info("✅ ID columns converted to BIGINT successfully.")

            # Verify the conversion
            cursor.execute("""
                SELECT column_name, data_type FROM information_schema.columns
                WHERE table_name IN ('chat_threads', 'chat_messages') AND column_name IN ('id', 'thread_id', 'parent_message_id')
                ORDER BY table_name, column_name
            """)
            for row in cursor.fetchall():
                logger.info(f"✅ Verification: {row[0]} is now {row[1]}")

            cursor.close()
        except psycopg2.Error as e:
            logger.error(f"❌ Error converting ID columns to BIGINT: {e}")
            raise

    def create_chat_schema(self, conn):
        """Create the chat schema for chat threads and messages."""
        try:
            cursor = conn.cursor()

            # Create chat_threads table
            # Note: user_id, workspace_id and agent_id are stored as VARCHAR strings
            # as they are maintained by an external system and can be any format (numeric, UUID, alphanumeric)
            # id uses BIGINT for future scalability (supports up to 9.2 quintillion records)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_threads (
                    id BIGSERIAL PRIMARY KEY,
                    user_id VARCHAR(255) NOT NULL,
                    workspace_id VARCHAR(255) NOT NULL,
                    agent_id VARCHAR(255) NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    message_count INTEGER DEFAULT 0,
                    status VARCHAR(20) DEFAULT 'archived' CHECK (status IN ('in_progress', 'archived')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create composite index for common query pattern: user_id, workspace_id, agent_id
            # This is the primary index used for filtering threads by user, workspace, and agent
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_user_workspace_agent
                ON chat_threads(user_id, workspace_id, agent_id)
            """)

            # Create individual indexes for other query patterns
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_user_id ON chat_threads(user_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_workspace_id ON chat_threads(workspace_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_agent_id ON chat_threads(agent_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_created_at ON chat_threads(created_at DESC)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_status ON chat_threads(status)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_threads_user_status ON chat_threads(user_id, status)
            """)

            # Create chat_messages table
            # Uses BIGINT for id and foreign keys for future scalability
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id BIGSERIAL PRIMARY KEY,
                    thread_id BIGINT NOT NULL REFERENCES chat_threads(id) ON DELETE CASCADE,
                    content TEXT NOT NULL,
                    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
                    confidence_level FLOAT CHECK (confidence_level >= 0.0 AND confidence_level <= 1.0),
                    parent_message_id BIGINT REFERENCES chat_messages(id) ON DELETE SET NULL,
                    is_flagged BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create indexes for faster lookups
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_messages_thread_id ON chat_messages(thread_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_messages_created_at ON chat_messages(created_at DESC)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_messages_parent_message_id ON chat_messages(parent_message_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_messages_is_flagged ON chat_messages(is_flagged)
            """)

            cursor.close()
            logger.info("Chat schema created successfully.")
        except psycopg2.Error as e:
            logger.error(f"Error creating chat schema: {e}")
            raise

    def initialize(self):
        """Initialize the database and create schemas."""
        logger.info("Starting database initialization...")

        try:
            # Connect to admin database
            admin_conn = self.connect_to_admin()

            # Create knowledge_management database
            self.create_database(admin_conn)
            admin_conn.close()

            # Connect to knowledge_management database
            db_conn = self.connect_to_knowledge_db()

            # Run migrations
            logger.info("Running database migrations...")
            self.migrate_drop_user_schema(db_conn)
            self.migrate_add_user_id_to_chat_threads(db_conn)
            self.migrate_add_is_flagged_to_chat_messages(db_conn)
            self.migrate_convert_ids_to_varchar(db_conn)
            self.migrate_convert_ids_to_bigint(db_conn)

            # Create schemas
            # Note: workspace and agent schemas are maintained by external systems
            self.create_chat_schema(db_conn)

            db_conn.close()

            logger.info("Database initialization completed successfully.")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

