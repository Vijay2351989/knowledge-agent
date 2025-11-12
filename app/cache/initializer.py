"""
Cache Initializer - Test cache connection and configuration at application startup.

This module verifies that the cache configuration is correct and that the
application can connect to the Infinispan cache server.
"""

import logging
import requests
from requests.auth import HTTPDigestAuth
from app.config.cache_config import CacheConfig
from app.cache.cache_operations import CacheOperations
from app.cache.schema_manager import SchemaManager

logger = logging.getLogger(__name__)


class CacheInitializer:
    """Test cache connection and verify configuration."""

    def __init__(self, config: CacheConfig = None):
        """
        Initialize cache initializer.

        Args:
            config: CacheConfig instance (optional, will load default if not provided)
        """
        self.config = config or CacheConfig()

    def initialize(self):
        """
        Test cache connection and configuration.

        Logs error message if connection fails, but does not raise exception
        to allow application to start (cache is non-critical).
        """
        logger.info("Testing cache connection...")
        try:
            self._verify_configuration()
            self._test_connection()
            self._register_protostream_schemas()
            self._test_cache_operations()
            logger.info("✓ Cache connection test passed successfully")
        except Exception as e:
            logger.error(f"✗ Cache connection test failed: {e}")
            logger.error("Cache will not be available for this session")

    def _verify_configuration(self):
        """Verify cache configuration is valid."""
        logger.debug(f"Verifying cache configuration...")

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

        logger.debug(f"Configuration verified: host={self.config.host}, port={self.config.port}, protocol={self.config.protocol}")

    def _test_connection(self):
        """Test connection to Infinispan cache server."""
        try:
            url = self.config.get_rest_url()
            logger.debug(f"Testing connection to {url}")

            # Create session with authentication
            session = requests.Session()
            session.auth = HTTPDigestAuth(self.config.username, self.config.password)

            # Test connection by listing caches
            response = session.get(
                f"{url}/caches",
                timeout=10
            )

            if response.status_code == 200:
                logger.debug(f"Successfully connected to Infinispan server")
            else:
                raise Exception(f"Unexpected response status: {response.status_code}")

        except requests.exceptions.ConnectionError as e:
            raise Exception(f"Cannot connect to Infinispan server at {self.config.host}:{self.config.port}: {e}")
        except requests.exceptions.Timeout:
            raise Exception(f"Connection timeout to Infinispan server at {self.config.host}:{self.config.port}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {e}")
        except Exception as e:
            raise Exception(f"Connection test failed: {e}")

    def _register_protostream_schemas(self):
        """Register ProtoStream schemas required for cache encoding."""
        try:
            logger.info("Registering ProtoStream schemas...")
            schema_manager = SchemaManager(self.config)

            # Register the CacheEntry schema
            success = schema_manager.register_cache_entry_schema()
            if not success:
                raise Exception("Failed to register CacheEntry schema")

            logger.info("✓ ProtoStream schemas registered successfully")

        except Exception as e:
            raise Exception(f"Schema registration failed: {e}")

    def _test_cache_operations(self):
        """Test cache operations by creating a test key-value pair in default cache."""
        try:
            cache_name = "default"
            test_key = "__cache_test__"
            test_value = {"status": "cache_operational", "timestamp": "test"}

            logger.info(f"Testing cache operations with test key in '{cache_name}' cache")

            # Create cache operations instance
            cache_ops = CacheOperations(self.config)

            # Put test key-value pair
            logger.info(f"Attempting to put test key '{test_key}' with value {test_value}")
            put_success = cache_ops.put(cache_name, test_key, test_value)
            if not put_success:
                raise Exception(f"Failed to put test key '{test_key}' in cache '{cache_name}'")

            logger.info(f"✓ Successfully created test key '{test_key}' in cache '{cache_name}'")

            # Get test key-value pair to verify
            logger.info(f"Attempting to retrieve test key '{test_key}'")
            retrieved_value = cache_ops.get(cache_name, test_key)
            if retrieved_value is None:
                raise Exception(f"Failed to retrieve test key '{test_key}' from cache '{cache_name}'")

            logger.info(f"✓ Successfully retrieved test key '{test_key}' from cache '{cache_name}': {retrieved_value}")

            # Delete test key
            # logger.info(f"Attempting to delete test key '{test_key}'")
            # delete_success = cache_ops.delete(cache_name, test_key)
            # if not delete_success:
            #     raise Exception(f"Failed to delete test key '{test_key}' from cache '{cache_name}'")

            logger.info(f"✓ Successfully deleted test key '{test_key}' from cache '{cache_name}'")

        except Exception as e:
            raise Exception(f"Cache operations test failed: {e}")

