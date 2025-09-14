#!/bin/bash

# Docker setup script for embeddings project
# This script helps you set up the PostgreSQL database using Docker Compose

set -e

echo "🐳 Setting up PostgreSQL database with Docker Compose"
echo "=================================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available. Please install Docker Compose."
    exit 1
fi

# Create necessary directories
echo "📁 Creating local data directories..."
mkdir -p postgres_data
mkdir -p init-scripts

# Set proper permissions for PostgreSQL data directory
echo "🔐 Setting permissions for PostgreSQL data directory..."
chmod 700 postgres_data

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    if [ -f env.docker.example ]; then
        cp env.docker.example .env
        echo "✅ Created .env file from env.docker.example"
        echo "📝 Please edit .env file and add your Hugging Face token:"
        echo "   HF_TOKEN=your_actual_token_here"
    else
        echo "❌ env.docker.example not found. Please create .env file manually."
        exit 1
    fi
fi

# Start the services
echo "🚀 Starting PostgreSQL services..."
if command -v docker-compose &> /dev/null; then
    docker-compose up -d
else
    docker compose up -d
fi

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 10

# Check if PostgreSQL is responding
echo "🔍 Testing PostgreSQL connection..."
if docker exec embeddings_postgres pg_isready -U postgres -d embeddings_db > /dev/null 2>&1; then
    echo "✅ PostgreSQL is ready!"
else
    echo "❌ PostgreSQL is not responding. Check the logs with:"
    echo "   docker-compose logs postgres"
    exit 1
fi

echo ""
echo "🎉 Setup complete!"
echo "=================="
echo ""
echo "📊 Database Information:"
echo "   Host: localhost"
echo "   Port: 5432"
echo "   Database: embeddings_db"
echo "   Username: postgres"
echo "   Password: xxxxxx # change this to your password"
echo ""
echo "🔧 Useful Commands:"
echo "   Start services:    docker-compose up -d"
echo "   Stop services:     docker-compose down"
echo "   View logs:         docker-compose logs"
echo "   Reset database:    docker-compose down -v && docker-compose up -d"
echo ""
echo "📝 Next Steps:"
echo "   1. Edit .env file with your Hugging Face token"
echo "   2. Run: uv run python setup_database.py"
echo "   3. Run: uv run python example_usage.py"
echo ""
