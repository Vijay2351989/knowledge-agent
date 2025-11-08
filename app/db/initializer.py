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
    
    def create_user_schema(self, conn):
        """Create the user schema in the knowledge_management database."""
        try:
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    age INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create index on email for faster lookups
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)
            """)
            
            cursor.close()
            logger.info("User schema created successfully.")
        except psycopg2.Error as e:
            logger.error(f"Error creating user schema: {e}")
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
            
            # Create user schema
            self.create_user_schema(db_conn)
            db_conn.close()
            
            logger.info("Database initialization completed successfully.")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

