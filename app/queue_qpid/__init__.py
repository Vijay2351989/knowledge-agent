"""
Queue module for ActiveMQ Artemis integration using AMQP 1.0 protocol (qpid-proton).

This module provides a complete AMQP implementation with:
- Proper transaction support for reliable message retry
- Immediate message redelivery on failure
- Better performance than STOMP
- More reliable acknowledgements
"""

from app.queue_qpid.message import QueueMessage

__all__ = ['QueueMessage']

