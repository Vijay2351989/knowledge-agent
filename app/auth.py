import os
import logging
from fastapi import HTTPException, status, Header

logger = logging.getLogger(__name__)

# Get API key from environment variable or use default for development
API_KEY = os.getenv("API_KEY", "sk_live_51234567890abcdefghijklmnopqrstuvwxyz")


async def verify_api_key(x_api_key: str = Header(None, alias="X-API-Key")) -> str:
    """
    Verify the API key from the request header.

    Args:
        x_api_key: The API key from the X-API-Key header

    Returns:
        The API key if valid

    Raises:
        HTTPException: If the API key is missing or invalid
    """
    if x_api_key is None:
        logger.warning("API request without API key")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing API key. Please provide X-API-Key header."
        )

    if x_api_key != API_KEY:
        logger.warning(f"Invalid API key attempt: {x_api_key[:10]}...")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key"
        )

    return x_api_key

