# Troubleshooting Guide

## Docker Build Errors

### Error: "apt-get update" fails with exit code 100

**Problem**: Network issues or Docker DNS problems during image build.

**Solution 1: Use the simplified setup (RECOMMENDED)**
```bash
# Use docker-compose-simple.yml which doesn't build a container
docker-compose -f docker-compose-simple.yml up -d

# Then run Streamlit locally
pip install -r requirements.txt
streamlit run app.py
```

**Solution 2: Fix Docker DNS**
```bash
# Edit Docker daemon config
# On Linux: /etc/docker/daemon.json
# On Mac: Docker Desktop -> Settings -> Docker Engine

{
  "dns": ["8.8.8.8", "8.8.4.4"]
}

# Restart Docker
sudo systemctl restart docker  # Linux
# Or restart Docker Desktop on Mac/Windows
```

**Solution 3: Clean build with no cache**
```bash
# Remove old images
docker-compose down
docker system prune -a

# Build again
docker-compose build --no-cache
docker-compose up -d
```

**Solution 4: Use pre-built Python image without custom build**
Just use the simple docker-compose file and run Streamlit locally (recommended approach).

---

## Common Setup Issues

### Issue 1: "OPENAI_API_KEY not found"

**Solution**:
```bash
# Create .env file
cp .env.example .env

# Edit .env and add your key
nano .env  # or use your preferred editor

# Add this line:
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### Issue 2: Neo4j won't start

**Check logs**:
```bash
docker logs neo4j_onboarding
```

**Common fixes**:
```bash
# 1. Remove old data
docker-compose down -v
docker volume rm employee-onboarding-rag_neo4j_data

# 2. Restart with fresh volumes
docker-compose up -d
```

### Issue 3: ChromaDB connection failed

**Check if running**:
```bash
curl http://localhost:8000/api/v1/heartbeat
```

**Fix**:
```bash
# Check logs
docker logs chromadb_onboarding

# Restart
docker-compose restart chromadb

# Or remove and recreate
docker-compose down
docker volume rm employee-onboarding-rag_chroma_data
docker-compose up -d
```

### Issue 4: Port already in use

**Error**: "Port 7474/7687/8000/8501 is already allocated"

**Find what's using the port**:
```bash
# On Linux/Mac
lsof -i :7474
lsof -i :7687
lsof -i :8000

# On Windows
netstat -ano | findstr :7474
```

**Solutions**:
```bash
# Option 1: Stop the conflicting service
# Kill the process using the port

# Option 2: Change ports in docker-compose.yml
# Edit the ports section:
ports:
  - "17474:7474"  # Use different external port
  - "17687:7687"
```

---

## Installation Issues

### Issue: pip install fails

**For macOS/Linux**:
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

**For Windows**:
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### Issue: Sentence transformers download fails

**Solution**:
```bash
# Pre-download the model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

---

## Runtime Issues

### Issue: "No documents processed" error

**Solution**:
1. Go to **Documents** tab
2. Upload at least one document
3. Click **Process Documents**
4. Wait for processing to complete
5. Green success message should appear

### Issue: Slow responses

**Causes & Solutions**:

1. **Large number of documents**
   - Reduce `top_k` in Settings
   - Use smaller chunk sizes

2. **Network latency to OpenAI**
   - Check internet connection
   - Try again later

3. **Knowledge graph overhead**
   - Disable KG in Settings temporarily
   - Reduce number of entities

4. **First query is slow**
   - Normal - model loading time
   - Subsequent queries faster

### Issue: Out of memory

**For Docker**:
```bash
# Increase Docker memory limit
# Docker Desktop -> Settings -> Resources -> Memory
# Set to at least 4GB
```

**For Python**:
```bash
# Reduce batch sizes in code
# Use smaller embedding models
# Process fewer documents at once
```

---

## Docker Commands Cheat Sheet

### Start services
```bash
# Simple setup (recommended)
docker-compose -f docker-compose-simple.yml up -d

# Full setup
docker-compose up -d

# Start specific service
docker-compose up -d neo4j
```

