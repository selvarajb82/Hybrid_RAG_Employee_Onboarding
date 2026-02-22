"""
Employee Onboarding RAG Application
A Streamlit-based interface for the RAG system with advanced features.
"""

import os
import streamlit as st
from streamlit_option_menu import option_menu
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from typing import List, Dict, Any
import json
from pathlib import Path

from dotenv import load_dotenv

from document_processor import DocumentProcessor
from vector_store import VectorStore
from knowledge_graph import KnowledgeGraph
from rag_pipeline import RAGPipeline

# Load environment variables
load_dotenv()

# ─── LANGUAGE CONFIGURATION ───────────────────────────────────────────────────
LANGUAGES = {
    "🇺🇸 English":            {"code": "en", "prompt": "English"},
    "🇪🇸 Spanish":            {"code": "es", "prompt": "Spanish"},
    "🇧🇷 Portuguese (Brazil)": {"code": "pt", "prompt": "Brazilian Portuguese"},
    "🇫🇷 French":             {"code": "fr", "prompt": "French"},
    "🇩🇪 German":             {"code": "de", "prompt": "German"},
    "🇯🇵 Japanese":           {"code": "ja", "prompt": "Japanese"},
    "🇨🇳 Chinese":            {"code": "zh", "prompt": "Simplified Chinese"},
    "🇮🇳 Hindi":              {"code": "hi", "prompt": "Hindi"},
    "🇸🇦 Arabic":             {"code": "ar", "prompt": "Arabic"},
}
# ──────────────────────────────────────────────────────────────────────────────

