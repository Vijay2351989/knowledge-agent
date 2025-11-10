"""
Cache Creator - Creates Infinispan caches from configuration.

This module reads cache configurations and creates distributed caches
with proper settings for memory size, TTL, L1 size, and L1 expiration.
"""

import logging
import requests
from typing import Dict, Any
from requests.auth import HTTPDigestAuth
from app.config.cache_config import CacheConfig

logger = logging.getLogger(__name__)


class CacheCreator:
    """Creates and manages Infinispan caches from configuration."""

    def __init__(self, config: CacheConfig = None):
        """
        Initialize cache creator.

        Args:
            config: CacheConfig instance (optional, will load default if not provided)
        """
        self.config = config or CacheConfig()
        self.base_url = self.config.get_rest_url()
        self.auth = HTTPDigestAuth(self.config.username, self.config.password)
        self.headers = {"Content-Type": "application/json"}
    
    def cache_exists(self, cache_name: str) -> bool:
        """Check if a cache exists."""
        try:
            url = f"{self.base_url}/caches/{cache_name}"
            response = requests.get(url, auth=self.auth, timeout=10)
            exists = response.status_code == 200
            logger.debug(f"Cache '{cache_name}' exists: {exists} (status: {response.status_code})")
            return exists
        except Exception as e:
            logger.debug(f"Error checking cache existence for '{cache_name}': {e}")
            return False

    def create_cache(self, cache_name: str) -> bool:
        """
        Create a distributed cache by cache name.

        Reads configuration from cache_config.json, checks if cache is enabled,
        and creates the cache with proper settings.

        Args:
            cache_name: Name of the cache to create

        Returns:
            True if cache was created successfully, False otherwise
        """
        try:
            # Check if cache is configured
            cache_config = self.config.get_cache_config(cache_name)
            if not cache_config:
                logger.error(f"Cache '{cache_name}' not found in configuration")
                return False

            # Check if cache is enabled
            if not cache_config.get('enabled', False):
                logger.info(f"Cache '{cache_name}' is disabled in configuration, skipping creation")
                return False

            # Check if cache already exists
            if self.cache_exists(cache_name):
                logger.info(f"Cache '{cache_name}' already exists, skipping creation")
                return True

            # Build cache configuration
            infinispan_config = self._build_cache_config(cache_config)

            # Create cache
            url = f"{self.base_url}/caches/{cache_name}"
            logger.info(f"Creating cache '{cache_name}'...")

            response = requests.post(
                url,
                json=infinispan_config,
                auth=self.auth,
                headers=self.headers,
                timeout=30
            )

            if response.status_code in [200, 201]:
                logger.info(f"✓ Cache '{cache_name}' created successfully")
                return True
            else:
                logger.error(f"✗ Failed to create cache '{cache_name}': {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"✗ Error creating cache '{cache_name}': {e}")
            return False
    
    def _build_cache_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build Infinispan distributed cache configuration from settings.

        Args:
            config: Configuration dict with cache settings

        Returns:
            Infinispan cache configuration dict
        """
        # Convert memory size to bytes for Infinispan
        memory_size = config.get('memory_size', '50MB')

        # Convert TTL hours to milliseconds
        ttl_hours = config.get('ttl_hours', 2)
        ttl_ms = ttl_hours * 60 * 60 * 1000

        # Convert L1 expiration to milliseconds
        l1_expiration_ms = self._get_l1_expiration_ms(config)

        # Build the cache configuration
        cache_config = {
            "distributed-cache": {
                "mode": "SYNC",
                "owners": 2,
                "segments": 256,
                "statistics": True,
                "l1-lifespan": l1_expiration_ms,
                "l1-cleanup-interval": l1_expiration_ms,
                "memory": {
                    "max-size": memory_size,
                    "when-full": "REMOVE",
                    "storage": "OFF_HEAP"
                },
                "expiration": {
                    "lifespan": ttl_ms
                },
                "encoding": {
                    "key": {
                        "media-type": "application/octet-stream"
                    },
                    "value": {
                        "media-type": "application/octet-stream"
                    }
                }
            }
        }

        return cache_config
    
    def _get_l1_expiration_ms(self, config: Dict[str, Any]) -> int:
        """
        Get L1 expiration in milliseconds from config.
        
        Supports both l1_expiration_minutes and l1_expiration_hours.
        """
        # Check for minutes first
        if 'l1_expiration_minutes' in config:
            minutes = config['l1_expiration_minutes']
            return minutes * 60 * 1000
        
        # Check for hours
        if 'l1_expiration_hours' in config:
            hours = config['l1_expiration_hours']
            return hours * 60 * 60 * 1000
        
        # Default: 30 minutes
        return 30 * 60 * 1000
    



