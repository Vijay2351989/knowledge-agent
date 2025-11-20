"""
Chat Queue Handler

This handler processes messages from the 'chat' queue.
"""

import json
import logging
import time
import asyncio
from typing import Any
from app.queue_qpid import QueueMessage
from app.routes.websocket import send_websocket_notification_async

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
    logger.info("🎯 CUSTOM CHAT QUEUE HANDLER CALLED")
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

    # Extract target client ID from message body if present
    target_client_id = None
    if isinstance(body, dict):
        target_client_id = body.get('client_id')
        if target_client_id:
            logger.info(f"🎯 Target client specified: {target_client_id}")
        else:
            logger.info("📢 Broadcasting to all clients (no client_id specified)")

    # Notify WebSocket clients (targeted or broadcast)
    notification_message = json.dumps({
        'type': 'chat_queue_processed',
        'message_id': message.id,
        'content_type': message.content_type,
        'body': body,
        'timestamp': time.time(),
        'status': 'processed'
    })
    
    send_websocket_notification_async(notification_message, target_client_id)

    logger.info("✓ Chat message processed successfully")
    logger.info("=" * 60)

