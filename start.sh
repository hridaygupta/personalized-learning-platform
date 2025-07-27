#!/bin/bash

# Personalized Learning Platform Startup Script
# This script helps you get the platform up and running quickly

set -e

echo "🚀 Starting Personalized Learning Platform..."
echo "=============================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created. Please edit it with your configuration."
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p data/skills_taxonomy
mkdir -p data/learning_resources
mkdir -p data/project_templates
mkdir -p data/assessment_questions
mkdir -p ml_models/skill_embeddings
mkdir -p ml_models/recommendation_models
mkdir -p ml_models/path_optimization
mkdir -p logs

# Build and start services
echo "🔨 Building and starting services..."
docker-compose build

echo "🚀 Starting all services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🏥 Checking service health..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is healthy"
else
    echo "❌ Backend API is not responding"
fi

if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is healthy"
else
    echo "❌ Frontend is not responding"
fi

# Initialize database (if needed)
echo "🗄️ Initializing database..."
docker-compose exec -T backend python -c "
from app.core.database import init_db
init_db()
print('Database initialized successfully')
" || echo "⚠️ Database initialization failed or already initialized"

echo ""
echo "🎉 Personalized Learning Platform is ready!"
echo "=============================================="
echo ""
echo "🌐 Access the platform:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo "   Grafana Dashboard: http://localhost:3001 (admin/admin)"
echo "   Prometheus: http://localhost:9090"
echo "   Flower (Celery): http://localhost:5555"
echo ""
echo "📚 Next steps:"
echo "   1. Open http://localhost:3000 in your browser"
echo "   2. Register a new account"
echo "   3. Complete the skill assessment"
echo "   4. Start your personalized learning journey!"
echo ""
echo "🔧 Useful commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart services: docker-compose restart"
echo "   Update services: docker-compose pull && docker-compose up -d"
echo ""
echo "📖 For more information, see the README.md file"
echo "" 