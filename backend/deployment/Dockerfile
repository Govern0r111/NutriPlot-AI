# ============================================================
# NutriPlot AI Backend - Dockerfile
# ============================================================
#
# Multi-stage Docker build for production deployment
# Creates optimized container with minimal attack surface
#
# Build: docker build -t nutriplot-api:latest -f deployment/Dockerfile .
# Run:   docker run -p 8000:8000 --env-file .env.production nutriplot-api:latest
#
# ============================================================

# Build stage
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /app

# Install system dependencies for building Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ============================================================
# Runtime stage
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH=/root/.local/bin:$PATH

# Set working directory
WORKDIR /app

# Install runtime system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs && chmod 755 logs

# Create non-root user for security
RUN useradd -m -u 1000 nutriplot && \
    chown -R nutriplot:nutriplot /app

# Switch to non-root user
USER nutriplot

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Run database migrations and start server
CMD ["sh", "-c", "alembic upgrade head && python start.py --env production --workers 4 --no-checks"]

# ============================================================
# Build and Run Instructions:
# ============================================================
#
# Build image:
#   docker build -t nutriplot-api:latest -f deployment/Dockerfile .
#
# Run container:
#   docker run -d \
#     --name nutriplot-api \
#     -p 8000:8000 \
#     --env-file .env.production \
#     nutriplot-api:latest
#
# Run with database link:
#   docker run -d \
#     --name nutriplot-api \
#     -p 8000:8000 \
#     --link nutriplot-db:db \
#     --env-file .env.production \
#     nutriplot-api:latest
#
# View logs:
#   docker logs -f nutriplot-api
#
# Execute commands in container:
#   docker exec -it nutriplot-api python manage.py
#   docker exec -it nutriplot-api alembic current
#
# Stop container:
#   docker stop nutriplot-api
#
# Remove container:
#   docker rm nutriplot-api
#
# ============================================================
# Multi-platform Build:
# ============================================================
#
# Build for multiple architectures (AMD64 and ARM64):
#   docker buildx build \
#     --platform linux/amd64,linux/arm64 \
#     -t nutriplot-api:latest \
#     -f deployment/Dockerfile \
#     --push \
#     .
#
# ============================================================
