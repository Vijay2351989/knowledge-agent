"""
Cache Routes

This module defines the API endpoints for cache operations.
"""

import logging
from typing import Any
from fastapi import APIRouter, HTTPException, status, Depends, Path, Body
from pydantic import BaseModel, Field
from app.auth import verify_api_key
from app.cache.cache_operations import CacheOperations

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/cache",
    tags=["Cache"]
)


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class CachePutRequest(BaseModel):
    """Request model for putting a value into cache."""
    key: str = Field(..., description="Cache key", min_length=1)
    value: Any = Field(..., description="Value to store (any JSON-serializable object)")

    class Config:
        json_schema_extra = {
            "example": {
                "key": "user:123",
                "value": {"name": "John Doe", "email": "john@example.com"}
            }
        }


class CachePutResponse(BaseModel):
    """Response model for cache put operation."""
    success: bool = Field(..., description="Whether the operation was successful")
    cache_name: str = Field(..., description="Name of the cache")
    key: str = Field(..., description="Cache key")
    message: str = Field(..., description="Success or error message")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "cache_name": "default",
                "key": "user:123",
                "message": "Successfully stored value in cache"
            }
        }


class CacheGetResponse(BaseModel):
    """Response model for cache get operation."""
    success: bool = Field(..., description="Whether the operation was successful")
    cache_name: str = Field(..., description="Name of the cache")
    key: str = Field(..., description="Cache key")
    value: Any = Field(None, description="Retrieved value (None if not found)")
    found: bool = Field(..., description="Whether the key was found in cache")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "cache_name": "default",
                "key": "user:123",
                "value": {"name": "John Doe", "email": "john@example.com"},
                "found": True
            }
        }


# ============================================================================
# CACHE ENDPOINTS
# ============================================================================

@router.put("/{cache_name}", response_model=CachePutResponse)
def put_cache_value(
    cache_name: str = Path(..., description="Name of the cache"),
    request: CachePutRequest = Body(...),
    api_key: str = Depends(verify_api_key)
):
    """
    Put a key-value pair into the cache.

    Stores a value in the specified cache with the given key.
    If the cache doesn't exist, it will be created automatically.
    The value can be any JSON-serializable Python object.

    **Path Parameters:**
    - `cache_name` (str): Name of the cache to store the value in

    **Request Body:**
    - `key` (str, required): Cache key (cannot be empty)
    - `value` (any, required): Value to store (any JSON-serializable object)

    **Returns:**
    - `CachePutResponse` with success status and message

    **Errors:**
    - 400: Invalid request (empty key or non-serializable value)
    - 500: Internal server error (cache operation failed)

    **Requires:** X-API-Key header

    **Example Request:**
    ```bash
    curl -X PUT "http://localhost:8000/api/cache/default" \\
      -H "X-API-Key: your-api-key" \\
      -H "Content-Type: application/json" \\
      -d '{
        "key": "user:123",
        "value": {"name": "John Doe", "email": "john@example.com"}
      }'
    ```

    **Example Response:**
    ```json
    {
      "success": true,
      "cache_name": "default",
      "key": "user:123",
      "message": "Successfully stored value in cache"
    }
    ```
    """
    try:
        # Validate key
        if not request.key or not request.key.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cache key cannot be empty"
            )

        # Initialize cache operations
        cache_ops = CacheOperations()

        # Put value in cache
        logger.info(f"Putting key '{request.key}' into cache '{cache_name}'")
        success = cache_ops.put(cache_name, request.key, request.value)

        if success:
            return CachePutResponse(
                success=True,
                cache_name=cache_name,
                key=request.key,
                message="Successfully stored value in cache"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to store value in cache '{cache_name}'"
            )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error putting value into cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/{cache_name}/{key}", response_model=CacheGetResponse)
def get_cache_value(
    cache_name: str = Path(..., description="Name of the cache"),
    key: str = Path(..., description="Cache key to retrieve"),
    api_key: str = Depends(verify_api_key)
):
    """
    Get a value from the cache by key.

    Retrieves a value from the specified cache using the given key.
    Returns the value if found, or indicates that the key was not found.

    **Path Parameters:**
    - `cache_name` (str): Name of the cache to retrieve from
    - `key` (str): Cache key to retrieve

    **Returns:**
    - `CacheGetResponse` with the retrieved value and found status

    **Errors:**
    - 400: Invalid request (empty key)
    - 500: Internal server error (cache operation failed)

    **Requires:** X-API-Key header

    **Example Request:**
    ```bash
    curl -X GET "http://localhost:8000/api/cache/default/user:123" \\
      -H "X-API-Key: your-api-key"
    ```

    **Example Response (found):**
    ```json
    {
      "success": true,
      "cache_name": "default",
      "key": "user:123",
      "value": {"name": "John Doe", "email": "john@example.com"},
      "found": true
    }
    ```

    **Example Response (not found):**
    ```json
    {
      "success": true,
      "cache_name": "default",
      "key": "user:999",
      "value": null,
      "found": false
    }
    ```
    """
    try:
        # Validate key
        if not key or not key.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cache key cannot be empty"
            )

        # Initialize cache operations
        cache_ops = CacheOperations()

        # Get value from cache
        logger.info(f"Getting key '{key}' from cache '{cache_name}'")
        value = cache_ops.get(cache_name, key)

        if value is not None:
            return CacheGetResponse(
                success=True,
                cache_name=cache_name,
                key=key,
                value=value,
                found=True
            )
        else:
            return CacheGetResponse(
                success=True,
                cache_name=cache_name,
                key=key,
                value=None,
                found=False
            )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error getting value from cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

