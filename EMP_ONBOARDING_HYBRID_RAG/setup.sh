#!/bin/bash

# Employee Onboarding RAG - Setup Script
# This script sets up the complete environment for the RAG application

set -e

echo "🚀 Employee Onboarding RAG Setup"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose found${NC}"

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from .env.example...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit .env file and add your OPENAI_API_KEY${NC}"
    echo -e "${YELLOW}⚠️  Then run this script again.${NC}"
    exit 1
fi

# Check if OPENAI_API_KEY is set
if grep -q "your_openai_api_key_here" .env; then
    echo -e "${RED}❌ Please set your OPENAI_API_KEY in .env file${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Environment configuration found${NC}"

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p data/raw
mkdir -p data/processed
mkdir -p uploads
mkdir -p chroma_db
echo -e "${GREEN}✅ Directories created${NC}"

# Start Docker services
echo ""
echo "🐳 Starting Docker services..."
docker-compose up -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to start..."
sleep 10

# Check Neo4j
echo "Checking Neo4j..."
until docker exec neo4j_onboarding cypher-shell -u neo4j -p onboarding123 "RETURN 1" > /dev/null 2>&1; do
    echo "Waiting for Neo4j..."
    sleep 5
done
echo -e "${GREEN}✅ Neo4j is ready${NC}"

# Check ChromaDB
echo "Checking ChromaDB..."
until curl -f http://localhost:8000/api/v1/heartbeat > /dev/null 2>&1; do
    echo "Waiting for ChromaDB..."
    sleep 5
done
echo -e "${GREEN}✅ ChromaDB is ready${NC}"

# Install Python dependencies (if running locally)
echo ""
echo "📦 Installing Python dependencies..."
if command -v python3 &> /dev/null; then
    pip install -r requirements.txt
    echo -e "${GREEN}✅ Python dependencies installed${NC}"
else
    echo -e "${YELLOW}⚠️  Python3 not found. Skipping local installation.${NC}"
    echo -e "${YELLOW}⚠️  You can use the Docker container instead.${NC}"
fi

# Display access information
echo ""
echo "=================================="
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "=================================="
echo ""
echo "📊 Service URLs:"
echo "  - Neo4j Browser:  http://localhost:7474"
echo "  - ChromaDB API:   http://localhost:8000"
echo "  - Streamlit App:  http://localhost:8501 (if using Docker)"
echo ""
echo "🔐 Neo4j Credentials:"
echo "  - Username: neo4j"
echo "  - Password: onboarding123"
echo ""
echo "🚀 To start the Streamlit app locally:"
echo "  streamlit run app.py"
echo ""
echo "🛑 To stop services:"
echo "  docker-compose down"
echo ""
echo "📖 For more information, see README.md"
echo ""
