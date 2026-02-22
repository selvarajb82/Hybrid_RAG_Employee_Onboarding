# Quick Start Guide

## Installation and Setup

### Prerequisites
- Docker Desktop installed
- Docker Compose installed
- Python 3.9+ (for local development)
- OpenAI API key

### Step 1: Clone and Setup Environment

```bash
# Navigate to project directory
cd employee-onboarding-rag

# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
nano .env  # or use your preferred editor
```

Add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### Step 2: Run Setup Script

```bash
# Make setup script executable
chmod +x setup.sh

# Run setup
./setup.sh
```

This will:
- Create necessary directories
- Start Neo4j and ChromaDB in Docker
- Install Python dependencies
- Verify all services are running

### Step 3: Start the Application

#### Option A: Run with Docker (Recommended)
```bash
# Everything runs in Docker
docker-compose up -d

# Access the app
# Open browser to http://localhost:8501
```

#### Option B: Run Streamlit Locally
```bash
# Start just the databases
docker-compose up -d neo4j chromadb

# Run Streamlit locally
streamlit run app.py

# Access the app
# Open browser to http://localhost:8501
```

## Using the Application

### 1. Upload Documents (First Time Setup)

1. Click on **Documents** in the sidebar
2. Go to **Upload Documents** tab
3. Click **Browse files** and select your onboarding documents
   - Supported formats: PDF, DOCX, TXT
   - You can upload multiple files at once
4. Configure chunking settings (or use defaults):
   - Chunk Size: 1000 (recommended)
   - Chunk Overlap: 200 (recommended)
5. Check **Build Knowledge Graph** (recommended)
6. Click **🚀 Process Documents**
7. Wait for processing to complete (progress bar will show status)

Sample documents are provided in `data/raw/`:
- `benefits_guide.txt`
- `engineering_guide.txt`
- `company_policies.txt`

### 2. Start Chatting

1. Click on **Chat** in the sidebar
2. Type your question in the input box at the bottom
3. Click **Send 🚀** or press Enter
4. View the response with sources
5. Click on **📚 Sources** to see which documents were used

#### Example Questions to Try:

**Benefits:**
- "What are the health insurance options?"
- "How much PTO do I get?"
- "Tell me about the 401k matching"
- "What is the parental leave policy?"

**Engineering:**
- "What tools does the engineering team use?"
- "How do I set up my development environment?"
- "What is the code review process?"
- "What is the on-call rotation schedule?"

**Policies:**
- "What is the remote work policy?"
- "How do I request time off?"
- "What is the dress code?"
- "What are the core working hours?"

**General:**
- "How do I get started on my first day?"
- "Who do I contact for IT support?"
- "What is the company's anti-harassment policy?"

### 3. View Analytics

1. Click on **Analytics** in the sidebar
2. View conversation statistics:
   - Total messages
   - Questions asked
   - Average response time
   - Documents indexed
3. See visual charts:
   - Conversation timeline
   - Response time distribution
   - Knowledge graph statistics

### 4. Manage Settings

1. Click on **Settings** in the sidebar
2. Configure RAG parameters:
   - Enable/disable query expansion
   - Enable/disable knowledge graph
   - Adjust number of retrieved documents
   - Tune LLM temperature
   - Set similarity threshold
3. Use system actions:
   - Reinitialize system
   - Clear all data

## Advanced Features

### Query Expansion
When enabled, the system automatically generates alternative phrasings of your question to improve retrieval accuracy.

Example:
- Original: "What are the benefits?"
- Expanded: 
  - "What employee benefits are offered?"
  - "Tell me about the benefits package"
  - "What perks and benefits do employees receive?"

### Hybrid Search
Combines two retrieval methods:
- **Vector similarity**: Semantic meaning of your question
- **Keyword matching**: Exact term matching

This ensures both conceptually related and keyword-specific content is retrieved.

### Knowledge Graph Integration
The system builds a knowledge graph of entities and relationships:
- **Entities**: People, tools, policies, benefits, teams
- **Relationships**: "manages", "reports to", "uses", "requires", etc.

Benefits:
- Answers questions about relationships ("Who manages the engineering team?")
- Discovers connections between concepts
- Provides context-aware responses

### Source Attribution
Every answer includes:
- Source documents used
- Document categories
- File paths (for reference)

Click on "📚 Sources" below any answer to see details.

