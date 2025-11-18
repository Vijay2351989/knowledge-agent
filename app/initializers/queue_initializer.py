"""
Queue Initializer - Initialize queue configuration at application startup.

This module:
1. Verifies queue configuration is valid
2. Creates all configured queues (tests connection implicitly via Jolokia API)
3. Creates and starts consumers for all configured queues

Singleton Pattern:
    QueueInitializer is a singleton - only one instance exists per application.
    Use get_instance() to get or create the singleton instance.

Usage:
    from app.initializers.queue_initializer import QueueInitializer

    # Get singleton instance (creates if doesn't exist)
    initializer = QueueInitializer.get_instance(start_consumers=False)

    # Initialize queues
    initializer.initialize()

    # Register consumers manually via consumer manager
    manager = initializer.get_consumer_manager()
    manager.register_consumer('default', my_handler)
    manager.start()

    # Shutdown
    initializer.stop_consumers()
"""

import logging
import importlib
from typing import Optional, Callable
from app.queue_qpid.queue_config import QueueConfig
from app.queue_qpid.queue_creator import QueueCreator
from app.queue_qpid.consumer_manager import QueueConsumerManager

logger = logging.getLogger(__name__)


class QueueInitializer:
    """
    Initialize queue configuration, create queues, and start consumers.

    Singleton pattern - only one instance exists per application.
    Use get_instance() to get the singleton instance.
    """

    _instance: Optional['QueueInitializer'] = None
    _initialized: bool = False

    def __new__(cls, *args, **kwargs):
        """Ensure only one instance exists (singleton pattern)."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(
        self,
        config: QueueConfig = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        retry_backoff: float = 5.0,
        start_consumers: bool = True,
        consumer_retry_delay: int = 10,
        consumer_max_retry_delay: int = 60
    ):
        """
        Initialize queue initializer (singleton).

        Note: This is called every time QueueInitializer() is instantiated,
        but only the first call will actually initialize the instance.
        Use get_instance() for more explicit singleton access.

        Args:
            config: QueueConfig instance (optional, will load default if not provided)
            max_retries: Maximum number of retry attempts for queue operations (default: 3)
            retry_delay: Initial delay between retries in seconds (default: 1.0)
            retry_backoff: Backoff multiplier for retry delay (default: 5.0)
            start_consumers: Whether to start consumers after initialization (default: True)
            consumer_retry_delay: Initial retry delay for consumers in seconds (default: 10)
            consumer_max_retry_delay: Maximum retry delay for consumers in seconds (default: 300)
        """
        # Only initialize once
        if QueueInitializer._initialized:
            return

        self.config = config or QueueConfig()
        self.queue_creator = QueueCreator(
            self.config,
            max_retries=max_retries,
            retry_delay=retry_delay,
            retry_backoff=retry_backoff
        )
        self.start_consumers = start_consumers
        self.consumer_retry_delay = consumer_retry_delay
        self.consumer_max_retry_delay = consumer_max_retry_delay

        # Create consumer manager immediately (even if start_consumers=False)
        # This allows users to register consumers manually
        self.consumer_manager = QueueConsumerManager(
            config=self.config,
            retry_delay=self.consumer_retry_delay,
            max_retry_delay=self.consumer_max_retry_delay
        )

        QueueInitializer._initialized = True

    @classmethod
    def get_instance(
        cls,
        config: QueueConfig = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        retry_backoff: float = 5.0,
        start_consumers: bool = True,
        consumer_retry_delay: int = 10,
        consumer_max_retry_delay: int = 300
    ) -> 'QueueInitializer':
        """
        Get the singleton instance of QueueInitializer.

        If instance doesn't exist, creates it with the provided parameters.
        If instance already exists, returns existing instance (parameters are ignored).

        Args:
            config: QueueConfig instance (optional, will load default if not provided)
            max_retries: Maximum number of retry attempts for queue operations (default: 3)
            retry_delay: Initial delay between retries in seconds (default: 1.0)
            retry_backoff: Backoff multiplier for retry delay (default: 5.0)
            start_consumers: Whether to start consumers after initialization (default: True)
            consumer_retry_delay: Initial retry delay for consumers in seconds (default: 10)
            consumer_max_retry_delay: Maximum retry delay for consumers in seconds (default: 300)

        Returns:
            QueueInitializer singleton instance

        Example:
            # First call creates the instance
            initializer = QueueInitializer.get_instance(start_consumers=True)

            # Subsequent calls return the same instance
            same_initializer = QueueInitializer.get_instance()
            assert initializer is same_initializer
        """
        if cls._instance is None:
            cls._instance = cls(
                config=config,
                max_retries=max_retries,
                retry_delay=retry_delay,
                retry_backoff=retry_backoff,
                start_consumers=start_consumers,
                consumer_retry_delay=consumer_retry_delay,
                consumer_max_retry_delay=consumer_max_retry_delay
            )
        return cls._instance

    @classmethod
    def reset_instance(cls):
        """
        Reset the singleton instance.

        This is primarily for testing purposes.
        Stops consumers if running before resetting.
        """
        if cls._instance is not None:
            # Stop consumers if they're running
            if cls._instance.consumer_manager is not None:
                cls._instance.stop_consumers()
        cls._instance = None
        cls._initialized = False

    def initialize(self):
        """
        Initialize queue system:
        1. Verify configuration
        2. Create all configured queues (tests connection implicitly)
        3. Start consumers for all queues (if start_consumers=True)

        Logs error message if initialization fails, but does not raise exception
        to allow application to start (queue is non-critical).
        """
        logger.info("Initializing queue system...")
        try:
            self._verify_configuration()
            self._create_queues()

            # Start consumers if enabled
            if self.start_consumers:
                self._start_consumers()

            logger.info("✓ Queue initialization completed successfully")
        except ConnectionError as e:
            logger.error("✗ Queue initialization failed: Connection error")
            logger.error(f"   {e}")
            logger.error("   Please check that Artemis server is running and accessible")
            logger.error("   Queue will not be available for this session")
        except ValueError as e:
            logger.error("✗ Queue initialization failed: Configuration error")
            logger.error(f"   {e}")
            logger.error("   Please verify queue configuration in queue_config.json")
            logger.error("   Queue will not be available for this session")
        except Exception as e:
            logger.error(f"✗ Queue initialization failed: {e}")
            logger.error("   Queue will not be available for this session")

    def _verify_configuration(self):
        """Verify queue configuration is valid."""
        logger.debug(f"Verifying queue configuration...")

        # Check host
        if not self.config.host:
            raise ValueError("Queue host is not configured")

        # Check port
        if not self.config.port or self.config.port <= 0:
            raise ValueError("Queue port is not configured or invalid")

        # Check protocol
        if self.config.protocol not in ['stomp', 'amqp']:
            raise ValueError(f"Invalid protocol: {self.config.protocol}")

        # Check credentials
        if not self.config.username or not self.config.password:
            raise ValueError("Queue credentials are not configured")

        logger.debug(
            f"Configuration verified: host={self.config.host}, "
            f"port={self.config.port}, protocol={self.config.protocol}"
        )

    def _create_queues(self):
        """
        Create queues using Artemis management API.

        Raises:
            ConnectionError: If cannot connect to Artemis management API
            ValueError: If queue configuration is invalid
            Exception: If queue creation fails
        """
        logger.info("Creating queues via Artemis management API...")

        # Get all configured queues
        queues = self.config.config.get('queues', {})

        if not queues:
            logger.warning("No queues defined in configuration")
            return

        logger.info(f"Found {len(queues)} queue(s) in configuration")

        # Track results
        created_count = 0
        skipped_count = 0

        for queue_key, queue_config in queues.items():
            queue_name = queue_config.get('name')
            durable = queue_config.get('durable', True)
            auto_delete = queue_config.get('auto_delete', False)
            routing_type = queue_config.get('routing_type', 'ANYCAST')

            if not queue_name:
                logger.warning(f"Queue '{queue_key}' has no name, skipping")
                skipped_count += 1
                continue

            # Create queue using queue creator
            # Exceptions will propagate to initialize() method
            self.queue_creator.create_queue(queue_name, durable, auto_delete, routing_type)
            created_count += 1

        logger.info(f"Queue creation summary: {created_count} created/verified, {skipped_count} skipped")

    def _discover_handler(self, queue_name: str) -> Optional[Callable]:
        """
        Discover handler for a queue by looking in app/listeners folder.

        Looks for a file named {queue_name}.py in app/listeners folder.
        If found, tries to import the queue_handler function from it.

        Args:
            queue_name: Queue key from config (e.g., 'default', 'chat')

        Returns:
            Handler function if found, None otherwise
        """
        try:
            # Try to import the handler module
            module_name = f"app.listeners.{queue_name}"
            logger.debug(f"Looking for handler in {module_name}...")

            module = importlib.import_module(module_name)

            # Check if module has queue_handler function
            if hasattr(module, 'queue_handler'):
                handler = getattr(module, 'queue_handler')
                logger.info(f"✓ Found handler for queue '{queue_name}' in {module_name}")
                return handler
            else:
                logger.debug(f"Module {module_name} exists but has no queue_handler function")
                return None

        except ModuleNotFoundError:
            logger.debug(f"No handler module found for queue '{queue_name}' (app/listeners/{queue_name}.py)")
            return None
        except Exception as e:
            logger.warning(f"Error loading handler for queue '{queue_name}': {e}")
            return None

    def _start_consumers(self):
        """
        Start consumers for configured queues that have auto_consumer=true.

        Automatically discovers handlers from app/listeners folder.
        For each queue with auto_consumer=true, looks for app/listeners/{queue_name}.py with a queue_handler function.
        If no handler found, uses default handler (None).
        """
        logger.info("Starting consumers for queues with auto_consumer=true...")

        try:
            # Get all queue names from config
            queue_names = self.config.get_queue_names()

            if not queue_names:
                logger.warning("No queues found in configuration")
                return

            # Track consumers created
            consumers_created = 0
            consumers_skipped = 0

            # Register a consumer for each queue that has auto_consumer=true
            for queue_name in queue_names:
                # Get queue configuration
                queue_config = self.config.get_queue_config(queue_name)
                
                # Check if auto_consumer is enabled (default to False if not specified)
                auto_consumer = queue_config.get('auto_consumer', False)
                
                if not auto_consumer:
                    logger.info(f"Skipping consumer for '{queue_name}' - auto_consumer=false")
                    consumers_skipped += 1
                    continue

                # Discover handler for this queue
                handler = self._discover_handler(queue_name)

                if handler:
                    logger.info(f"Registering consumer for '{queue_name}' with custom handler")
                else:
                    logger.info(f"Registering consumer for '{queue_name}' with default handler")

                # Register consumer (manager creates it internally)
                self.consumer_manager.register_consumer(queue_name, handler)
                consumers_created += 1

            if consumers_created == 0:
                logger.warning("No consumers created - no queues have auto_consumer=true")
                return

            # Start all consumers (one thread per queue)
            self.consumer_manager.start()

            logger.info(f"✓ Consumer summary: {consumers_created} started, {consumers_skipped} skipped")

        except Exception as e:
            logger.error(f"Failed to start consumers: {e}", exc_info=True)
            raise

    def stop_consumers(self):
        """
        Stop all consumers gracefully.

        This should be called during application shutdown.
        """
        if self.consumer_manager:
            logger.info("Stopping all consumers...")
            self.consumer_manager.stop()
            logger.info("✓ All consumers stopped")
        else:
            logger.warning("No consumer manager to stop")

    def get_consumer_manager(self) -> QueueConsumerManager:
        """
        Get the consumer manager instance.

        The consumer manager is always available (created during initialization),
        even if start_consumers=False. This allows manual consumer registration.

        Returns:
            QueueConsumerManager instance

        Example:
            # Get initializer
            initializer = QueueInitializer.get_instance(start_consumers=False)
            initializer.initialize()

            # Get consumer manager and register consumers manually
            manager = initializer.get_consumer_manager()
            manager.register_consumer('default', my_handler)
            manager.start()
        """
        return self.consumer_manager