# Page configuration
st.set_page_config(
    page_title="Employee Onboarding Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for colorful UI
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #667eea;
        --secondary-color: #764ba2;
        --success-color: #48bb78;
        --warning-color: #f6ad55;
        --info-color: #4299e1;
    }
    
    /* Gradient background for header */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Chat message styling */
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 15px;
        margin: 0.5rem 0;
        margin-left: 20%;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
        color: #2d3748;
        padding: 1rem;
        border-radius: 15px;
        margin: 0.5rem 0;
        margin-right: 20%;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .assistant-message * {
        color: #1a202c !important;
        opacity: 1 !important;
    }
    
    .assistant-message p, 
    .assistant-message span, 
    .assistant-message li,
    .assistant-message ol,
    .assistant-message ul {
        color: #1a202c !important;
        opacity: 1 !important;
    }
    
    .assistant-message code {
        background: #2d3748 !important;
        color: #e2e8f0 !important;
        padding: 2px 6px;
        border-radius: 4px;
    }
    
    .assistant-message code * {
        color: #e2e8f0 !important;
    }
            
    .assistant-message span[style] {
        color: #1a202c !important;
        opacity: 1 !important;
    }
    
    .assistant-message,
    .assistant-message *:not(code):not(code *) {
        color: #1a202c !important;
        opacity: 1 !important;
    }

    .assistant-message > span > p:last-child,
    .assistant-message > span > p:last-of-type {
        color: #1a202c !important;
        opacity: 1 !important;
    }            
    
    /* Source card styling */
    .source-card {
        background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #48bb78;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s;
        color: #2d3748;
    }
    
    .source-card:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
    }
    
    .source-card strong {
        color: #2d3748;
    }
    
    .source-card small {
        color: #4a5568;
    }
    
    /* Document library card styling - FIXED for better visibility */
    div[data-testid="stVerticalBlock"] > div[data-testid="column"] > div[data-testid="stVerticalBlock"] > div {
        background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%) !important;
        border: 1px solid #4a5568 !important;
        border-radius: 8px;
        padding: 1rem;
    }
    
    div[data-testid="stMarkdownContainer"] p {
        color: #e2e8f0 !important;
    }
    
    /* Chat input alignment fix */
    .stChatInput {
        position: sticky;
        bottom: 0;
        background: white;
        padding: 1rem 0;
        z-index: 100;
    }
    
    /* Example questions styling - Always visible at bottom */
    .example-questions-container {
        position: sticky;
        bottom: 80px;
        background: linear-gradient(to top, rgba(255,255,255,0.95), rgba(255,255,255,0.8));
        padding: 1rem;
        border-radius: 10px;
        margin-top: 2rem;
        backdrop-filter: blur(10px);
        z-index: 50;
    }
    
    .example-question-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        margin: 0.25rem;
        cursor: default !important;
        font-weight: 500;
        display: inline-block;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        pointer-events: none;
    }
    
    /* Metric card styling */
    .metric-card {
        background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        border: 2px solid #4a5568;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        color: #ffffff;
    }
    
    .metric-card h2 {
        color: #ffffff !important;
        font-size: 1.8rem;
        margin-bottom: 0.5rem;
    }
    
    .metric-card p {
        color: #a0aec0 !important;
        font-size: 0.9rem;
        margin: 0;
    }
    
    /* Status badges */
    .status-success {
        background-color: #48bb78;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
    }
    
    .status-warning {
        background-color: #f6ad55;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Info box */
    .info-box {
        background: linear-gradient(135deg, #e6fffa 0%, #b2f5ea 100%);
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4299e1;
        margin: 1rem 0;
        color: #1a202c !important;
        font-size: 0.95rem;
        line-height: 1.8;
    }
    
    .info-box strong {
        color: #1a202c !important;
        font-weight: 700;
    }
    
    .info-box p,
    .info-box span,
    .info-box li,
    .info-box * {
        color: #1a202c !important;
        opacity: 1 !important;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Initialize session state variables."""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'vector_store' not in st.session_state:
        st.session_state.vector_store = None
    if 'knowledge_graph' not in st.session_state:
        st.session_state.knowledge_graph = None
    if 'rag_pipeline' not in st.session_state:
        st.session_state.rag_pipeline = None
    if 'documents_processed' not in st.session_state:
        st.session_state.documents_processed = False
    if 'stats' not in st.session_state:
        st.session_state.stats = {}
    if 'selected_language' not in st.session_state:
        st.session_state.selected_language = "🇺🇸 English"


def initialize_components():
    """Initialize RAG components."""
    try:
        # Get configuration from environment
        openai_api_key = os.getenv('OPENAI_API_KEY')
        neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
        neo4j_password = os.getenv('NEO4J_PASSWORD', 'onboarding123')
        chroma_host = os.getenv('CHROMA_HOST')
        chroma_port = os.getenv('CHROMA_PORT')

        if not openai_api_key:
            st.error(
                "⚠️ OpenAI API key not found! Please set OPENAI_API_KEY in .env file")
            return False

        # Initialize Vector Store
        if st.session_state.vector_store is None:
            with st.spinner("🔄 Initializing Vector Store..."):
                if chroma_host and chroma_port:
                    st.session_state.vector_store = VectorStore(
                        host=chroma_host,
                        port=int(chroma_port)
                    )
                else:
                    st.session_state.vector_store = VectorStore()
                st.success("✅ Vector Store initialized!")

        # Initialize Knowledge Graph
        if st.session_state.knowledge_graph is None:
            with st.spinner("🔄 Initializing Knowledge Graph..."):
                try:
                    st.session_state.knowledge_graph = KnowledgeGraph(
                        uri=neo4j_uri,
                        user=neo4j_user,
                        password=neo4j_password,
                        openai_api_key=openai_api_key
                    )
                    st.success("✅ Knowledge Graph initialized!")
                except Exception as e:
                    st.warning(f"⚠️ Knowledge Graph unavailable: {e}")
                    st.session_state.knowledge_graph = None

        # Initialize RAG Pipeline
        if st.session_state.rag_pipeline is None:
            with st.spinner("🔄 Initializing RAG Pipeline..."):
                st.session_state.rag_pipeline = RAGPipeline(
                    openai_api_key=openai_api_key,
                    vector_store=st.session_state.vector_store,
                    knowledge_graph=st.session_state.knowledge_graph,
                    enable_kg=st.session_state.knowledge_graph is not None
                )
                st.success("✅ RAG Pipeline initialized!")

        return True

    except Exception as e:
        st.error(f"❌ Initialization failed: {e}")
        return False


def render_header():
    """Render the application header."""
    st.markdown("""
    <div class="main-header">
        <h1>🚀 Employee Onboarding Assistant</h1>
        <p>Your AI-powered guide to company policies, benefits, and procedures</p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Render the sidebar with navigation and stats."""
    with st.sidebar:
        st.image("https://via.placeholder.com/200x80/667eea/ffffff?text=Company+Logo",
                 use_container_width=True)

        # Navigation menu
        selected = option_menu(
            menu_title="Navigation",
            options=["Chat", "Documents", "Analytics", "Settings"],
            icons=["chat-dots", "file-earmark-text", "graph-up", "gear"],
            menu_icon="list",
            default_index=0,
            styles={
                "container": {"padding": "0!important"},
                "icon": {"color": "#667eea", "font-size": "20px"},
                "nav-link": {
                    "font-size": "16px",
                    "text-align": "left",
                    "margin": "0px",
                    "--hover-color": "#eee",
                },
                "nav-link-selected": {"background-color": "#667eea"},
            }
        )

        # System stats
        st.markdown("---")
        st.markdown("### 📊 System Stats")

        if st.session_state.vector_store:
            stats = st.session_state.vector_store.get_collection_stats()
            st.metric("Documents", stats.get('document_count', 0))

        if st.session_state.knowledge_graph:
            try:
                kg_stats = st.session_state.knowledge_graph.get_graph_statistics()
                st.metric("Graph Entities", kg_stats.get('total_nodes', 0))
                st.metric("Relationships", kg_stats.get(
                    'total_relationships', 0))
            except:
                pass

        st.metric("Chat Messages", len(st.session_state.chat_history))

        # Quick actions
        st.markdown("---")
        st.markdown("### ⚡ Quick Actions")

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

        if st.button("📥 Export Chat", use_container_width=True):
            if st.session_state.chat_history:
                chat_json = json.dumps(st.session_state.chat_history, indent=2)
                st.download_button(
                    "Download JSON",
                    chat_json,
                    file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )

        # ─── LANGUAGE SELECTOR ────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### 🌍 Response Language")

        selected_lang = st.selectbox(
            "Select language for answers:",
            options=list(LANGUAGES.keys()),
            index=list(LANGUAGES.keys()).index(
                st.session_state.selected_language),
            key="lang_selector",
            help="The assistant will answer in this language regardless of your question language"
        )

        if selected_lang != st.session_state.selected_language:
            st.session_state.selected_language = selected_lang
            st.rerun()

        lang_code = LANGUAGES[selected_lang]["code"]
        if lang_code != "en":
            st.info(
                f"✅ Responses will be in **{selected_lang.split(' ', 1)[1]}**")
        else:
            st.info("✅ Responses will be in **English**")
        # ──────────────────────────────────────────────────────────────────────

    return selected


def render_chat_page():
    """Render the chat interface."""

    # ─── Language indicator at top of chat ────────────────────────────────────
    current_lang = st.session_state.selected_language
    lang_code = LANGUAGES[current_lang]["code"]
    if lang_code != "en":
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea22, #764ba222);
                    border: 1px solid #667eea; border-radius: 8px;
                    padding: 0.5rem 1rem; margin-bottom: 1rem;
                    display: flex; align-items: center; gap: 0.5rem;">
            <span style="font-size: 1.2rem;">{current_lang.split()[0]}</span>
            <span style="color: #667eea; font-weight: 600;">
                Responses are in {current_lang.split(' ', 1)[1]}
            </span>
            <span style="color: #888; font-size: 0.85rem; margin-left: auto;">
                Change in sidebar →
            </span>
        </div>
        """, unsafe_allow_html=True)
    # ──────────────────────────────────────────────────────────────────────────

    st.markdown("## 💬 Chat with the Assistant")

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f"""
                <div class="user-message">
                    <strong>You:</strong><br>{message['content']}
                </div>
                """, unsafe_allow_html=True)
            else:
                # Show language badge if non-English
                msg_lang = message.get('language', '🇺🇸 English')
                msg_lang_code = LANGUAGES.get(msg_lang, {}).get('code', 'en')
                lang_badge = ""
                if msg_lang_code != "en":
                    lang_badge = f'<span style="float:right; background:#667eea; color:white; font-size:0.75rem; padding:2px 8px; border-radius:10px;">{msg_lang.split()[0]} {msg_lang.split(" ",1)[1]}</span>'

                st.markdown(f"""
                <div class="assistant-message">
                    <strong>🤖 Assistant:</strong><br>
                    <span style="color:#1a202c !important; opacity:1 !important;">
                        {message['content']}
                    </span>
                </div>
                """, unsafe_allow_html=True)

                # Show sources if available - ENHANCED
                if 'sources' in message and message['sources']:
                    with st.expander("📚 Sources (Vector Database)", expanded=False):
                        st.markdown("**📊 Retrieved from Document Chunks:**")
                        for source in message['sources']:
                            st.markdown(f"""
                            <div class="source-card">
                                📄 <strong>{source['name']}</strong><br>
                                <small>Category: {source['category']}</small>
                            </div>
                            """, unsafe_allow_html=True)

                # Show Knowledge Graph results if available - NEW
                if 'kg_results' in message and message['kg_results']:
                    with st.expander("🕸️ Knowledge Graph Insights", expanded=False):
                        st.markdown("**🔗 Related Entities & Relationships:**")
                        for i, result in enumerate(message['kg_results'][:5], 1):
                            node = result.get('node', {})
                            relationships = result.get('relationships', [])

                            node_name = node.get('name', 'Unknown')
                            node_labels = ', '.join(result.get('labels', []))

                            st.markdown(f"""
                            <div class="source-card">
                                <strong>{i}. {node_name}</strong> <small>({node_labels})</small><br>
                            """, unsafe_allow_html=True)

                            if relationships:
                                st.markdown("**Connections:**")
                                for rel in relationships[:3]:
                                    rel_type = rel.get('type', 'RELATED_TO')
                                    rel_node = rel.get('node', {})
                                    rel_name = rel_node.get('name', 'Unknown')
                                    st.markdown(f"  • {rel_type} → {rel_name}")

                            st.markdown("</div>", unsafe_allow_html=True)

                # Show expanded queries if available
                if 'expanded_queries' in message and len(message.get('expanded_queries', [])) > 1:
                    with st.expander("🔍 Query Expansion", expanded=False):
                        st.markdown(
                            "**Alternative queries used for better retrieval:**")
                        for i, query in enumerate(message['expanded_queries'], 1):
                            st.markdown(f"{i}. {query}")

    # Chat input
    st.markdown("---")
    col1, col2 = st.columns([6, 1])

    with col1:
        user_input = st.text_input(
            "Ask me anything about onboarding...",
            key="user_input",
            placeholder="e.g., What are the health insurance options?"
        )

    with col2:
        submit_button = st.button("Send 🚀", use_container_width=True)

    # Process user input
    if submit_button and user_input:
        # Check if documents are actually loaded in vector store
        docs_loaded = False
        if st.session_state.vector_store:
            stats = st.session_state.vector_store.get_collection_stats()
            docs_loaded = stats.get('document_count', 0) > 0

        if not docs_loaded:
            st.warning(
                "⚠️ Please upload and process documents first in the Documents tab!")
        else:
            # Add user message to history
            st.session_state.chat_history.append({
                'role': 'user',
                'content': user_input,
                'timestamp': datetime.now().isoformat()
            })

            # Get response from RAG pipeline
            with st.spinner("🤔 Thinking..."):
                try:
                    # ─── Build language-aware query ───────────────────────────
                    current_lang = st.session_state.selected_language
                    lang_prompt = LANGUAGES[current_lang]["prompt"]
                    lang_code = LANGUAGES[current_lang]["code"]

                    if lang_code != "en":
                        # Append language instruction to the question
                        query_with_lang = (
                            f"{user_input}\n\n"
                            f"[IMPORTANT: You MUST answer entirely in {lang_prompt}. "
                            f"Every word of your response must be in {lang_prompt}. "
                            f"Do not use English anywhere in your answer.]"
                        )
                    else:
                        query_with_lang = user_input
                    # ──────────────────────────────────────────────────────────

                    response = st.session_state.rag_pipeline.query(
                        query_with_lang,
                        chat_history=st.session_state.chat_history[-5:]
                    )

                    # Add assistant message to history
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': response['answer'],
                        'sources': response['sources'],
                        'kg_results': response.get('kg_results', []),
                        'expanded_queries': response.get('expanded_queries', []),
                        'timestamp': datetime.now().isoformat(),
                        'processing_time': response['processing_time'],
                        'language': current_lang
                    })

                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Error: {e}")

    # Example questions - ALWAYS VISIBLE AT BOTTOM (non-clickable)
    st.markdown("---")
    st.markdown("""
    <div class="example-questions-container">
        <strong>💡 Try asking:</strong><br><br>
        <span class="example-question-btn">What are the health insurance benefits?</span>
        <span class="example-question-btn">How do I request time off?</span><br>
        <span class="example-question-btn">What tools does the engineering team use?</span>
        <span class="example-question-btn">Who do I contact for IT support?</span><br>
        <span class="example-question-btn">Tell me about the company culture</span>
    </div>
    """, unsafe_allow_html=True)


