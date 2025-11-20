import logging
import os
import uuid
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.routes.chat import router as chat_router
from app.routes.knowledge_update import router as knowledge_update_router
from app.routes.category import router as category_router
from app.routes.popular_question import router as popular_question_router
from app.routes.cache import router as cache_router
from app.routes.queue import router as queue_router
from app.routes.websocket import router as websocket_router
from app.initializers.app_initializer import AppInitializer

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Set specific log levels for different modules
logging.getLogger('app.cache').setLevel(logging.DEBUG)
logging.getLogger('app.config').setLevel(logging.DEBUG)

# Suppress charset-normalizer encoding detection messages
logging.getLogger('charset_normalizer').setLevel(logging.WARNING)

# Suppress verbose Proton (AMQP library) logs
# Set to WARNING to only show warnings and errors, not debug/info messages
logging.getLogger('proton').setLevel(logging.WARNING)
logging.getLogger('proton.reactor').setLevel(logging.WARNING)
logging.getLogger('proton.handlers').setLevel(logging.WARNING)

app = FastAPI(
    title="Knowledge Agent",
    description="Manage your knowledge base with docsets and do Q&A on your documents",
    version="0.1.0",
    servers=[
        {
            "url": "http://localhost:8000",
            "description": "Development server"
        }
    ]
)

# Add OpenAPI security scheme for API Key authentication
def get_openapi_schema():
    """Generate OpenAPI schema with security definitions."""
    from fastapi.openapi.utils import get_openapi

    openapi_schema = get_openapi(
        title="Knowledge Agent",
        version="0.1.0",
        description="Manage your knowledge with docsets and do Q&A with your documents",
        routes=app.routes,
    )

    # Add security scheme definition
    openapi_schema["components"]["securitySchemes"] = {
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "API Key for authentication. Pass your API key in the X-API-Key header."
        }
    }

    # Apply security to all endpoints
    openapi_schema["security"] = [{"ApiKeyAuth": []}]

    return openapi_schema

app.openapi = get_openapi_schema

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the websocket routes
app.include_router(websocket_router)

# Include the chat routes (before static files)
app.include_router(chat_router, prefix="/api")

# Include the knowledge update routes
app.include_router(knowledge_update_router, prefix="/api")

# Include the category routes
app.include_router(category_router, prefix="/api")

# Include the popular questions routes
app.include_router(popular_question_router, prefix="/api")

# Include the cache routes
app.include_router(cache_router, prefix="/api")

# Include the queue routes
app.include_router(queue_router, prefix="/api")

# Configure static files for Angular UI
ui_dist_path = os.path.join(os.path.dirname(__file__), "ui", "dist", "knowledge-agent-ui")

if os.path.exists(ui_dist_path):
    logger.info(f"UI dist path found: {ui_dist_path}")
else:
    logger.warning(f"UI dist path not found: {ui_dist_path}")


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    logger.info("Application starting up...")
    try:
        AppInitializer.initialize()
        logger.info("Application startup completed successfully.")
    except Exception as e:
        logger.error(f"Application startup failed: {e}")
        raise


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler for 404s - serve static files or Angular UI for SPA routing."""
    # Only handle 404 errors, let other HTTP exceptions pass through
    if exc.status_code != 404:
        # Return the error response instead of raising
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    path = request.url.path

    # Check if it's an API route or documentation route
    if path.startswith("/api/") or path.startswith("/docs") or path.startswith("/redoc") or path.startswith("/openapi"):
        logger.info(f"API route not found: {path}")
        return JSONResponse(status_code=404, content={"detail": "Not found"})

    # Try to serve static files (JS, CSS, etc.) from dist folder
    ui_dist_path = os.path.join(os.path.dirname(__file__), "ui", "dist", "knowledge-agent-ui")
    file_path = os.path.join(ui_dist_path, path.lstrip("/"))

    if os.path.isfile(file_path):
        logger.info(f"Serving static file: {path}")
        return FileResponse(file_path)

    # For all other 404s, serve index.html for SPA routing
    logger.info(f"Serving Angular UI for SPA route: {path}")
    ui_index_path = os.path.join(ui_dist_path, "index.html")
    if os.path.exists(ui_index_path):
        return FileResponse(ui_index_path, media_type="text/html")
    else:
        logger.warning(f"Angular UI not found at: {ui_index_path}")
        return JSONResponse(status_code=404, content={"detail": "Not found"})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
