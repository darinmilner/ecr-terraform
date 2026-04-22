#!/bin/bash
# docker/start.sh - Quick start script for local development

set -e

echo "🚀 Starting Resume Matcher local environment..."
echo "📦 MongoDB 8.0 | 🐍 Python 3.13 (UBI 9) | ⚡ FastAPI"

# Check if .env file exists
if [ ! -f ../.env ]; then
    echo "📝 Creating .env file from template..."
    cp ../.env.example ../.env 2>/dev/null || echo "⚠️  Please create .env file manually"
fi

# Build and start containers
docker-compose up -d --build

echo ""
echo "✅ Services started:"
echo "  🐍 FastAPI:      http://localhost:8000"
echo "  📚 API Docs:     http://localhost:8000/docs"
echo "  🍃 MongoDB:      mongodb://localhost:27017"
echo "  🖥️  Mongo Express: http://localhost:8081 (admin/admin123)"
echo ""
echo "📋 View logs: docker-compose logs -f"
echo "🛑 Stop: docker-compose down"
echo "🗑️  Stop + remove volumes: docker-compose down -v"