def render_documents_page():
    """Render the document management page."""
    st.markdown("## 📁 Document Management")

    # Check if documents already loaded
    docs_loaded = False
    if st.session_state.vector_store:
        stats = st.session_state.vector_store.get_collection_stats()
        doc_count = stats.get('document_count', 0)
        if doc_count > 0:
            docs_loaded = True
            st.success(
                f"✅ {doc_count} document chunks already loaded and ready to use!")

    # Create tabs
    tab1, tab2 = st.tabs(["📤 Upload Documents", "📊 Document Library"])

    with tab1:
        st.markdown("### Upload Onboarding Documents")
        st.markdown("""
        <div class="info-box">
            📝 <strong>Supported formats:</strong> PDF, DOCX, TXT<br>
            📏 <strong>Max file size:</strong> 200MB per file<br>
            💡 <strong>Tip:</strong> Upload all your onboarding materials for best results
        </div>
        """, unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Choose files",
            type=['pdf', 'docx', 'txt'],
            accept_multiple_files=True
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            chunk_size = st.number_input(
                "Chunk Size", min_value=100, max_value=2000, value=1000)
        with col2:
            chunk_overlap = st.number_input(
                "Chunk Overlap", min_value=0, max_value=500, value=200)
        with col3:
            enable_kg = st.checkbox("Build Knowledge Graph", value=True)

        if st.button("🚀 Process Documents", use_container_width=True):
            if uploaded_files:
                process_documents(uploaded_files, chunk_size,
                                  chunk_overlap, enable_kg)
            else:
                st.warning("Please upload at least one document!")

    with tab2:
        st.markdown("### Document Library")

        if st.session_state.vector_store:
            stats = st.session_state.vector_store.get_collection_stats()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <h2>{stats.get('document_count', 0)}</h2>
                    <p>Total Chunks</p>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <h2>{stats.get('embedding_model', 'N/A').split('/')[-1][:20]}</h2>
                    <p>Embedding Model</p>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                status = "success" if st.session_state.documents_processed else "warning"
                status_text = "Ready" if st.session_state.documents_processed else "No Documents"
                st.markdown(f"""
                <div class="metric-card">
                    <span class="status-{status}">{status_text}</span>
                    <p>System Status</p>
                </div>
                """, unsafe_allow_html=True)


def process_documents(uploaded_files, chunk_size, chunk_overlap, enable_kg):
    """Process uploaded documents."""
    # Create uploads directory
    upload_dir = Path("./uploads")
    upload_dir.mkdir(exist_ok=True)

    # Save uploaded files
    file_paths = []
    for uploaded_file in uploaded_files:
        file_path = upload_dir / uploaded_file.name
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        file_paths.append(str(file_path))

    # Process documents
    progress_bar = st.progress(0)
    status_text = st.empty()

    try:
        # Step 1: Parse documents
        status_text.text("📄 Parsing documents...")
        progress_bar.progress(20)

        processor = DocumentProcessor(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        all_documents = []
        for file_path in file_paths:
            documents = processor.process_file(file_path)
            all_documents.extend(documents)

        # Step 2: Add to vector store and knowledge graph
        status_text.text("🔄 Building vector index and knowledge graph...")
        progress_bar.progress(50)

        stats = st.session_state.rag_pipeline.add_documents_to_system(
            all_documents,
            build_kg=enable_kg
        )

        progress_bar.progress(100)
        status_text.text("✅ Processing complete!")

        st.session_state.documents_processed = True
        st.session_state.stats = stats

        # Show success message
        st.success(f"""
        ✅ Successfully processed {len(uploaded_files)} files!
        - Total chunks: {stats['total_documents']}
        - Vector store documents: {len(stats['vector_store_ids'])}
        - Knowledge graph entities: {stats.get('kg_entities', 0)}
        - Knowledge graph relationships: {stats.get('kg_relationships', 0)}
        """)

    except Exception as e:
        st.error(f"❌ Error processing documents: {e}")
    finally:
        progress_bar.empty()
        status_text.empty()


def render_analytics_page():
    """Render the analytics dashboard."""
    st.markdown("## 📈 Analytics Dashboard")

    if not st.session_state.chat_history:
        st.info("💡 No chat history yet. Start a conversation to see analytics!")
        return

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_messages = len(st.session_state.chat_history)
        st.metric("Total Messages", total_messages)

    with col2:
        user_messages = len(
            [m for m in st.session_state.chat_history if m['role'] == 'user'])
        st.metric("Questions Asked", user_messages)

    with col3:
        avg_response_time = sum(
            m.get('processing_time', 0)
            for m in st.session_state.chat_history
            if m['role'] == 'assistant'
        ) / max(len([m for m in st.session_state.chat_history if m['role'] == 'assistant']), 1)
        st.metric("Avg Response Time", f"{avg_response_time:.2f}s")

    with col4:
        if st.session_state.vector_store:
            doc_count = st.session_state.vector_store.get_collection_stats().get('document_count', 0)
            st.metric("Documents Indexed", doc_count)

    # Charts
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        # Message timeline
        st.markdown("### 📊 Conversation Timeline")
        timestamps = [
            datetime.fromisoformat(m['timestamp'])
            for m in st.session_state.chat_history
            if 'timestamp' in m
        ]

        if timestamps:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(len(timestamps))),
                y=[1] * len(timestamps),
                mode='markers',
                marker=dict(
                    size=10,
                    color=list(range(len(timestamps))),
                    colorscale='Viridis',
                    showscale=True
                ),
                text=[t.strftime('%H:%M:%S') for t in timestamps],
                hovertemplate='Message %{x}<br>Time: %{text}<extra></extra>'
            ))
            fig.update_layout(
                xaxis_title="Message Number",
                yaxis_visible=False,
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Response times
        st.markdown("### ⚡ Response Time Distribution")
        response_times = [
            m.get('processing_time', 0)
            for m in st.session_state.chat_history
            if m['role'] == 'assistant' and 'processing_time' in m
        ]

        if response_times:
            fig = px.histogram(
                x=response_times,
                nbins=10,
                labels={'x': 'Response Time (s)', 'y': 'Count'},
                color_discrete_sequence=['#667eea']
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

    # Knowledge graph stats
    if st.session_state.knowledge_graph:
        st.markdown("---")
        st.markdown("### 🕸️ Knowledge Graph Statistics")

        try:
            kg_stats = st.session_state.knowledge_graph.get_graph_statistics()

            # First row - overall stats
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Entities", kg_stats.get('total_nodes', 0))
            with col2:
                st.metric("Total Relationships", kg_stats.get(
                    'total_relationships', 0))
            with col3:
                ratio = kg_stats.get('total_relationships', 0) / \
                    max(kg_stats.get('total_nodes', 1), 1)
                st.metric("Relationship Density", f"{ratio:.2f}")

            st.markdown("---")

            # Second row - detailed entity breakdown and relationships
            col1, col2 = st.columns(2)

            with col1:
                # Entity types distribution - FIXED
                st.markdown("#### 📊 Entity Type Distribution")
                entity_types = kg_stats.get('nodes_by_type', {})

                # Filter out 'Document' nodes for cleaner visualization
                filtered_types = {k: v for k,
                                  v in entity_types.items() if k != 'Document'}

                if filtered_types:
                    fig = px.pie(
                        values=list(filtered_types.values()),
                        names=list(filtered_types.keys()),
                        color_discrete_sequence=px.colors.sequential.Viridis
                    )
                    fig.update_traces(textposition='inside',
                                      textinfo='label+percent')
                    fig.update_layout(height=350)
                    st.plotly_chart(fig, use_container_width=True)

                    # Show entity counts in a table
                    st.markdown("**Entity Counts:**")
                    for entity_type, count in sorted(filtered_types.items(), key=lambda x: x[1], reverse=True):
                        st.markdown(f"- **{entity_type}**: {count}")
                else:
                    st.info(
                        "No specific entities extracted yet. Documents contain general content.")

            with col2:
                # Entity relationships network
                st.markdown("#### 🔗 Relationship Explorer")

                # Search for entities
                search_entity = st.text_input(
                    "Search for an entity:",
                    placeholder="e.g., Slack, Engineering, 401k",
                    key="entity_search"
                )

                if search_entity:
                    with st.spinner(f"Searching for '{search_entity}'..."):
                        # Use query_graph instead of get_related_documents
                        kg_results = st.session_state.knowledge_graph.query_graph(
                            search_entity, limit=10)

                        if kg_results:
                            st.success(
                                f"✅ Found {len(kg_results)} entities matching '{search_entity}'")

                            for i, result in enumerate(kg_results, 1):
                                node = result.get('node', {})
                                labels = result.get('labels', [])
                                relationships = result.get('relationships', [])

                                node_name = node.get('name', 'Unknown')
                                node_type = ', '.join(
                                    labels) if labels else 'Entity'

                                with st.expander(f"**{i}. {node_name}** ({node_type})"):
                                    if relationships:
                                        st.markdown("**Connections:**")
                                        for rel in relationships:
                                            rel_type = rel.get('type', '')
                                            rel_node = rel.get('node', {})
                                            rel_name = rel_node.get(
                                                'name', '') if rel_node else ''
                                            if rel_type and rel_name:
                                                st.markdown(
                                                    f"- `{rel_type}` → **{rel_name}**")
                                    else:
                                        st.info(
                                            "No relationships found for this entity.")
                        else:
                            st.warning(
                                f"No entities matching '{search_entity}' found. Try: Slack, CEO, Engineering Team")

                # Show top entities
                st.markdown("---")
                st.markdown("**💡 Top Entities to Explore:**")

                # Get sample entities from each type
                sample_entities = []
                for entity_type in ['Tool', 'Team', 'Policy', 'Benefit', 'Technology']:
                    if entity_type in filtered_types and filtered_types[entity_type] > 0:
                        sample_entities.append(f"🔹 {entity_type}s")

                if sample_entities:
                    for entity in sample_entities:
                        st.markdown(entity)
                else:
                    st.info(
                        "Upload more documents with specific entities (tools, teams, people)")

            # Third section - Graph visualization option
            st.markdown("---")
            st.markdown("#### 🎨 Graph Visualization")

            col1, col2 = st.columns([2, 1])

            with col1:
                viz_entity = st.text_input(
                    "Visualize relationships around:",
                    placeholder="Enter entity name (e.g., Slack, Engineering Team)",
                    key="viz_entity"
                )

            with col2:
                viz_depth = st.slider(
                    "Relationship depth:", 1, 3, 2, key="viz_depth")

            if viz_entity and st.button("🔍 Generate Graph Visualization"):
                with st.spinner("Building graph visualization..."):
                    subgraph = st.session_state.knowledge_graph.visualize_subgraph(
                        viz_entity,
                        depth=viz_depth
                    )

                    if subgraph['nodes']:
                        st.success(
                            f"Found {len(subgraph['nodes'])} related entities and {len(subgraph['edges'])} connections")

                        # Display as network info (could be enhanced with actual graph viz library)
                        with st.expander("📊 Graph Details"):
                            st.markdown("**Nodes:**")
                            for node in subgraph['nodes'][:10]:
                                labels = ', '.join(node.get('labels', []))
                                st.markdown(
                                    f"- {node.get('name', 'Unknown')} ({labels})")

                            if len(subgraph['nodes']) > 10:
                                st.info(
                                    f"+ {len(subgraph['nodes']) - 10} more nodes")

                            st.markdown("**Relationships:**")
                            for edge in subgraph['edges'][:10]:
                                st.markdown(f"- {edge.get('type', 'RELATED')}")

                            if len(subgraph['edges']) > 10:
                                st.info(
                                    f"+ {len(subgraph['edges']) - 10} more relationships")
                    else:
                        st.warning(
                            f"No graph data found for '{viz_entity}'. Try a different entity.")

        except Exception as e:
            st.warning(f"Could not fetch knowledge graph stats: {e}")


def render_settings_page():
    """Render the settings page."""
    st.markdown("## ⚙️ Settings")

    # RAG Settings
    st.markdown("### 🔧 RAG Configuration")

    col1, col2 = st.columns(2)

    with col1:
        enable_query_expansion = st.checkbox(
            "Enable Query Expansion",
            value=True,
            help="Generate multiple query variations for better retrieval"
        )

        enable_kg = st.checkbox(
            "Enable Knowledge Graph",
            value=True,
            help="Use knowledge graph for relationship-based retrieval"
        )

        top_k = st.slider(
            "Number of Retrieved Documents",
            min_value=1,
            max_value=10,
            value=5
        )

    with col2:
        temperature = st.slider(
            "LLM Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Higher values make output more creative"
        )

        similarity_threshold = st.slider(
            "Similarity Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.05,
            help="Minimum similarity score for retrieved documents"
        )

    st.markdown("---")

    # System Actions
    st.markdown("### 🔨 System Actions")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 Reinitialize System", use_container_width=True):
            st.session_state.vector_store = None
            st.session_state.knowledge_graph = None
            st.session_state.rag_pipeline = None
            initialize_components()
            st.success("✅ System reinitialized!")

    with col2:
        if st.button("🗑️ Clear All Data", use_container_width=True):
            if st.session_state.vector_store:
                st.session_state.vector_store.delete_collection()
            if st.session_state.knowledge_graph:
                st.session_state.knowledge_graph.clear_graph()
            st.session_state.documents_processed = False
            st.session_state.chat_history = []
            st.success("✅ All data cleared!")

    st.markdown("---")

    # System Information
    st.markdown("### ℹ️ System Information")

    info = {
        "Vector Store": "ChromaDB",
        "Knowledge Graph": "Neo4j",
        "LLM": "GPT-4o-mini",
        "Embedding Model": "sentence-transformers/all-MiniLM-L6-v2",
        "Framework": "LangChain + Streamlit",
    }

    for key, value in info.items():
        st.text(f"{key}: {value}")


def main():
    """Main application function."""
    # Initialize session state
    init_session_state()

    # Render header
    render_header()

    # Initialize components
    if not st.session_state.rag_pipeline:
        if not initialize_components():
            st.stop()

    # Render sidebar and get selected page
    selected_page = render_sidebar()

    # Render selected page
    if selected_page == "Chat":
        render_chat_page()
    elif selected_page == "Documents":
        render_documents_page()
    elif selected_page == "Analytics":
        render_analytics_page()
    elif selected_page == "Settings":
        render_settings_page()


if __name__ == "__main__":
    main()
