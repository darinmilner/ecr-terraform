# docker/Dockerfile
# Multi-stage build for FastAPI application using Red Hat UBI 9 with Python 3.13

# ============================================
# Stage 1: Builder - Install dependencies
# ============================================
FROM registry.access.redhat.com/ubi9/python-313:latest AS builder

# Set working directory
WORKDIR /build

# Install system dependencies required for building Python packages
USER root
RUN dnf install -y gcc gcc-c++ make libffi-devel openssl-devel \
    && dnf clean all \
    && rm -rf /var/cache/dnf

# Copy requirements first for better layer caching
COPY app/requirements.txt .

# Create a virtual environment and install dependencies
RUN python3.13 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ============================================
# Stage 2: Runtime - Slim production image
# ============================================
FROM registry.access.redhat.com/ubi9/python-313:latest AS runtime

# Create non-root user for security
RUN groupadd -r fastapi && useradd -r -g fastapi fastapi

# Set working directory
WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder --chown=fastapi:fastapi /opt/venv /opt/venv

# Set PATH to use virtual environment
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app"
ENV PYTHONUNBUFFERED=1

# Copy application code
COPY --chown=fastapi:fastapi app/ .

# Create directory for logs and uploads
RUN mkdir -p /app/logs /app/uploads \
    && chown -R fastapi:fastapi /app

# Switch to non-root user
USER fastapi

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run the application with uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]