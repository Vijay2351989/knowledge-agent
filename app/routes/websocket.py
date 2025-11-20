
"""
WebSocket Routes

This module defines WebSocket endpoints for real-time communication.
"""

import json
import logging
import os
import time
import uuid
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.cache.cache_operations import CacheOperations

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ws",
    tags=["WebSocket"]
)

connected_clients = {}  # Change from set to dict: {client_id: websocket}
max_connections = int(os.getenv('MAX_CONNECTIONS', 2))


@router.websocket("/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    logger.info(f"WebSocket connection attempt for client: {client_id}")
    logger.info(f"Connected clients before: {list(connected_clients.keys())}")
    if len(connected_clients.keys()) == max_connections:
        logger.info("Too many clients connected, rejecting new connection")
        return
    await websocket.accept()
    new_client_id = client_id + "_" + str(time.time())
    connected_clients[new_client_id] = websocket
    logger.info(f"WebSocket connection established for client: {new_client_id}")
    
    try:
        while True:
            data = await websocket.receive_json()
            logger.info(f"Received data for client {new_client_id}: {data}")       
    except WebSocketDisconnect:
        if new_client_id in connected_clients:
            del connected_clients[new_client_id]
        logger.info(f"WebSocket disconnected for client: {client_id}")
    except Exception as e:
        logger.error(f"WebSocket error for client {client_id}: {e}")
        if new_client_id in connected_clients:
            del connected_clients[new_client_id]

async def notify_clients(message: str, target_client_id: str = None):
    """
    Notify WebSocket clients - either specific client or all clients
    
    Args:
        message: Message to send
        target_client_id: If provided, send only to this client. If None, send to all clients.
    """
    disconnected_clients = []
    
    if target_client_id:
        # Send to specific client
        for client_id, websocket in connected_clients.items():
            if client_id.startswith(target_client_id) in connected_clients:
                try:
                    await connected_clients[client_id].send_text(message)
                    logger.info(f"✓ Message sent to specific client: {client_id}")
                except Exception as e:
                    logger.error(f"Failed to send message to client {client_id}: {e}")
                    disconnected_clients.append(client_id)
            else:
                logger.warning(f"Target client {client_id} not found in connected clients")
    else:
        # Send to all clients
        logger.info(f"Broadcasting message to {len(connected_clients)} connected clients")
        for client_id, websocket in connected_clients.items():
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Failed to send message to client {client_id}: {e}")
                disconnected_clients.append(client_id)
    
    # Clean up disconnected clients
    for client_id in disconnected_clients:
        if client_id in connected_clients:
            del connected_clients[client_id]
            logger.info(f"Removed disconnected client: {client_id}")


def send_websocket_notification_async(notification_message: str, target_client_id: str = None):
    """
    Send WebSocket notification asynchronously from a synchronous context.
    
    Args:
        notification_message: JSON string message to send to WebSocket clients
        target_client_id: If provided, send only to this client. If None, send to all clients.
    """
    try:
        # Run the async notify_clients function in a new event loop
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If there's already a running loop, schedule the task
                asyncio.create_task(notify_clients(notification_message, target_client_id))
            else:
                # If no loop is running, run it directly
                loop.run_until_complete(notify_clients(notification_message, target_client_id))
        except RuntimeError:
            # No event loop exists, create a new one
            asyncio.run(notify_clients(notification_message, target_client_id))
            
        if target_client_id:
            logger.info(f"✓ WebSocket notification sent to client: {target_client_id}")
        else:
            logger.info("✓ WebSocket notification broadcast to all clients")
        
    except Exception as e:
        logger.error(f"Failed to notify WebSocket clients: {e}")