### Stop services
```bash
docker-compose down

# Stop and remove volumes (deletes data)
docker-compose down -v
```

### View logs
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs neo4j
docker-compose logs chromadb

# Follow logs in real-time
docker-compose logs -f
```

### Restart services
```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart neo4j
```

### Check status
```bash
# List running containers
docker ps

# Check resource usage
docker stats
```

### Clean up
```bash
# Remove stopped containers
docker-compose down

# Remove all unused containers, networks, images
docker system prune

# Remove all (including volumes) - WARNING: deletes data
docker system prune -a --volumes
```

---

## Streamlit Issues

### Issue: Streamlit won't start

**Check Python version**:
```bash
python --version  # Should be 3.9 or higher
```

**Reinstall Streamlit**:
```bash
pip uninstall streamlit
pip install streamlit==1.31.1
```

### Issue: Module not found errors

**Solution**:
```bash
# Make sure you're in the right directory
cd employee-onboarding-rag

# Reinstall all requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: Port 8501 already in use

**Solution**:
```bash
# Run on different port
streamlit run app.py --server.port 8502

# Or kill existing Streamlit
pkill -f streamlit
```

---

## Data Issues

### Issue: Documents not appearing in chat

**Checklist**:
1. ✅ Documents uploaded successfully?
2. ✅ Processing completed (green message)?
3. ✅ Check Document Library tab - shows count > 0?
4. ✅ Try refreshing the page

**Fix**:
```bash
# Reset and try again
# In Settings tab, click "Clear All Data"
# Then re-upload and process documents
```

### Issue: Incorrect answers

**Solutions**:
1. **Improve document quality**
   - Add more relevant documents
   - Ensure documents are text-readable (not scanned images)

2. **Tune parameters** (Settings tab)
   - Increase `top_k` (more documents retrieved)
   - Lower `similarity_threshold` (more results)
   - Adjust `temperature` (0.3-0.7 range)

3. **Enable query expansion**
   - Turn on in Settings
   - Helps find relevant content

---

## Complete Reset

If nothing works, start fresh:

```bash
# 1. Stop everything
docker-compose down -v

# 2. Remove volumes
docker volume rm employee-onboarding-rag_neo4j_data
docker volume rm employee-onboarding-rag_chroma_data

# 3. Clean Python cache
rm -rf __pycache__
rm -rf .streamlit/

# 4. Reinstall Python packages
pip install -r requirements.txt --force-reinstall

# 5. Start fresh
docker-compose -f docker-compose-simple.yml up -d

# 6. Wait for services to start (check logs)
docker-compose logs -f

# 7. Run Streamlit
streamlit run app.py
```

---

## Getting Help

If you're still stuck:

1. **Check Docker logs**:
   ```bash
   docker-compose logs neo4j
   docker-compose logs chromadb
   ```

2. **Check Streamlit terminal output**:
   - Look for error messages in the terminal where you ran `streamlit run app.py`

3. **Verify services are running**:
   ```bash
   docker ps  # Should show neo4j and chromadb containers
   curl http://localhost:8000/api/v1/heartbeat  # ChromaDB
   ```

4. **Test Neo4j connection**:
   - Open http://localhost:7474
   - Login with neo4j / onboarding123
   - Run: `RETURN 1`

5. **Check Python environment**:
   ```bash
   python --version
   pip list | grep -E "(streamlit|langchain|chromadb|neo4j)"
   ```

---

## Quick Start (Recommended Approach)

**Simplest way to get started**:

```bash
# 1. Setup environment
cp .env.example .env
# Edit .env and add OPENAI_API_KEY

# 2. Start databases only
docker-compose -f docker-compose-simple.yml up -d

# 3. Wait 30 seconds for services to start

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Run Streamlit locally
streamlit run app.py

# 6. Open browser to http://localhost:8501

# 7. Upload documents in the Documents tab

# 8. Start chatting!
```

This avoids Docker build issues entirely! 🚀
