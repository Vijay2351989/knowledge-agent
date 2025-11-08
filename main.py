import logging
import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.routes.user import router as user_router
from app.initializer import AppInitializer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Knowledge Agent API",
    description="User CRUD API with PostgreSQL database",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the user routes FIRST (before static files)
app.include_router(user_router, prefix="/api")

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
