# System Architecture

## Overview

The Employee Onboarding RAG Application is a comprehensive, production-ready system that combines multiple AI/ML technologies to provide intelligent question-answering for new employees.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                           │
│                    (Streamlit App)                           │
│  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐     │
│  │  Chat   │  │Documents │  │Analytics │  │Settings │     │
│  └─────────┘  └──────────┘  └──────────┘  └─────────┘     │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    RAG PIPELINE                              │
│                   (LangChain + GPT-4o-mini)                 │
│                                                              │
│  ┌──────────────────┐         ┌─────────────────┐          │
│  │ Query Processor  │────────▶│  LLM Generator   │          │
│  │ - Expansion      │         │  - GPT-4o-mini   │          │
│  │ - Rewriting      │         │  - Prompts       │          │
│  └────────┬─────────┘         └─────────────────┘          │
│           │                                                  │
│           ▼                                                  │
│  ┌────────────────────────────────────────┐                │
│  │       Hybrid Retrieval System          │                │
│  │  ┌──────────────┐  ┌────────────────┐  │                │
│  │  │Vector Search │  │Knowledge Graph │  │                │
│  │  │ (Semantic)   │  │  (Relational)  │  │                │
│  │  └──────────────┘  └────────────────┘  │                │
│  └────────────────────────────────────────┘                │
└──────────────┬────────────────────┬─────────────────────────┘
               │                    │
               ▼                    ▼
┌──────────────────────┐  ┌──────────────────────┐
│   ChromaDB           │  │      Neo4j           │
│   (Vector Store)     │  │   (Knowledge Graph)  │
│                      │  │                      │
│ - Embeddings         │  │ - Entities           │
│ - Similarity Search  │  │ - Relationships      │
│ - Metadata Filters   │  │ - Graph Queries      │
└──────────────────────┘  └──────────────────────┘
               │                    │
               ▼                    ▼
┌─────────────────────────────────────────────────────────────┐
│                DOCUMENT PROCESSOR                            │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   PDF    │  │   DOCX   │  │   TXT    │  │  Entity  │   │
│  │ Parser   │  │ Parser   │  │ Parser   │  │Extraction│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. User Interface (Streamlit)

**Technology**: Streamlit with custom CSS

**Features**:
- Chat interface with conversation history
- Document upload and management
- Real-time analytics dashboard
- Settings and configuration panel
- Colorful, responsive design

**Key Files**:
- `app.py`: Main application with all UI components

### 2. RAG Pipeline (LangChain)

**Technology**: LangChain + OpenAI GPT-4o-mini

**Components**:

#### Query Processing
- **Query Expansion**: Generates alternative phrasings
- **Intent Recognition**: Identifies query type
- **Context Extraction**: Pulls relevant chat history

#### Retrieval System
- **Vector Search**: Semantic similarity using embeddings
- **Graph Search**: Relationship-based retrieval
- **Hybrid Fusion**: Combines both methods
- **Reranking**: Orders results by relevance

#### Generation
- **Prompt Engineering**: Structured prompts with context
- **System Instructions**: Defines assistant behavior
- **Answer Synthesis**: Combines information from sources
- **Source Attribution**: Tracks document provenance

**Key Files**:
- `rag_pipeline.py`: Main RAG orchestration
- System prompts and chains

### 3. Vector Store (ChromaDB)

**Technology**: ChromaDB with HuggingFace embeddings

**Features**:
- Persistent storage of document embeddings
- Fast similarity search
- Metadata filtering
- Collection management
- HTTP API for remote access

**Embedding Model**: 
- `sentence-transformers/all-MiniLM-L6-v2`
- 384-dimensional vectors
- Optimized for semantic similarity

**Key Files**:
- `vector_store.py`: ChromaDB operations
- Hybrid search implementation

### 4. Knowledge Graph (Neo4j)

**Technology**: Neo4j Graph Database

**Schema**:

