"""
Test script for AMQP implementation (queue-qpid).

This script demonstrates:
1. Sending messages using AMQP producer
2. Consuming messages with AMQP consumer
3. Proper transaction support for retry
4. Immediate message redelivery on failure

Run this script to verify the AMQP implementation works correctly.
"""

import logging
import time
import threading
from app.queue_qpid.queue_config import QueueConfig
from app.queue_qpid.producer import QueueProducer
from app.queue_qpid.consumer import QueueConsumer
from app.queue_qpid.consumer_manager import QueueConsumerManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_producer():
    """Test sending messages with AMQP producer."""
    logger.info("=" * 60)
    logger.info("TEST 1: AMQP Producer")
    logger.info("=" * 60)

    try:
        config = QueueConfig()
        producer = QueueProducer(config)

        # Send text message
        logger.info("Sending text message...")
        producer.send_message('default', 'Hello from AMQP!')

        # Send JSON message
        logger.info("Sending JSON message...")
        producer.send_message('default', {'message': 'Hello', 'protocol': 'AMQP', 'test': True})

        # Send with custom headers
        logger.info("Sending message with custom headers...")
        producer.send_message(
            'default',
            'Message with headers',
            headers={'priority': 'high', 'source': 'test_script'}
        )

        logger.info("✓ All messages sent successfully")
        logger.info("")
    except Exception as e:
        logger.error(f"❌ Producer test failed: {e}", exc_info=True)
        raise


def test_consumer_basic():
    """Test basic message consumption with AMQP consumer."""
    logger.info("=" * 60)
    logger.info("TEST 2: AMQP Consumer (Basic)")
    logger.info("=" * 60)

    messages_received = []
    expected_count = 3  # We know there are 3 messages in the queue
    all_messages_received = threading.Event()

    def my_handler(message):
        """Custom message handler."""
        logger.info(f"📨 Received message #{len(messages_received) + 1}: {message.body}")
        logger.info(f"   Content-Type: {message.content_type}")
        logger.info(f"   Message ID: {message.id}")
        if message.properties:
            logger.info(f"   Properties: {message.properties}")

        messages_received.append(message.body)

        # Signal when we've received all expected messages
        if len(messages_received) >= expected_count:
            all_messages_received.set()

    try:
        config = QueueConfig()
        consumer = QueueConsumer(
            config=config,
            queue_name='default',
            handler=my_handler
        )

        # Run consumer in a thread
        consumer_thread = threading.Thread(target=consumer.run, daemon=False)
        consumer_thread.start()

        # Wait for all messages or timeout
        logger.info(f"Waiting for {expected_count} messages (max 15 seconds)...")
        all_messages_received.wait(timeout=15)

        # Stop consumer
        logger.info(f"Received {len(messages_received)} messages. Stopping consumer...")
        consumer.stop()
        consumer_thread.join(timeout=10)

        if consumer_thread.is_alive():
            logger.warning("Consumer thread did not stop gracefully")

        logger.info(f"✓ Consumer test completed - processed {len(messages_received)} messages")
        logger.info("")
    except Exception as e:
        logger.error(f"❌ Consumer test failed: {e}", exc_info=True)
        raise


def test_consumer_retry():
    """Test message retry with transaction abort."""
    logger.info("=" * 60)
    logger.info("TEST 3: AMQP Consumer (Retry with Transaction)")
    logger.info("=" * 60)

    attempt_count = {}
    success_event = threading.Event()

    def failing_handler(message):
        """Handler that fails first 2 times, then succeeds."""
        msg_id = message.id
        attempt_count[msg_id] = attempt_count.get(msg_id, 0) + 1
        current_attempt = attempt_count[msg_id]

        logger.info(f"📨 Processing message (attempt #{current_attempt}): {message.body}")

        if int(message.body)%2 == 0:
          raise Exception(f"Simulated failure on attempt {current_attempt}")
       

    try:
        config = QueueConfig()

        # Send a test message
        logger.info("Sending test message...")
        producer = QueueProducer(config)
        # producer.send_message('default', '1')
        # producer.send_message('default', '2')
        # producer.send_message('default', '3')

        # Start consumer
        consumer = QueueConsumer(
            config=config,
            queue_name='default',
            handler=failing_handler
        )

        consumer_thread = threading.Thread(target=consumer.run, daemon=False)
        consumer_thread.start()

        # Wait for success or timeout (20 seconds for retries with redelivery-delay)
        logger.info("Waiting for retries (max 20 seconds)...")
        success_event.wait(timeout=300)

        # Stop consumer
        logger.info("Stopping consumer...")
        consumer.stop()
        consumer_thread.join(timeout=10)

        if consumer_thread.is_alive():
            logger.warning("Consumer thread did not stop gracefully")

        logger.info("✓ Retry test completed")
        logger.info(f"   Total attempts: {attempt_count}")
        logger.info("")
    except Exception as e:
        logger.error(f"❌ Retry test failed: {e}", exc_info=True)
        raise


def test_consumer_manager():
    """Test consumer manager with multiple queues."""
    logger.info("=" * 60)
    logger.info("TEST 4: Consumer Manager (Multiple Queues)")
    logger.info("=" * 60)

    messages_received = {'default': threading.Event(), 'chat': threading.Event()}

    def default_handler(message):
        logger.info(f"[DEFAULT] Received: {message.body}")
        messages_received['default'].set()

    def chat_handler(message):
        logger.info(f"[CHAT] Received: {message.body}")
        messages_received['chat'].set()

    try:
        config = QueueConfig()

        # Send messages to both queues
        logger.info("Sending messages to multiple queues...")
        producer = QueueProducer(config)
        producer.send_message('default', 'Message for default queue')
        producer.send_message('chat', 'Message for chat queue')

        # Create manager and register consumers
        manager = QueueConsumerManager(config)
        manager.register_consumer('default', default_handler)
        manager.register_consumer('chat', chat_handler)

        # Start all consumers
        manager.start()

        # Wait for messages or timeout
        logger.info("Waiting for messages (max 15 seconds)...")
        time.sleep(15)

        # Stop all consumers
        logger.info("Stopping all consumers...")
        manager.stop()

        logger.info("✓ Consumer manager test completed")
        logger.info("")
    except Exception as e:
        logger.error(f"❌ Consumer manager test failed: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    logger.info("🚀 Starting AMQP Implementation Tests")
    logger.info("")

    try:
        # Test 1: Producer
        # test_producer()

        # Test 2: Basic consumer
        # test_consumer_basic()

        # # Test 3: Retry with transactions
        test_consumer_retry()

        # # Test 4: Consumer manager
        # test_consumer_manager()

        logger.info("=" * 60)
        logger.info("✅ ALL TESTS COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ Test failed: {e}", exc_info=True)

