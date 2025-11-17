import logging
from app.initializers.db_initializer import DatabaseInitializer
from app.db.db_config import DatabaseConfig
from app.initializers.cache_initializer import CacheInitializer
from app.cache.cache_config import CacheConfig
from app.initializers.queue_initializer import QueueInitializer

logger = logging.getLogger(__name__)


class AppInitializer:
    """Initialize the application on startup."""
    
    @staticmethod
    def initialize():
        """Run all initialization tasks."""
        logger.info("Initializing application...")

        try:
            # Initialize database
            AppInitializer._initialize_database()

            # Initialize cache
            AppInitializer._initialize_cache()

            # Initialize queue
            AppInitializer._initialize_queue()

            logger.info("Application initialization completed successfully.")
        except Exception as e:
            logger.error(f"Application initialization failed: {e}")
            raise
    
    @staticmethod
    def _initialize_database():
        """Initialize the database."""
        logger.info("Initializing database...")
        try:
            config = DatabaseConfig()
            db_initializer = DatabaseInitializer(config)
            db_initializer.initialize()
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

    @staticmethod
    def _initialize_cache():
        """Initialize the cache."""
        logger.info("Initializing cache...")
        try:
            config = CacheConfig()
            cache_initializer = CacheInitializer(config)
            cache_initializer.initialize()
        except Exception as e:
            logger.error(f"Cache initialization failed: {e}")
            raise

    @staticmethod
    def _initialize_queue():
        """Initialize the queue."""
        logger.info("Initializing queue...")
        try:
            # Get singleton instance and initialize
            queue_initializer = QueueInitializer.get_instance(start_consumers=True)
            queue_initializer.initialize()
        except Exception as e:
            logger.error(f"Queue initialization failed: {e}")
            raise

