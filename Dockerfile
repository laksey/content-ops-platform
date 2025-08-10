# Dockerfile для Content Ops Platform
# Оптимизированный для development и production

FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    postgresql-client \
    redis-tools \
    && rm -rf /var/lib/apt/lists/*

# Create user for security
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set work directory
WORKDIR /app

# Copy requirements first (for better layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-warn-script-location -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/logs /app/uploads && \
    chown -R appuser:appuser /app

# Copy and set permissions for entrypoint scripts
COPY ./compose/local/fastapi/entrypoint /entrypoint
COPY ./compose/local/fastapi/start /start
COPY ./compose/local/fastapi/start-admin /start-admin
COPY ./compose/local/fastapi/start-celeryworker /start-celeryworker
COPY ./compose/local/fastapi/start-celerybeat /start-celerybeat
COPY ./compose/local/fastapi/start-flower /start-flower

# Make scripts executable
RUN chmod +x /entrypoint /start /start-admin /start-celeryworker /start-celerybeat /start-flower

# Switch to non-root user
USER appuser

# Set entrypoint
ENTRYPOINT ["/entrypoint"]

# Default command
CMD ["/start"]