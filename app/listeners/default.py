"""
Default Queue Handler

This handler processes messages from the 'default' queue.
"""

import json
import logging
from typing import Any
from app.queue_qpid import QueueMessage

logger = logging.getLogger(__name__)


def queue_handler(message: QueueMessage):
    """
    Handle messages from the default queue.

    Args:
        message: QueueMessage object (wrapper around AMQP message)
                 - message.body: Message body (string - may be JSON-encoded)
                 - message.properties: Message properties (dict)
                 - message.annotations: Message annotations (dict)
                 - message.id: Message ID
                 - message.content_type: MIME type of content
                 - message.correlation_id: Correlation ID
                 - message.reply_to: Reply-to address
                 - message.subject: Message subject
    """
    logger.info("=" * 60)
    logger.info("DEFAULT QUEUE HANDLER")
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
    logger.info("Processing default queue message...")

    # Add your business logic here
    # For example:
    # - Use the parsed 'body' (dict/list if JSON, string otherwise)
    # - Call external APIs
    # - Update database
    # - Trigger other tasks

    logger.info("✓ Default queue message processed successfully")
    logger.info("=" * 60)

