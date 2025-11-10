import logging
from app.db.initializer import DatabaseInitializer
from app.config.db_config import DatabaseConfig
from app.cache.initializer import CacheInitializer
from app.config.cache_config import CacheConfig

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

