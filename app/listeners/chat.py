"""
Chat Queue Handler

This handler processes messages from the 'chat' queue.
"""

import json
import logging
import time
from typing import Any
from app.queue_qpid import QueueMessage

logger = logging.getLogger(__name__)


def queue_handler(message: QueueMessage):
    """
    Handle messages from the chat queue.

    Args:
        message: QueueMessage object (wrapper around AMQP message)
                 - message.body: Message body (string - may be JSON-encoded)
                 - message.properties: Message properties (dict)
                 - message.id: Message ID
                 - message.content_type: MIME type of content
    """
    logger.info("=" * 60)
    logger.info("CHAT QUEUE HANDLER")
    logger.info(f"Message ID: {message.id}")
    logger.info(f"Content Type: {message.content_type}")

    # Parse message body based on content type
    body: Any = message.body
    if message.content_type == 'application/json' and isinstance(message.body, str):
        try:
            body = json.loads(message.body)
            logger.info(f"Message Body (parsed JSON): {body}")
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON body: {e}")
            logger.info(f"Message Body (raw): {message.body}")
    else:
        logger.info(f"Message Body: {body}")

    logger.info(f"Message Properties: {message.properties}")
    logger.info("Processing chat queue message...")

    # Add your business logic here
    # For example:
    # - Use the parsed 'body' (dict/list if JSON, string otherwise)
    # - Store in database
    # - Send notifications
    # - Update chat history

    # Example: Check if message body has specific data_id
    # Note: 'body' is now a dict if content_type is application/json
    if isinstance(body, dict) and body.get('data_id') == 'chat 12345':
        raise Exception(f"Unable to process chat")
    if isinstance(body, dict) and body.get('data_id') == 'chat 12346':
        time.sleep(150)

    logger.info("✓ Chat message processed successfully")
    logger.info("=" * 60)

