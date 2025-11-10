"""
Cache Singleton - Singleton instances for CacheCreator and CacheOperations.

This module provides singleton instances of CacheCreator and CacheOperations
to ensure a single instance is used across the entire application.
"""

import logging
from typing import Optional
from app.config.cache_config import CacheConfig
from app.cache.cache_creator import CacheCreator
from app.cache.cache_operations import CacheOperations

logger = logging.getLogger(__name__)


class CacheSingleton:
    """Singleton manager for cache instances."""

    _cache_creator_instance: Optional[CacheCreator] = None
    _cache_operations_instance: Optional[CacheOperations] = None
    _config_instance: Optional[CacheConfig] = None

    @classmethod
    def get_cache_creator(cls) -> CacheCreator:
        """
        Get singleton instance of CacheCreator.

        Returns:
            CacheCreator singleton instance
        """
        if cls._cache_creator_instance is None:
            logger.debug("Creating CacheCreator singleton instance")
            config = cls.get_cache_config()
            cls._cache_creator_instance = CacheCreator(config)
        return cls._cache_creator_instance

    @classmethod
    def get_cache_operations(cls) -> CacheOperations:
        """
        Get singleton instance of CacheOperations.

        Returns:
            CacheOperations singleton instance
        """
        if cls._cache_operations_instance is None:
            logger.debug("Creating CacheOperations singleton instance")
            config = cls.get_cache_config()
            cls._cache_operations_instance = CacheOperations(config)
        return cls._cache_operations_instance

    @classmethod
    def get_cache_config(cls) -> CacheConfig:
        """
        Get singleton instance of CacheConfig.

        Returns:
            CacheConfig singleton instance
        """
        if cls._config_instance is None:
            logger.debug("Creating CacheConfig singleton instance")
            cls._config_instance = CacheConfig()
        return cls._config_instance

    @classmethod
    def reset(cls) -> None:
        """
        Reset all singleton instances.

        Useful for testing or when you need to reinitialize.
        """
        logger.info("Resetting all cache singleton instances")
        cls._cache_creator_instance = None
        cls._cache_operations_instance = None
        cls._config_instance = None


# Convenience functions for easy access
def get_cache_creator() -> CacheCreator:
    """Get singleton CacheCreator instance."""
    return CacheSingleton.get_cache_creator()


def get_cache_operations() -> CacheOperations:
    """Get singleton CacheOperations instance."""
    return CacheSingleton.get_cache_operations()


def get_cache_config() -> CacheConfig:
    """Get singleton CacheConfig instance."""
    return CacheSingleton.get_cache_config()


def reset_cache_singletons() -> None:
    """Reset all cache singleton instances."""
    CacheSingleton.reset()

