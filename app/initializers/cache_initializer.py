"""
Cache Initializer - Initialize cache configuration at application startup.

This module:
1. Verifies cache configuration is valid
2. Creates all enabled caches according to config (tests connection implicitly)
3. Registers ProtoStream schemas required for cache encoding
"""

import logging
from app.cache.cache_config import CacheConfig
from app.cache.cache_creator import CacheCreator
from app.cache.schema_manager import SchemaManager

logger = logging.getLogger(__name__)


class CacheInitializer:
    """Initialize cache configuration and create caches."""

    def __init__(self, config: CacheConfig = None):
        """
        Initialize cache initializer.

        Args:
            config: CacheConfig instance (optional, will load default if not provided)
        """
        self.config = config or CacheConfig()
        self.cache_creator = CacheCreator(self.config)
        self.schema_manager = SchemaManager(self.config)

    def initialize(self):
        """
        Initialize cache system:
        1. Verify configuration
        2. Create all enabled caches (tests connection implicitly)
        3. Register ProtoStream schemas

        Logs error message if initialization fails, but does not raise exception
        to allow application to start (cache is non-critical).
        """
        logger.info("Initializing cache system...")
        try:
            self._verify_configuration()
            self._create_caches()
            self._register_protostream_schemas()
            logger.info("✓ Cache initialization completed successfully")
        except ConnectionError as e:
            logger.error(f"✗ Cache initialization failed: Connection error")
            logger.error(f"   {e}")
            logger.error("   Cache will not be available for this session")
            logger.error("   Please check that Infinispan server is running and accessible")
        except ValueError as e:
            logger.error(f"✗ Cache initialization failed: Configuration error")
            logger.error(f"   {e}")
            logger.error("   Cache will not be available for this session")
        except Exception as e:
            logger.error(f"✗ Cache initialization failed: {e}")
            logger.error("   Cache will not be available for this session")

    def _verify_configuration(self):
        """Verify cache configuration is valid."""
        logger.debug("Verifying cache configuration...")

        # Check host
        if not self.config.host:
            raise ValueError("Cache host is not configured")

        # Check port
        if not self.config.port or self.config.port <= 0:
            raise ValueError("Cache port is not configured or invalid")

        # Check protocol
        if self.config.protocol not in ['rest', 'hotrod']:
            raise ValueError(f"Invalid protocol: {self.config.protocol}")

        # Check credentials
        if not self.config.username or not self.config.password:
            raise ValueError("Cache credentials are not configured")

        logger.debug(f"✓ Configuration verified: host={self.config.host}, port={self.config.port}, protocol={self.config.protocol}")

    def _create_caches(self):
        """
        Create all enabled caches according to configuration.

        This implicitly tests the connection - if cache creation succeeds,
        the connection is working. If it fails, an exception is raised.

        Raises:
            Exception: If connection fails or cache creation fails
        """
        logger.info("Creating caches from configuration...")

        # Get all cache names from config
        cache_names = self.config.get_cache_names()

        if not cache_names:
            logger.warning("No caches defined in configuration")
            return

        logger.info(f"Found {len(cache_names)} cache(s) in configuration: {', '.join(cache_names)}")

        # Track results
        created_count = 0
        skipped_count = 0

        # Create each enabled cache
        # Let exceptions propagate - they indicate connection errors
        for cache_name in cache_names:
            cache_config = self.config.get_cache_config(cache_name)

            # Check if cache is enabled
            if not cache_config.get('enabled', False):
                logger.info(f"  - Cache '{cache_name}': SKIPPED (disabled in config)")
                skipped_count += 1
                continue

            # Create cache - let exceptions propagate for connection errors
            logger.info(f"  - Cache '{cache_name}': Creating...")
            success = self.cache_creator.create_cache(cache_name)

            if success:
                logger.info(f"  - Cache '{cache_name}': ✓ READY")
                created_count += 1
            else:
                # create_cache() returned False - this shouldn't happen
                # because it should raise exception on errors
                raise Exception(f"Cache '{cache_name}' creation failed unexpectedly")

        # Summary
        logger.info(f"Cache creation summary: {created_count} created/verified, {skipped_count} skipped")

    def _register_protostream_schemas(self):
        """Register ProtoStream schemas required for cache encoding."""
        logger.info("Registering ProtoStream schemas...")

        # Register the CacheEntry schema
        success = self.schema_manager.register_cache_entry_schema()
        if not success:
            raise Exception("Failed to register CacheEntry schema")

        logger.info("✓ ProtoStream schemas registered successfully")