```cypher
// Node Types
(:Document)     - Source documents
(:Entity)       - Generic entities
(:Person)       - People mentioned
(:Tool)         - Software/tools
(:Team)         - Organizational teams
(:Policy)       - Company policies
(:Benefit)      - Employee benefits
(:Technology)   - Tech stack items
(:Process)      - Workflows/procedures

// Relationship Types
-[:MENTIONS]->       - Document mentions entity
-[:MANAGES]->        - Person manages team/person
-[:REPORTS_TO]->     - Person reports to person
-[:USES]->           - Team/person uses tool
-[:REQUIRES]->       - Process requires tool
-[:PART_OF]->        - Entity part of larger entity
-[:INTEGRATES_WITH]-> - Tool integrates with tool
-[:CONTAINS_RELATIONSHIP]-> - Document contains relationship
```

**Graph Queries**:
- Entity search
- Relationship traversal
- Multi-hop reasoning
- Subgraph extraction

**Key Files**:
- `knowledge_graph.py`: Neo4j operations
- Entity and relationship extraction

### 5. Document Processor

**Technology**: pypdf, python-docx, pdfplumber

**Processing Pipeline**:

1. **File Reading**
   - PDF: pdfplumber (primary), pypdf (fallback)
   - DOCX: python-docx
   - TXT: plain text reader

2. **Text Extraction**
   - Extract text with formatting
   - Extract tables and lists
   - Preserve structure

3. **Cleaning**
   - Normalize whitespace
   - Remove special characters
   - Fix encoding issues

4. **Metadata Extraction**
   - Document title
   - Category detection
   - Word count
   - File information

5. **Chunking**
   - RecursiveCharacterTextSplitter
   - Configurable chunk size (default 1000)
   - Configurable overlap (default 200)
   - Smart splitting on paragraphs, sentences

6. **Entity Extraction**
   - Rule-based pattern matching
   - Named entity categories
   - Relationship detection

**Key Files**:
- `document_processor.py`: All document processing logic

## Data Flow

### Document Upload Flow

```
1. User uploads documents
   ↓
2. Save to uploads/ directory
   ↓
3. DocumentProcessor extracts text
   ↓
4. Create chunks with metadata
   ↓
5. Generate embeddings (HuggingFace)
   ↓
6. Store in ChromaDB
   ↓
7. Extract entities and relationships
   ↓
8. Build knowledge graph in Neo4j
   ↓
9. Update statistics and UI
```

### Query Flow

```
1. User asks question
   ↓
2. Query expansion (3-4 variations)
   ↓
3. Parallel retrieval:
   ├─ Vector search in ChromaDB (semantic)
   └─ Graph query in Neo4j (relational)
   ↓
4. Combine and deduplicate results
   ↓
5. Rerank by relevance
   ↓
6. Format context with sources
   ↓
7. Generate answer with GPT-4o-mini
   ↓
8. Return answer + sources + metadata
   ↓
9. Display in UI with formatting
```

## Deployment Architecture

### Development Environment

```
┌──────────────────────────────────────┐
│         Developer Machine            │
│                                      │
│  ┌────────────────────────────────┐ │
│  │    Streamlit (Local)           │ │
│  │    Port: 8501                  │ │
│  └────────────────────────────────┘ │
│                                      │
│  ┌────────────────────────────────┐ │
│  │    Docker Containers           │ │
│  │  ┌──────────┐  ┌────────────┐ │ │
│  │  │ Neo4j    │  │ ChromaDB   │ │ │
│  │  │ :7474    │  │ :8000      │ │ │
│  │  │ :7687    │  │            │ │ │
│  │  └──────────┘  └────────────┘ │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘
```

### Production Environment (Recommended)

