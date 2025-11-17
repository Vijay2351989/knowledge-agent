"""
Queue Message Listeners

This package contains message handlers for different queues.

Each queue can have its own handler file named after the queue key.
For example:
- app/listeners/default.py - handler for 'default' queue
- app/listeners/chat.py - handler for 'chat' queue

Each handler file should define a `queue_handler(message: QueueMessage)` function.

Example handler file (app/listeners/default.py):
    from app.queue_qpid import QueueMessage

    def queue_handler(message: QueueMessage):
        '''Handle messages from the default queue.'''
        print(f"Received message: {message.body}")
        print(f"Message ID: {message.id}")
        print(f"Properties: {message.properties}")
        # Process the message...
"""