## Accessing Neo4j Browser

View and explore the knowledge graph directly:

1. Open browser to http://localhost:7474
2. Login with:
   - Username: `neo4j`
   - Password: `onboarding123`
3. Try these Cypher queries:

```cypher
// View all entity types
MATCH (n)
RETURN labels(n) as type, count(*) as count

// View all relationships
MATCH ()-[r]->()
RETURN type(r) as relationship_type, count(*) as count

// Find entities related to a specific term
MATCH (n)
WHERE toLower(n.name) CONTAINS 'engineering'
RETURN n

// View subgraph around an entity
MATCH path = (n)-[*1..2]-(m)
WHERE toLower(n.name) CONTAINS 'slack'
RETURN path
LIMIT 25
```

## Accessing ChromaDB

View vector database directly (API):

```bash
# Get collection info
curl http://localhost:8000/api/v1/collections

# Get collection count
curl http://localhost:8000/api/v1/collections/onboarding_docs/count
```

## Troubleshooting

### Services Won't Start

```bash
# Check Docker status
docker ps

# View logs
docker-compose logs neo4j
docker-compose logs chromadb

# Restart services
docker-compose restart
```

### "No documents processed" Error

1. Make sure you've uploaded documents in the **Documents** tab
2. Wait for processing to complete (check progress bar)
3. Refresh the page

### Slow Response Times

1. Check if services are running: `docker ps`
2. Reduce number of retrieved documents in Settings
3. Disable knowledge graph temporarily
4. Check your internet connection (for OpenAI API)

### Connection Errors

**Neo4j Connection Failed:**
```bash
# Check Neo4j is running
docker exec neo4j_onboarding cypher-shell -u neo4j -p onboarding123 "RETURN 1"

# Restart Neo4j
docker-compose restart neo4j
```

**ChromaDB Connection Failed:**
```bash
# Check ChromaDB is running
curl http://localhost:8000/api/v1/heartbeat

# Restart ChromaDB
docker-compose restart chromadb
```

### Clear All Data and Start Fresh

```bash
# Stop services
docker-compose down -v

# Remove volumes (this deletes all data)
docker volume rm employee-onboarding-rag_neo4j_data
docker volume rm employee-onboarding-rag_chroma_data

# Start fresh
./setup.sh
```

## Maintenance

### Update Dependencies

```bash
# Update Python packages
pip install -r requirements.txt --upgrade

# Update Docker images
docker-compose pull
docker-compose up -d
```

### Backup Data

```bash
# Backup Neo4j
docker exec neo4j_onboarding neo4j-admin dump --database=neo4j --to=/backups/backup.dump

# Backup ChromaDB
cp -r chroma_db chroma_db_backup_$(date +%Y%m%d)
```

### Monitor Resource Usage

```bash
# View resource usage
docker stats

# View logs in real-time
docker-compose logs -f streamlit_app
```

## Performance Tips

1. **Start with fewer documents** for testing
2. **Use smaller chunk sizes** (500-1000) for faster processing
3. **Disable knowledge graph** if not needed for your use case
4. **Adjust top_k** (number of retrieved documents) based on response quality
5. **Lower temperature** (0.3-0.5) for more factual responses
6. **Higher temperature** (0.7-0.9) for more creative responses

## Security Best Practices

1. **Never commit .env file** to version control
2. **Change Neo4j password** in production
3. **Use environment-specific API keys**
4. **Enable authentication** for production deployments
5. **Regularly update dependencies** for security patches
6. **Limit network access** to databases in production
7. **Use HTTPS** for production deployments

## Getting Help

- Check the [README.md](README.md) for architecture details
- Review code comments in source files
- Check Docker logs: `docker-compose logs`
- Open an issue on the project repository

## Next Steps

1. **Customize the UI**: Edit `app.py` to match your brand
2. **Add more documents**: Upload company-specific content
3. **Tune the prompts**: Edit system prompts in `rag_pipeline.py`
4. **Extend entity extraction**: Add custom patterns in `knowledge_graph.py`
5. **Add authentication**: Implement user login and access control
6. **Deploy to production**: Use cloud services (AWS, GCP, Azure)
7. **Monitor usage**: Add analytics and logging
8. **Gather feedback**: Track questions and improve responses

Enjoy your Employee Onboarding RAG Application! 🚀
