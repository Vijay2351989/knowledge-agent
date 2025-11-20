# Stage 1: Build Angular app
FROM node:18-alpine AS angular-builder

WORKDIR /app/ui

# Copy Angular project files
COPY ui/package*.json ./
COPY ui/angular.json ./
COPY ui/tsconfig*.json ./

# Install dependencies first (cached layer)
RUN npm install --ignore-scripts

# Copy source files (this will bust cache when UI changes)
COPY ui/src ./src

# Clean any existing dist folder and build
RUN rm -rf dist && npm run build

# Stage 2: Build Python dependencies
FROM python:3.12-slim AS python-builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    cmake \
    swig \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies with WebSocket support
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Ensure WebSocket support is installed
RUN pip install --user --no-cache-dir "uvicorn[standard]" websockets

# Stage 3: Final runtime image
FROM python:3.12-slim

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    libssl3 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependencies from builder
COPY --from=python-builder /root/.local /root/.local

# Copy Angular build from angular-builder
COPY --from=angular-builder /app/ui/dist ./ui/dist

# Copy application code
COPY . .

# Set environment variables
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/docs', timeout=5)" || exit 1

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

