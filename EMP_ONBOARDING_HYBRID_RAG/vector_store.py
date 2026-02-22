"""
Vector Store Module
Handles ChromaDB operations for vector similarity search.
"""

import os
from typing import List, Dict, Any, Optional
import logging

import chromadb
from chromadb.config import Settings
from langchain.schema import Document
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStore:
    """Manages vector storage and retrieval using ChromaDB."""
    
    def __init__(
        self,
        collection_name: str = "onboarding_docs",
        persist_directory: str = "./chroma_db",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        host: Optional[str] = None,
        port: Optional[int] = None,
    ):
        """
        Initialize the vector store.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist ChromaDB data (if using persistent client)
            embedding_model: HuggingFace embedding model name
            host: ChromaDB server host (for client-server mode)
            port: ChromaDB server port (for client-server mode)
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.embedding_model_name = embedding_model
        
        # Initialize embeddings
        logger.info(f"Loading embedding model: {embedding_model}")
        self.embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Initialize ChromaDB client
        if host and port:
            # Client-server mode (for Docker)
            logger.info(f"Connecting to ChromaDB at {host}:{port}")
            self.client = chromadb.HttpClient(
                host=host,
                port=port,
                settings=Settings(anonymized_telemetry=False)
            )
        else:
            # Persistent local mode
            logger.info(f"Using persistent ChromaDB at {persist_directory}")
            os.makedirs(persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(
                path=persist_directory,
                settings=Settings(anonymized_telemetry=False)
            )
        
        # Initialize or get collection
        self.collection = None
        self.vectorstore = None
        self._initialize_collection()
    
    def _initialize_collection(self):
        """Initialize or get existing collection."""
        try:
            # Try to get existing collection
            self.collection = self.client.get_collection(name=self.collection_name)
            logger.info(f"Loaded existing collection: {self.collection_name}")
            
            # Initialize vectorstore wrapper
            self.vectorstore = Chroma(
                client=self.client,
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
            )
        except Exception as e:
            logger.info(f"Creating new collection: {self.collection_name}")
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            
            self.vectorstore = Chroma(
                client=self.client,
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
            )
    
    def add_documents(self, documents: List[Document]) -> List[str]:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of Document objects to add
            
        Returns:
            List of document IDs
        """
        if not documents:
            logger.warning("No documents to add")
            return []
        
        logger.info(f"Adding {len(documents)} documents to vector store")
        
        try:
            # Add documents using LangChain wrapper
            ids = self.vectorstore.add_documents(documents)
            logger.info(f"Successfully added {len(ids)} documents")
            return ids
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise
    
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None,
        score_threshold: Optional[float] = None,
    ) -> List[Document]:
        """
        Perform similarity search.
        
        Args:
            query: Query string
            k: Number of results to return
            filter_dict: Metadata filters
            score_threshold: Minimum similarity score
            
        Returns:
            List of Document objects
        """
        logger.info(f"Performing similarity search for: {query[:50]}...")
        
        try:
            if score_threshold:
                # Search with score threshold
                results = self.vectorstore.similarity_search_with_relevance_scores(
                    query=query,
                    k=k,
                    filter=filter_dict,
                )
                # Filter by threshold
                filtered_results = [
                    doc for doc, score in results if score >= score_threshold
                ]
                return filtered_results
            else:
                # Regular search
                results = self.vectorstore.similarity_search(
                    query=query,
                    k=k,
                    filter=filter_dict,
                )
                return results
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def similarity_search_with_scores(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None,
    ) -> List[tuple[Document, float]]:
        """
        Perform similarity search and return documents with scores.
        
        Args:
            query: Query string
            k: Number of results to return
            filter_dict: Metadata filters
            
        Returns:
            List of (Document, score) tuples
        """
        logger.info(f"Performing similarity search with scores for: {query[:50]}...")
        
        try:
            results = self.vectorstore.similarity_search_with_relevance_scores(
                query=query,
                k=k,
                filter=filter_dict,
            )
            return results
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def delete_collection(self):
        """Delete the entire collection."""
        try:
            self.client.delete_collection(name=self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
            self._initialize_collection()
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            count = self.collection.count()
            return {
                "name": self.collection_name,
                "document_count": count,
                "embedding_model": self.embedding_model_name,
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}
    
    def get_all_documents(self) -> List[Document]:
        """Retrieve all documents from the collection."""
        try:
            # Get all items from collection
            results = self.collection.get()
            
            # Convert to Document objects
            documents = []
            for i in range(len(results['ids'])):
                doc = Document(
                    page_content=results['documents'][i],
                    metadata=results['metadatas'][i] if results['metadatas'] else {}
                )
                documents.append(doc)
            
            return documents
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []
    
    def hybrid_search(
        self,
        query: str,
        k: int = 5,
        keyword_weight: float = 0.3,
        semantic_weight: float = 0.7,
    ) -> List[Document]:
        """
        Perform hybrid search combining keyword and semantic search.
        
        Args:
            query: Query string
            k: Number of results to return
            keyword_weight: Weight for keyword matching
            semantic_weight: Weight for semantic similarity
            
        Returns:
            List of Document objects
        """
        # Get semantic search results
        semantic_results = self.similarity_search_with_scores(query, k=k*2)
        
        # Get all documents for keyword search
        all_docs = self.get_all_documents()
        
        # Simple keyword scoring
        keyword_scores = {}
        query_terms = set(query.lower().split())
        
        for doc in all_docs:
            doc_text = doc.page_content.lower()
            doc_terms = set(doc_text.split())
            
            # Calculate keyword overlap
            overlap = len(query_terms.intersection(doc_terms))
            keyword_score = overlap / max(len(query_terms), 1)
            
            doc_id = doc.metadata.get('chunk_id', hash(doc.page_content))
            keyword_scores[doc_id] = keyword_score
        
        # Combine scores
        combined_scores = {}
        for doc, semantic_score in semantic_results:
            doc_id = doc.metadata.get('chunk_id', hash(doc.page_content))
            keyword_score = keyword_scores.get(doc_id, 0)
            
            combined_score = (
                semantic_weight * semantic_score +
                keyword_weight * keyword_score
            )
            combined_scores[doc_id] = (doc, combined_score)
        
        # Sort by combined score and return top k
        sorted_results = sorted(
            combined_scores.values(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [doc for doc, score in sorted_results[:k]]


def create_embeddings(texts: List[str], model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> List[List[float]]:
    """
    Create embeddings for a list of texts.
    
    Args:
        texts: List of text strings
        model_name: Name of the embedding model
        
    Returns:
        List of embedding vectors
    """
    model = SentenceTransformer(model_name)
    embeddings = model.encode(texts, normalize_embeddings=True)
    return embeddings.tolist()