```
┌─────────────────────────────────────────────┐
│              Cloud Platform                 │
│              (AWS/GCP/Azure)                │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │         Load Balancer                 │ │
│  │         (HTTPS/SSL)                   │ │
│  └─────────────────┬─────────────────────┘ │
│                    │                        │
│  ┌─────────────────▼─────────────────────┐ │
│  │    Kubernetes Cluster / ECS           │ │
│  │                                       │ │
│  │  ┌─────────────────────────────────┐ │ │
│  │  │  Streamlit Pods (3x replicas)   │ │ │
│  │  └─────────────────────────────────┘ │ │
│  │                                       │ │
│  │  ┌─────────────────────────────────┐ │ │
│  │  │  Neo4j Cluster                  │ │ │
│  │  │  (Managed Service)              │ │ │
│  │  └─────────────────────────────────┘ │ │
│  │                                       │ │
│  │  ┌─────────────────────────────────┐ │ │
│  │  │  ChromaDB Service               │ │ │
│  │  │  (Managed/Self-hosted)          │ │ │
│  │  └─────────────────────────────────┘ │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │    Object Storage (S3/GCS)            │ │
│  │    - Document storage                 │ │
│  │    - Backup storage                   │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │    Monitoring & Logging               │ │
│  │    - CloudWatch/Stackdriver           │ │
│  │    - Application logs                 │ │
│  │    - Performance metrics              │ │
│  └───────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

## Scalability Considerations

### Horizontal Scaling
- **Streamlit**: Multiple replicas behind load balancer
- **ChromaDB**: Distributed deployment
- **Neo4j**: Causal cluster for read scaling

### Vertical Scaling
- Increase vector dimension for better accuracy
- Larger LLM models (GPT-4) for complex queries
- More memory for larger document collections

### Caching Strategy
- Redis for frequent queries
- Browser cache for static assets
- LLM response caching for common questions

### Performance Optimization
- Batch document processing
- Async retrieval operations
- Index optimization in databases
- Connection pooling
- Query result caching

## Security Architecture

### Authentication & Authorization
- OAuth 2.0 / SAML integration
- Role-based access control (RBAC)
- Multi-factor authentication (MFA)

### Data Security
- Encryption at rest (databases)
- Encryption in transit (TLS/SSL)
- Secrets management (AWS Secrets Manager, etc.)
- API key rotation
- Audit logging

### Network Security
- VPC/Private networks
- Firewall rules
- DDoS protection
- Rate limiting
- IP allowlisting

### Compliance
- GDPR compliance for user data
- SOC 2 compliance for enterprise
- Data retention policies
- Right to deletion
- Access logs and monitoring

## Monitoring & Observability

### Metrics
- Query latency
- Document processing time
- Database query performance
- LLM API usage and costs
- Error rates
- User engagement

### Logging
- Application logs (Streamlit)
- Database logs (Neo4j, ChromaDB)
- LLM API logs
- Security audit logs

### Alerting
- Service downtime
- High error rates
- API quota limits
- Database connection failures
- Performance degradation

### Dashboards
- Real-time system health
- Usage analytics
- Cost tracking
- Performance trends
- User satisfaction metrics

## Cost Optimization

### OpenAI API
- Use GPT-4o-mini (cheaper than GPT-4)
- Implement caching for repeated queries
- Optimize prompt length
- Batch processing where possible

### Infrastructure
- Auto-scaling based on demand
- Spot instances for non-critical workloads
- Reserved instances for base load
- Compress and optimize storage

### Database
- Right-size instances
- Regular cleanup of old data
- Optimize indexes
- Use read replicas strategically

## Future Enhancements

### Planned Features
1. **Multi-language support**: Translate documents and queries
2. **Voice interface**: Speech-to-text integration
3. **Advanced analytics**: User behavior tracking, popular questions
4. **Document versioning**: Track changes to onboarding materials
5. **Integration with HRIS**: Sync with employee systems
6. **Mobile app**: Native iOS/Android applications
7. **Slack/Teams integration**: Chat within collaboration tools
8. **Feedback loop**: Thumbs up/down on answers
9. **Answer confidence scores**: Show certainty levels
10. **Admin dashboard**: Manage users and permissions

### Advanced AI Features
1. **Fine-tuned embeddings**: Domain-specific embedding model
2. **Custom LLM**: Fine-tune on company data
3. **Multi-modal RAG**: Include images, videos
4. **Conversational memory**: Long-term conversation context
5. **Proactive suggestions**: Recommend relevant information
6. **Sentiment analysis**: Detect confusion or frustration
7. **Auto-tagging**: Categorize questions automatically

## Technology Stack Summary

| Component | Technology | Version |
|-----------|-----------|---------|
| Frontend | Streamlit | 1.31+ |
| Backend | Python | 3.11+ |
| LLM | GPT-4o-mini | Latest |
| Embeddings | HuggingFace | sentence-transformers/all-MiniLM-L6-v2 |
| Orchestration | LangChain | 0.1+ |
| Vector DB | ChromaDB | 0.4+ |
| Graph DB | Neo4j | 5.15+ |
| Container | Docker | Latest |
| Container Orchestration | Docker Compose | Latest |

## References

- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Neo4j Documentation](https://neo4j.com/docs/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)

---

For questions or contributions, please refer to the main README.md
