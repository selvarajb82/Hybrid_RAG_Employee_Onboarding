# 🚀 Employee Onboarding Assistant

> **A production-grade RAG (Retrieval-Augmented Generation) application** that helps new employees get instant, accurate answers about company policies, benefits, tools, and procedures — powered by OpenAI GPT-4o-mini, ChromaDB, Neo4j Knowledge Graph, and Streamlit.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-red?logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-0.1.7-green)
![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5.0-orange)
![Neo4j](https://img.shields.io/badge/Neo4j-5.15-blue?logo=neo4j)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-black?logo=openai)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Supported Document Formats](#supported-document-formats)
- [Multilingual Support](#multilingual-support)
- [Knowledge Graph](#knowledge-graph)
- [Pages and Features](#pages-and-features)
- [Sample Documents](#sample-documents)
- [Troubleshooting](#troubleshooting)
- [API Reference](#api-reference)

---

## 🎯 Overview

The **Employee Onboarding Assistant** is an intelligent Q&A system designed to streamline the onboarding experience for new employees. Instead of manually reading through hundreds of pages of HR documents, employees can simply ask questions in natural language — and in their preferred language — and receive accurate, sourced answers instantly.

### What It Solves

| Problem | Solution |
|---------|----------|
| New employees overwhelmed with documentation | Instant Q&A with cited sources |
| HR teams answering repetitive questions | Automated answers available 24/7 |
| Documents in English only | Multilingual responses in 9 languages |
| Disconnected information across files | Knowledge Graph links related entities |
| No visibility into answer sources | Full source attribution with document references |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit UI (app.py)                     │
│         Chat │ Documents │ Analytics │ Settings             │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                   RAG Pipeline                               │
│  Query Expansion → Retrieval → Reranking → LLM Generation   │
└──────────┬───────────────────────────────┬──────────────────┘
           │                               │
┌──────────▼──────────┐       ┌────────────▼────────────────┐
│   Vector Store      │       │    Knowledge Graph          │
│   ChromaDB          │       │    Neo4j                    │
│                     │       │                             │
│  • Semantic search  │       │  • Entity extraction (LLM)  │
│  • all-MiniLM-L6-v2 │       │  • REPORTS_TO relationships │
│  • 790+ chunks      │       │  • MANAGES relationships    │
│  • Persistent       │       │  • HAS_ROLE relationships   │
└──────────┬──────────┘       └────────────┬────────────────┘
           │                               │
┌──────────▼───────────────────────────────▼────────────────┐
│              Document Processor                            │
│    PDF │ DOCX │ TXT → Chunks → Embeddings → Storage        │
└────────────────────────────────────────────────────────────┘
```

### RAG Pipeline Flow

```
User Query
    │
    ▼
[1] Query Expansion (LLM generates 3 variations)
    │
    ▼
[2] Parallel Retrieval
    ├── ChromaDB Vector Search (semantic similarity)
    └── Neo4j Knowledge Graph (entity relationships)
    │
    ▼
[3] Result Merging & Deduplication
    │
    ▼
[4] LLM Answer Generation (GPT-4o-mini)
    │
    ▼
[5] Language Translation (if non-English selected)
    │
    ▼
Response with Sources + KG Insights
```

---

## ✨ Features

### Core RAG Features
- ✅ **Semantic Search** — Vector similarity search using sentence transformers
- ✅ **Query Expansion** — Automatically generates multiple query variations for better retrieval
- ✅ **Knowledge Graph Integration** — Neo4j graph for entity and relationship queries
- ✅ **LLM-based Entity Extraction** — GPT-4o-mini extracts entities and relationships from documents
- ✅ **Source Attribution** — Every answer shows which documents were used
- ✅ **Chat History** — Maintains conversation context for follow-up questions

### Multilingual Support
- ✅ **9 Languages** — English, Spanish, Portuguese (Brazil), French, German, Japanese, Chinese, Hindi, Arabic
- ✅ **No extra API cost** — Uses GPT-4o-mini's native multilingual capability
- ✅ **Language badge** — Each response shows which language it was answered in
- ✅ **Persistent preference** — Language selection remembered across questions

### Document Management
- ✅ **Multi-format support** — PDF, DOCX, TXT
- ✅ **Incremental uploads** — Add new documents without re-uploading existing ones
- ✅ **Configurable chunking** — Adjustable chunk size and overlap
- ✅ **Document library** — View all processed documents with stats

### Analytics Dashboard
- ✅ **Chat analytics** — Response times, query patterns
- ✅ **Entity distribution** — Pie chart of extracted entity types
- ✅ **Relationship Explorer** — Search and visualize entity connections
- ✅ **Graph Visualization** — Visual subgraph around any entity

### UI/UX
- ✅ **Dark-themed** professional interface
- ✅ **Responsive layout** with sidebar navigation
- ✅ **Export chat history** as JSON
- ✅ **Example questions** always visible at bottom of chat
- ✅ **Knowledge Graph Insights** panel on every response

---

## 🛠️ Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **UI** | Streamlit | 1.31.1 | Web interface |
| **LLM** | OpenAI GPT-4o-mini | Latest | Answer generation + entity extraction |
| **Orchestration** | LangChain | 0.1.7 | RAG pipeline management |
| **Vector DB** | ChromaDB | 0.5.0 | Semantic document storage |
| **Graph DB** | Neo4j | 5.15.0 | Knowledge graph storage |
| **Embeddings** | all-MiniLM-L6-v2 | 2.3.1 | Text vectorization |
| **Visualization** | Plotly | 5.18.0 | Charts and analytics |
| **Infrastructure** | Docker + Docker Compose | Latest | Service orchestration |

---

## 📁 Project Structure

```
employee-onboarding-rag/
│
├── app.py                    # Main Streamlit application (UI + routing)
├── rag_pipeline.py           # Core RAG logic (query, retrieval, generation)
├── knowledge_graph.py        # LLM-based entity extraction + Neo4j operations
├── vector_store.py           # ChromaDB vector store operations
├── document_processor.py     # PDF/DOCX/TXT parsing and chunking
│
├── data/
│   └── raw/                  # Sample onboarding documents
│       ├── benefits_overview.txt
│       ├── company_handbook.txt
│       ├── engineering_guide.txt
│       ├── it_setup_guide.txt
│       ├── team_directory.txt
│       ├── remote_work_policy.docx    ← Word document sample
│       └── employee_benefits_guide.pdf ← PDF sample
│
├── docker-compose.yml        # Full stack (Neo4j + ChromaDB + Streamlit)
├── docker-compose-simple.yml # Databases only
├── Dockerfile                # Streamlit app container
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (create from .env.example)
│
├── clear_neo4j.py            # Utility: clear Neo4j database
├── test_neo4j_basic.py       # Test: Neo4j connectivity
├── test_workflow.py          # Test: full document processing workflow
│
└── README.md                 # This file
```

---

## 📦 Prerequisites

Before you begin, ensure you have:

| Requirement | Version | Check |
|-------------|---------|-------|
| Python | 3.10+ | `python --version` |
| Docker Desktop | Latest | `docker --version` |
| Docker Compose | Latest | `docker compose version` |
| OpenAI API Key | Active key | [platform.openai.com](https://platform.openai.com) |
| Node.js (optional) | 16+ | Only for creating sample DOCX files |

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-org/employee-onboarding-rag.git
cd employee-onboarding-rag
```

### Step 2: Set Up Environment Variables

```bash
# Copy the example env file
cp .env.example .env

# Edit with your actual values
nano .env   # or use any text editor
```

Update these required values:
```env
OPENAI_API_KEY=sk-your-actual-openai-key-here
NEO4J_PASSWORD=onboarding123
```

### Step 3: Start Infrastructure (Docker)

```bash
# Start Neo4j and ChromaDB only
docker compose -f docker-compose-simple.yml up -d

# Verify both are running
docker compose ps
```

Wait for both services to be healthy (about 30 seconds):
```
neo4j_onboarding      ✅ healthy
chromadb_onboarding   ✅ healthy
```

### Step 4: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

Open your browser at: **http://localhost:8501**

---

## ⚙️ Configuration

### Environment Variables

```env
# ── Required ──────────────────────────────────────────────
OPENAI_API_KEY=sk-your-key-here          # OpenAI API key

# ── Neo4j (Knowledge Graph) ───────────────────────────────
NEO4J_URI=bolt://localhost:7687           # Neo4j connection URI
NEO4J_USER=neo4j                          # Neo4j username
NEO4J_PASSWORD=onboarding123              # Neo4j password

# ── ChromaDB (Vector Store) ───────────────────────────────
CHROMA_HOST=localhost                     # ChromaDB host
CHROMA_PORT=8000                          # ChromaDB port
CHROMA_PERSIST_DIR=./chroma_db            # Local persistence dir

# ── Model Configuration ───────────────────────────────────
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=gpt-4o-mini                     # OpenAI model
LLM_TEMPERATURE=0.7                       # Response creativity (0-1)
MAX_TOKENS=2000                           # Max response length

# ── RAG Settings ──────────────────────────────────────────
ENABLE_QUERY_EXPANSION=true               # Multi-query retrieval
ENABLE_KNOWLEDGE_GRAPH=true              # Neo4j KG integration
TOP_K_RESULTS=5                           # Documents to retrieve
SIMILARITY_THRESHOLD=0.7                  # Min similarity score

# ── Document Processing ───────────────────────────────────
CHUNK_SIZE=1000                           # Characters per chunk
CHUNK_OVERLAP=200                         # Overlap between chunks
MAX_UPLOAD_SIZE=200                       # Max file size (MB)
```

---

## ▶️ Running the Application

### Option 1: Local Development (Recommended)

```bash
# Start databases
docker compose -f docker-compose-simple.yml up -d

# Run Streamlit
streamlit run app.py
```

### Option 2: Full Docker Stack

```bash
# Build and start everything including Streamlit
docker compose up --build

# Access at http://localhost:8501
```

### Option 3: Docker databases + Local Streamlit

```bash
# Start only Neo4j and ChromaDB
docker compose -f docker-compose-simple.yml up -d

# Run Streamlit locally for faster development
streamlit run app.py
```

---

## 📄 Supported Document Formats

| Format | Extension | Library Used | Notes |
|--------|-----------|-------------|-------|
| Plain Text | `.txt` | Built-in Python | Best performance |
| PDF | `.pdf` | pypdf + pdfplumber | Tables extracted |
| Word Document | `.docx` | python-docx | Headings preserved |

### Document Processing Pipeline

```
Raw File (PDF/DOCX/TXT)
        ↓
   Text Extraction
        ↓
   Text Chunking (1000 chars, 200 overlap)
        ↓
   Embedding Generation (all-MiniLM-L6-v2)
        ↓
   ┌────────────────────────────┐
   │  ChromaDB Vector Store     │  ← Semantic search
   └────────────────────────────┘
        ↓ (if Knowledge Graph enabled)
   LLM Entity Extraction (GPT-4o-mini)
        ↓
   ┌────────────────────────────┐
   │  Neo4j Knowledge Graph     │  ← Relationship queries
   └────────────────────────────┘
```

### Uploading Documents

1. Go to **Documents** tab → **Upload Documents**
2. Select one or more files (PDF, DOCX, or TXT)
3. Configure chunk size and overlap if needed
4. Check **"Build Knowledge Graph"** for entity extraction
5. Click **"🚀 Process Documents"**

> **Note:** ChromaDB is persistent. Existing documents stay in the database when you upload new ones. You do NOT need to re-upload previously processed files.

---

## 🌍 Multilingual Support

The application supports responses in **9 languages** with zero additional API cost.

### Supported Languages

| Flag | Language | Code |
|------|----------|------|
| 🇺🇸 | English (default) | en |
| 🇪🇸 | Spanish | es |
| 🇧🇷 | Portuguese (Brazil) | pt-BR |
| 🇫🇷 | French | fr |
| 🇩🇪 | German | de |
| 🇯🇵 | Japanese | ja |
| 🇨🇳 | Chinese (Simplified) | zh |
| 🇮🇳 | Hindi | hi |
| 🇸🇦 | Arabic | ar |

### How It Works

Source documents can be in **any language** (typically English). The LLM translates responses on the fly:

```
Employee asks: "What are the health benefits?" (in English)
Language selected: Portuguese (Brazil)

→ LLM retrieves English documents
→ Generates answer in Brazilian Portuguese
→ Displays with 🇧🇷 Portuguese (Brazil) badge
```

### How to Use

1. Open the **Sidebar**
2. Scroll to **🌍 Response Language**
3. Select your preferred language from the dropdown
4. Ask any question — answers will come in that language
5. A banner at the top of chat confirms the active language

---

## 🕸️ Knowledge Graph

The Knowledge Graph uses **GPT-4o-mini** (not regex) to extract structured information from documents.

### Entity Types Extracted

| Type | Examples |
|------|---------|
| **Person** | David Martinez, Sarah Chen, James Wilson |
| **Role** | CEO, IT Manager, Senior Engineer |
| **Team** | Engineering Team, DevOps Team, IT Support Team |
| **Tool** | Slack, GitHub, Jira, Confluence, Zoom |
| **Technology** | Python, React, Node.js, AWS, Kubernetes |
| **Benefit** | Health Insurance, 401k, PTO |
| **Location** | San Francisco Office, New York Office |

### Relationship Types

| Relationship | Example |
|-------------|---------|
| `REPORTS_TO` | Jennifer Lee → REPORTS_TO → David Martinez |
| `MANAGES` | Robert Chen → MANAGES → Engineering Team |
| `HAS_ROLE` | David Martinez → HAS_ROLE → CEO |
| `USES` | Engineering Team → USES → GitHub |
| `WORKS_IN` | James Wilson → WORKS_IN → San Francisco Office |

### Querying the Knowledge Graph

Access via **Analytics** → **Relationship Explorer**:

```
Search: "David Martinez"
→ Found: David Martinez (Person)
   - HAS_ROLE → CEO
   - REPORTS_TO → Board of Directors

Search: "Engineering Team"
→ Found: Engineering Team (Team)
   - MANAGED_BY → Robert Chen
   - USES → GitHub
   - USES → Jira
```

### Viewing in Neo4j Browser

```
URL: http://localhost:7474
Username: neo4j
Password: onboarding123

# View all nodes and relationships
MATCH (n)-[r]->(m) RETURN n,r,m LIMIT 100

# Find all people
MATCH (p:Person) RETURN p

# Find who reports to the CEO
MATCH (p:Person)-[:REPORTS_TO]->(ceo {name: "David Martinez"}) RETURN p
```

---

## 📱 Pages and Features

### 💬 Chat Page

The main interface for asking questions.

| Feature | Description |
|---------|-------------|
| **Chat input** | Type any onboarding question |
| **Source attribution** | Expandable panel shows which documents answered the query |
| **KG Insights** | Expandable panel shows related entities from Neo4j |
| **Query expansion** | Shows alternative queries used for retrieval |
| **Language badge** | Shows which language the response was in |
| **Example questions** | Always-visible suggestion pills at bottom |

**Example queries:**
- *"What are the health insurance options?"*
- *"Who do I contact for IT support?"*
- *"How many vacation days do I get?"*
- *"What tools does the engineering team use?"*
- *"How do I request time off?"*

### 📁 Documents Page

Manage your knowledge base.

**Upload Documents tab:**
- Upload PDF, DOCX, TXT files
- Configure chunk size (100–2000 chars)
- Configure chunk overlap (0–500 chars)
- Toggle Knowledge Graph building
- View processing progress

**Document Library tab:**
- Total chunks in vector store
- Embedding model in use
- System status (Ready / No Documents)

### 📈 Analytics Page

Insights about usage and knowledge base.

- **Response time** average
- **Total queries** processed
- **Entity type distribution** (pie chart)
- **Relationship Explorer** — search entities by name
- **Graph Visualization** — visual subgraph around any entity

### ⚙️ Settings Page

Configure RAG behavior.

| Setting | Default | Description |
|---------|---------|-------------|
| Query Expansion | Enabled | Generate multiple queries for better retrieval |
| Knowledge Graph | Enabled | Use Neo4j for relationship-based retrieval |
| Top-K Documents | 5 | Number of chunks to retrieve |
| LLM Temperature | 0.7 | Response creativity |
| Similarity Threshold | 0.7 | Minimum relevance score |

---

## 📂 Sample Documents

The `data/raw/` folder contains 8 sample onboarding documents:

| File | Format | Contents |
|------|--------|----------|
| `benefits_overview.txt` | TXT | Health, dental, vision, 401k details |
| `company_handbook.txt` | TXT | Culture, values, code of conduct |
| `engineering_guide.txt` | TXT | Tech stack, tools, development workflow |
| `it_setup_guide.txt` | TXT | Laptop setup, software installation, IT contacts |
| `team_directory.txt` | TXT | All employees, roles, reporting structure |
| `remote_work_policy.docx` | DOCX | Remote work rules, equipment, core hours |
| `employee_benefits_guide.pdf` | PDF | Comprehensive benefits with tables |

### Quick Start with Sample Data

```bash
# 1. Start the app
streamlit run app.py

# 2. Go to Documents tab
# 3. Upload all files from data/raw/
# 4. Enable "Build Knowledge Graph"
# 5. Click "Process Documents"
# 6. Go to Chat and start asking!
```

---

## 🔧 Troubleshooting

### Neo4j is Empty After Document Upload

```bash
# Check if extraction is working - look for this in terminal:
INFO:knowledge_graph:Extracted 8 entities and 12 relationships

# If not appearing, clear and reprocess:
python clear_neo4j.py
# Then re-upload documents in Streamlit
```

### ChromaDB Connection Error

```bash
# Check if ChromaDB is running
docker ps | grep chromadb

# Restart if needed
docker compose restart chromadb

# Verify it's healthy
curl http://localhost:8000/api/v1/heartbeat
```

### Neo4j Connection Error

```bash
# Check if Neo4j is running
docker ps | grep neo4j

# Check Neo4j logs
docker logs neo4j_onboarding

# Restart if needed
docker compose restart neo4j
```

### "Knowledge Graph unavailable" Warning

This means Neo4j isn't accessible. The app still works without it — only vector search is used. Fix:

```bash
# Verify Neo4j is running and password matches .env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=onboarding123
```

### OpenAI API Key Error

```bash
# Check your .env file has a valid key
OPENAI_API_KEY=sk-proj-...  # Must start with sk-

# Test the key
python -c "from openai import OpenAI; c = OpenAI(); print('Key valid')"
```

### Documents Not Being Found

```bash
# Check vector store has documents
# Go to Documents → Document Library
# Should show: Total Chunks > 0

# If 0, re-upload documents
# ChromaDB may have been cleared
```

---

## 🧪 Testing

```bash
# Test Neo4j connectivity
python test_neo4j_basic.py

# Test full document processing workflow
python test_workflow.py

# Test knowledge graph extraction
python test_extraction.py

# Run full system diagnostic
python full_diagnostic.py
```

---

## 📡 API Reference

### RAGPipeline

```python
from rag_pipeline import RAGPipeline

pipeline = RAGPipeline(
    openai_api_key="sk-...",
    vector_store=vector_store,
    knowledge_graph=kg,
    model_name="gpt-4o-mini",
    temperature=0.7
)

# Query the system
response = pipeline.query(
    "What are the health insurance options?",
    chat_history=[]  # Optional: list of previous messages
)

# Response structure
{
    "answer": "We offer three health insurance plans...",
    "sources": [{"name": "benefits_overview.txt", "category": "benefits"}],
    "kg_results": [{"node": {...}, "relationships": [...]}],
    "expanded_queries": ["health insurance", "medical coverage", ...],
    "processing_time": 1.23
}
```

### KnowledgeGraph

```python
from knowledge_graph import KnowledgeGraph

kg = KnowledgeGraph(
    uri="bolt://localhost:7687",
    user="neo4j",
    password="onboarding123",
    openai_api_key="sk-..."
)

# Query entities
results = kg.query_graph("David Martinez", limit=10)

# Get statistics
stats = kg.get_graph_statistics()
# {"total_nodes": 95, "total_relationships": 142, "nodes_by_type": {...}}

# Clear all data
kg.clear_graph()
```

### VectorStore

```python
from vector_store import VectorStore

vs = VectorStore(host="localhost", port=8000)

# Get stats
stats = vs.get_collection_stats()
# {"document_count": 790, "embedding_model": "all-MiniLM-L6-v2"}
```

---

## 🔐 Security Notes

- Never commit your `.env` file to version control
- Add `.env` to your `.gitignore`
- Rotate OpenAI API keys regularly
- Change the default Neo4j password in production
- Use HTTPS in production deployments

---

## 🗺️ Roadmap

- [ ] User authentication and per-user chat history
- [ ] Support for PowerPoint (.pptx) and Excel (.xlsx) files
- [ ] Auto-refresh when new documents are added
- [ ] Feedback mechanism (thumbs up/down on answers)
- [ ] Export answers as PDF report
- [ ] Slack bot integration
- [ ] Voice input support

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgements

- [LangChain](https://langchain.com) — RAG orchestration framework
- [ChromaDB](https://trychroma.com) — Open-source vector database
- [Neo4j](https://neo4j.com) — Graph database platform
- [Streamlit](https://streamlit.io) — Python web app framework
- [OpenAI](https://openai.com) — GPT-4o-mini language model
- [Sentence Transformers](https://sbert.net) — all-MiniLM-L6-v2 embeddings

---

*Built with ❤️ for modern HR and onboarding teams*
