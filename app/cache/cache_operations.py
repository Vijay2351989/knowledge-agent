"""
Cache Operations - Put and get operations for Infinispan cache.

This module provides simple methods to put and get data from the cache.
It automatically ensures the cache exists before performing operations.
"""

import logging
import requests
import json
from typing import Any, Optional
from requests.auth import HTTPDigestAuth
from app.config.cache_config import CacheConfig
from app.cache.cache_creator import CacheCreator

logger = logging.getLogger(__name__)


class CacheOperations:
    """Perform put and get operations on Infinispan cache."""

    def __init__(self, config: CacheConfig = None):
        """
        Initialize cache operations.

        Args:
            config: CacheConfig instance (optional, will load default if not provided)
        """
        self.config = config or CacheConfig()
        self.base_url = self.config.get_rest_url()
        self.auth = HTTPDigestAuth(self.config.username, self.config.password)
        self.headers = {"Content-Type": "application/json"}
        self.cache_creator = CacheCreator(self.config)

    def put(self, cache_name: str, key: str, value: Any) -> bool:
        """
        Put a key-value pair into the cache.

        Automatically creates the cache if it doesn't exist.

        Args:
            cache_name: Name of the cache
            key: Cache key
            value: Value to store (will be JSON serialized)

        Returns:
            True if operation was successful, False otherwise
        """
        try:
            # Ensure cache exists
            if not self._ensure_cache_exists(cache_name):
                logger.error(f"Failed to ensure cache '{cache_name}' exists")
                return False

            # Serialize value to JSON
            if isinstance(value, str):
                json_value = value
            else:
                json_value = json.dumps(value)

            # Put value in cache
            url = f"{self.base_url}/caches/{cache_name}/{key}"
            logger.debug(f"Putting key '{key}' into cache '{cache_name}' with value: {json_value}")

            # Use proper headers for octet-stream encoding
            headers = {"Content-Type": "application/octet-stream"}

            response = requests.put(
                url,
                data=json_value.encode('utf-8'),
                auth=self.auth,
                headers=headers,
                timeout=10
            )

            if response.status_code in [200, 201, 204]:
                logger.info(f"✓ Successfully put key '{key}' into cache '{cache_name}'")
                logger.debug(f"Response status: {response.status_code}")
                return True
            else:
                logger.error(f"✗ Failed to put key '{key}': {response.status_code} - {response.text}")
                logger.error(f"Request URL: {url}")
                logger.error(f"Request Data: {json_value}")
                logger.error(f"Request Headers: {headers}")
                return False

        except Exception as e:
            logger.error(f"✗ Error putting key '{key}' into cache: {e}")
            return False

    def get(self, cache_name: str, key: str) -> Optional[Any]:
        """
        Get a value from the cache by key.

        Does NOT create cache if it doesn't exist. Returns None if cache doesn't exist.

        Args:
            cache_name: Name of the cache
            key: Cache key

        Returns:
            Value from cache (as string), or None if key not found, cache doesn't exist, or error occurred
        """
        try:
            # Check if cache exists (do NOT create it)
            if not self._cache_exists(cache_name):
                logger.warning(f"Cache '{cache_name}' does not exist. Cannot retrieve key '{key}'")
                return None

            # Get value from cache
            url = f"{self.base_url}/caches/{cache_name}/{key}"
            logger.debug(f"Getting key '{key}' from cache '{cache_name}'")

            response = requests.get(
                url,
                auth=self.auth,
                timeout=10
            )

            if response.status_code == 200:
                logger.debug(f"✓ Successfully retrieved key '{key}' from cache '{cache_name}'")
                return response.text
            elif response.status_code == 404:
                logger.debug(f"Key '{key}' not found in cache '{cache_name}'")
                return None
            else:
                logger.error(f"✗ Failed to get key '{key}': {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"✗ Error getting key '{key}' from cache: {e}")
            return None

    def delete(self, cache_name: str, key: str) -> bool:
        """
        Delete a key from the cache.

        Does NOT create cache if it doesn't exist. Returns False if cache doesn't exist.

        Args:
            cache_name: Name of the cache
            key: Cache key

        Returns:
            True if operation was successful, False if cache doesn't exist or error occurred
        """
        try:
            # Check if cache exists (do NOT create it)
            if not self._cache_exists(cache_name):
                logger.warning(f"Cache '{cache_name}' does not exist. Cannot delete key '{key}'")
                return False

            # Delete key from cache
            url = f"{self.base_url}/caches/{cache_name}/{key}"
            logger.debug(f"Deleting key '{key}' from cache '{cache_name}'")

            response = requests.delete(
                url,
                auth=self.auth,
                timeout=10
            )

            if response.status_code in [200, 204]:
                logger.debug(f"✓ Successfully deleted key '{key}' from cache '{cache_name}'")
                return True
            elif response.status_code == 404:
                logger.debug(f"Key '{key}' not found in cache '{cache_name}'")
                return True  # Key doesn't exist, so deletion is successful
            else:
                logger.error(f"✗ Failed to delete key '{key}': {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"✗ Error deleting key '{key}' from cache: {e}")
            return False

    def _cache_exists(self, cache_name: str) -> bool:
        """
        Check if a cache exists. Does NOT create it.

        Args:
            cache_name: Name of the cache

        Returns:
            True if cache exists, False otherwise
        """
        try:
            return self.cache_creator.cache_exists(cache_name)
        except Exception as e:
            logger.error(f"✗ Error checking if cache '{cache_name}' exists: {e}")
            return False

    def _ensure_cache_exists(self, cache_name: str) -> bool:
        """
        Ensure the cache exists. Creates it if it doesn't.

        Used by put() operation to automatically create cache if needed.

        Args:
            cache_name: Name of the cache

        Returns:
            True if cache exists or was created successfully, False otherwise
        """
        try:
            # Check if cache exists
            if self.cache_creator.cache_exists(cache_name):
                logger.debug(f"Cache '{cache_name}' already exists")
                return True

            # Cache doesn't exist, create it
            logger.info(f"Cache '{cache_name}' does not exist, creating it...")
            success = self.cache_creator.create_cache(cache_name)

            if success:
                logger.info(f"✓ Cache '{cache_name}' created successfully")
                return True
            else:
                logger.error(f"✗ Failed to create cache '{cache_name}'")
                return False

        except Exception as e:
            logger.error(f"✗ Error ensuring cache exists: {e}")
            return False

