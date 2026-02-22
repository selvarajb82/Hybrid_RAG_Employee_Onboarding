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
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose found${NC}"

# Determine docker-compose command
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
else
    DOCKER_COMPOSE="docker compose"
fi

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

# Ask user which setup to use
echo ""
echo -e "${BLUE}Choose setup option:${NC}"
echo "1) Simple setup (databases only, run Streamlit locally) - RECOMMENDED"
echo "2) Full Docker setup (everything in containers)"
read -p "Enter choice [1-2]: " choice

case $choice in
    1)
        COMPOSE_FILE="docker-compose-simple.yml"
        echo -e "${GREEN}Using simple setup...${NC}"
        ;;
    2)
        COMPOSE_FILE="docker-compose.yml"
        echo -e "${GREEN}Using full Docker setup...${NC}"
        ;;
    *)
        echo -e "${RED}Invalid choice. Using simple setup (recommended)${NC}"
        COMPOSE_FILE="docker-compose-simple.yml"
        ;;
esac

# Stop any existing containers
echo ""
echo "🛑 Stopping any existing containers..."
$DOCKER_COMPOSE -f $COMPOSE_FILE down 2>/dev/null || true

# Start Docker services
echo ""
echo "🐳 Starting Docker services..."
$DOCKER_COMPOSE -f $COMPOSE_FILE up -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to start..."
sleep 15

# Check Neo4j
echo "Checking Neo4j..."
MAX_RETRIES=30
RETRY_COUNT=0
until docker exec neo4j_onboarding cypher-shell -u neo4j -p onboarding123 "RETURN 1" > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT+1))
    if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
        echo -e "${RED}❌ Neo4j failed to start after $MAX_RETRIES attempts${NC}"
        echo "Check logs with: docker logs neo4j_onboarding"
        exit 1
    fi
    echo "Waiting for Neo4j... (attempt $RETRY_COUNT/$MAX_RETRIES)"
    sleep 5
done
echo -e "${GREEN}✅ Neo4j is ready${NC}"

# Check ChromaDB
echo "Checking ChromaDB..."
RETRY_COUNT=0
until curl -f http://localhost:8000/api/v1/heartbeat > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT+1))
    if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
        echo -e "${RED}❌ ChromaDB failed to start after $MAX_RETRIES attempts${NC}"
        echo "Check logs with: docker logs chromadb_onboarding"
        exit 1
    fi
    echo "Waiting for ChromaDB... (attempt $RETRY_COUNT/$MAX_RETRIES)"
    sleep 5
done
echo -e "${GREEN}✅ ChromaDB is ready${NC}"

# Install Python dependencies (if running locally)
echo ""
echo "📦 Installing Python dependencies..."
if command -v python3 &> /dev/null; then
    if command -v pip &> /dev/null || command -v pip3 &> /dev/null; then
        PIP_CMD=$(command -v pip3 || command -v pip)
        echo "Installing requirements with $PIP_CMD..."
        $PIP_CMD install -r requirements.txt
        echo -e "${GREEN}✅ Python dependencies installed${NC}"
    else
        echo -e "${YELLOW}⚠️  pip not found. Please install Python dependencies manually.${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Python3 not found. Skipping local installation.${NC}"
    if [ "$COMPOSE_FILE" = "docker-compose-simple.yml" ]; then
        echo -e "${RED}❌ Python is required for simple setup. Please install Python 3.9+ or use full Docker setup.${NC}"
        exit 1
    fi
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

if [ "$COMPOSE_FILE" = "docker-compose-simple.yml" ]; then
    echo "  - Streamlit App:  Run 'streamlit run app.py' then visit http://localhost:8501"
else
    echo "  - Streamlit App:  http://localhost:8501"
fi

echo ""
echo "🔐 Neo4j Credentials:"
echo "  - Username: neo4j"
echo "  - Password: onboarding123"
echo ""

if [ "$COMPOSE_FILE" = "docker-compose-simple.yml" ]; then
    echo -e "${BLUE}🚀 Next steps:${NC}"
    echo "  1. Run: streamlit run app.py"
    echo "  2. Open browser to http://localhost:8501"
    echo ""
fi

echo "🛑 To stop services:"
echo "  $DOCKER_COMPOSE -f $COMPOSE_FILE down"
echo ""
echo "📖 For more information, see QUICKSTART.md"
echo ""
