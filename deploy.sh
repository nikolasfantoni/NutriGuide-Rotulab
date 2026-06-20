#!/bin/bash
# Deploy script for manual or automated deployment

set -e  # Exit on error

echo "🚀 Starting deployment process..."

# Navigate to project directory
cd /home/ubuntu/TacoKivy

# Pull latest changes
echo "📥 Pulling latest changes from GitHub..."
git pull origin main

# Stop existing containers
echo "🛑 Stopping Docker containers..."
sudo docker-compose down

# Remove old images (optional - saves disk space)
echo "🧹 Cleaning up old Docker images..."
sudo docker system prune -f

# Build and start containers
echo "🔨 Building and starting Docker containers..."
sudo docker-compose up -d --build

# Show running containers
echo "✅ Deployment complete! Running containers:"
sudo docker ps

# Show logs
echo ""
echo "📋 Recent logs:"
sudo docker-compose logs --tail=20

echo ""
echo "🎉 Deployment finished successfully!"
