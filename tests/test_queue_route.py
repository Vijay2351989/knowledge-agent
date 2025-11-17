"""
Test script for queue route API endpoint.

This script tests the /api/queue/{queue_name}/messages endpoint.
"""

import requests
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API configuration
BASE_URL = "http://localhost:8000"
API_KEY = "test-api-key-12345"  # Replace with actual API key

def test_send_message():
    """Test sending a message to a queue via API."""
    
    # Test 1: Send a simple string message
    logger.info("=" * 60)
    logger.info("Test 1: Send simple string message")
    logger.info("=" * 60)
    
    url = f"{BASE_URL}/api/queue/default/messages"
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "message": "Hello from API test!"
    }
    
    response = requests.post(url, headers=headers, json=payload)
    logger.info(f"Status Code: {response.status_code}")
    logger.info(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Test 2: Send a JSON message with headers
    logger.info("\n" + "=" * 60)
    logger.info("Test 2: Send JSON message with headers")
    logger.info("=" * 60)
    
    payload = {
        "message": {
            "task": "process_data",
            "data_id": "12345",
            "priority": "high"
        },
        "headers": {
            "source": "api_test",
            "timestamp": "2025-11-16T10:00:00Z"
        }
    }
    
    response = requests.post(url, headers=headers, json=payload)
    logger.info(f"Status Code: {response.status_code}")
    logger.info(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Test 3: Try to send to non-existent queue
    logger.info("\n" + "=" * 60)
    logger.info("Test 3: Send to non-existent queue (should fail)")
    logger.info("=" * 60)
    
    url = f"{BASE_URL}/api/queue/nonexistent/messages"
    payload = {
        "message": "This should fail"
    }
    
    response = requests.post(url, headers=headers, json=payload)
    logger.info(f"Status Code: {response.status_code}")
    logger.info(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Test 4: Send without API key (should fail)
    logger.info("\n" + "=" * 60)
    logger.info("Test 4: Send without API key (should fail)")
    logger.info("=" * 60)
    
    url = f"{BASE_URL}/api/queue/default/messages"
    headers_no_key = {
        "Content-Type": "application/json"
    }
    payload = {
        "message": "This should fail - no API key"
    }
    
    response = requests.post(url, headers=headers_no_key, json=payload)
    logger.info(f"Status Code: {response.status_code}")
    logger.info(f"Response: {json.dumps(response.json(), indent=2)}")


if __name__ == "__main__":
    try:
        test_send_message()
        logger.info("\n" + "=" * 60)
        logger.info("✓ All tests completed")
        logger.info("=" * 60)
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)

