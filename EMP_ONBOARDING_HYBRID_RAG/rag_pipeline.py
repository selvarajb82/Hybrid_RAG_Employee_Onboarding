"""
RAG Pipeline Module
Orchestrates the complete RAG workflow with advanced features.
"""

import os
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

from langchain.schema import Document
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from langchain.chains import LLMChain
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser

from vector_store import VectorStore
from knowledge_graph import KnowledgeGraph
from document_processor import DocumentProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGPipeline:
    """Advanced RAG pipeline with hybrid search and knowledge graph integration."""
    
    def __init__(
        self,
        openai_api_key: str,
        vector_store: VectorStore,
        knowledge_graph: Optional[KnowledgeGraph] = None,
        model_name: str = "gpt-4o-mini",
        temperature: float = 0.7,
        enable_query_expansion: bool = True,
        enable_kg: bool = True,
    ):
        """
        Initialize the RAG pipeline.
        
        Args:
            openai_api_key: OpenAI API key
            vector_store: VectorStore instance
            knowledge_graph: KnowledgeGraph instance
            model_name: LLM model name
            temperature: LLM temperature
            enable_query_expansion: Enable query expansion
            enable_kg: Enable knowledge graph integration
        """
        self.vector_store = vector_store
        self.knowledge_graph = knowledge_graph
        self.enable_query_expansion = enable_query_expansion
        self.enable_kg = enable_kg and knowledge_graph is not None
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model_name,
            temperature=temperature,
        )
        
        # Create prompts
        self._create_prompts()
        
        logger.info(f"RAG Pipeline initialized with model: {model_name}")
    
    def _create_prompts(self):
        """Create prompt templates for various tasks."""
        
        # System prompt for the main RAG chain
        self.system_prompt = """You are an expert HR assistant helping new employees at an IT company. 
Your role is to provide accurate, helpful information about company policies, benefits, tools, and onboarding procedures.

Guidelines:
- Provide clear, concise answers based on the provided context from both documents and knowledge graph
- If information is not in the context, say so honestly
- Include relevant details like policies, procedures, or contact information
- Be friendly and welcoming, as you're helping new employees
- Reference specific documents, people, or entities when possible
- If uncertain, encourage the employee to contact HR directly

Context from company documents:
{context}

Related entities and relationships from knowledge graph:
{kg_context}

Chat History:
{chat_history}

Employee Question: {question}

Your helpful response:"""
        
        # Query expansion prompt
        self.query_expansion_prompt = """Given the following question about employee onboarding, 
generate 3 alternative phrasings or related questions that would help find relevant information.
Focus on synonyms, different perspectives, and related concepts.

Original Question: {question}

Alternative Questions (one per line):"""
        
        # Answer synthesis prompt
        self.synthesis_prompt = """Based on the following information from multiple sources, 
provide a comprehensive answer to the employee's question.

Question: {question}

Information from Vector Search:
{vector_results}

Information from Knowledge Graph:
{kg_results}

Synthesized Answer:"""
        
        # Create LangChain prompts
        self.rag_prompt = ChatPromptTemplate.from_template(self.system_prompt)
        self.expansion_prompt = PromptTemplate.from_template(self.query_expansion_prompt)
        self.synth_prompt = PromptTemplate.from_template(self.synthesis_prompt)
    
    def expand_query(self, query: str) -> List[str]:
        """
        Expand query into multiple variations for better retrieval.
        
        Args:
            query: Original query
            
        Returns:
            List of query variations
        """
        if not self.enable_query_expansion:
            return [query]
        
        try:
            chain = self.expansion_prompt | self.llm | StrOutputParser()
            result = chain.invoke({"question": query})
            
            # Parse the result
            expanded_queries = [query]  # Always include original
            for line in result.strip().split('\n'):
                line = line.strip()
                # Remove numbering and clean up
                line = line.lstrip('0123456789.-) ')
                if line and len(line) > 5:
                    expanded_queries.append(line)
            
            logger.info(f"Expanded query into {len(expanded_queries)} variations")
            return expanded_queries[:4]  # Limit to 4 total queries
            
        except Exception as e:
            logger.error(f"Query expansion failed: {e}")
            return [query]
    
    def retrieve_from_vector_store(
        self,
        query: str,
        k: int = 5,
        use_hybrid: bool = True,
    ) -> List[Document]:
        """
        Retrieve documents from vector store.
        
        Args:
            query: Query string
            k: Number of results
            use_hybrid: Use hybrid search
            
        Returns:
            List of Documents
        """
        try:
            if use_hybrid:
                results = self.vector_store.hybrid_search(query, k=k)
            else:
                results = self.vector_store.similarity_search(query, k=k)
            
            logger.info(f"Retrieved {len(results)} documents from vector store")
            return results
            
        except Exception as e:
            logger.error(f"Vector retrieval failed: {e}")
            return []
    
    def retrieve_from_knowledge_graph(
        self,
        query: str,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve information from knowledge graph.
        
        Args:
            query: Query string
            limit: Maximum results
            
        Returns:
            List of graph query results
        """
        if not self.enable_kg or not self.knowledge_graph:
            return []
        
        try:
            # Extract key terms from query for better matching
            # Remove common question words and focus on entities
            import re
            
            # Remove question words
            cleaned_query = re.sub(r'\b(who|what|where|when|why|how|is|are|do|does|can|could|should|would|i|me|my)\b', '', query, flags=re.IGNORECASE)
            
            # Extract capitalized words (likely entities) and important nouns
            words = cleaned_query.split()
            keywords = []
            
            # Capitalize important words for entity matching
            for word in words:
                word = word.strip('?,.')
                if len(word) > 2:  # Skip short words
                    keywords.append(word)
            
            # Try searching with different keyword combinations
            all_results = []
            seen_nodes = set()
            
            # Try full keywords first
            if keywords:
                query_term = ' '.join(keywords[:3])  # Use first 3 keywords
                results = self.knowledge_graph.query_graph(query_term, limit=limit)
                for r in results:
                    node_name = r.get('node', {}).get('name', '')
                    if node_name and node_name not in seen_nodes:
                        seen_nodes.add(node_name)
                        all_results.append(r)
            
            # Try individual keywords if we don't have enough results
            if len(all_results) < 2 and keywords:
                for keyword in keywords[:5]:  # Try first 5 keywords
                    if len(all_results) >= limit:
                        break
                    results = self.knowledge_graph.query_graph(keyword, limit=2)
                    for r in results:
                        node_name = r.get('node', {}).get('name', '')
                        if node_name and node_name not in seen_nodes:
                            seen_nodes.add(node_name)
                            all_results.append(r)
            
            logger.info(f"Retrieved {len(all_results)} results from knowledge graph")
            return all_results[:limit]
            
        except Exception as e:
            logger.error(f"Knowledge graph retrieval failed: {e}")
            return []
    
    def rerank_documents(
        self,
        query: str,
        documents: List[Document],
        top_k: int = 5,
    ) -> List[Document]:
        """
        Rerank documents based on relevance to query.
        Simple reranking using LLM scoring.
        
        Args:
            query: Query string
            documents: Documents to rerank
            top_k: Number of top documents to return
            
        Returns:
            Reranked documents
        """
        if len(documents) <= top_k:
            return documents
        
        # For now, return documents as-is
        # Can be enhanced with cross-encoder reranking
        return documents[:top_k]
    
    def format_kg_results(self, kg_results: List[Dict[str, Any]]) -> str:
        """Format knowledge graph results for the prompt."""
        if not kg_results:
            return "No relevant information found in knowledge graph."
        
        formatted = []
        for i, result in enumerate(kg_results[:3], 1):  # Limit to top 3
            node = result.get('node', {})
            relationships = result.get('relationships', [])
            
            node_info = f"{i}. Entity: {node.get('name', 'Unknown')}"
            if relationships:
                rel_info = []
                for rel in relationships[:3]:  # Limit relationships
                    rel_node = rel.get('node', {})
                    rel_type = rel.get('type', 'RELATED_TO')
                    rel_info.append(f"{rel_type} {rel_node.get('name', 'Unknown')}")
                node_info += f"\n   Relationships: {', '.join(rel_info)}"
            
            formatted.append(node_info)
        
        return "\n".join(formatted)
    
    def query(
        self,
        question: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        k: int = 5,
    ) -> Dict[str, Any]:
        """
        Main query method for the RAG pipeline.
        
        Args:
            question: User question
            chat_history: Previous conversation history
            k: Number of documents to retrieve
            
        Returns:
            Dictionary with answer and metadata
        """
        start_time = datetime.now()
        chat_history = chat_history or []
        
        # Step 1: Expand query
        queries = self.expand_query(question)
        logger.info(f"Processing queries: {queries}")
        
        # Step 2: Retrieve from vector store
        all_vector_docs = []
        for q in queries:
            docs = self.retrieve_from_vector_store(q, k=k//len(queries) + 1)
            all_vector_docs.extend(docs)
        
        # Deduplicate documents
        seen_content = set()
        unique_docs = []
        for doc in all_vector_docs:
            content_hash = hash(doc.page_content)
            if content_hash not in seen_content:
                seen_content.add(content_hash)
                unique_docs.append(doc)
        
        vector_docs = unique_docs[:k]
        
        # Step 3: Retrieve from knowledge graph
        kg_results = []
        if self.enable_kg:
            kg_results = self.retrieve_from_knowledge_graph(question, limit=3)
        
        # Step 4: Rerank documents
        reranked_docs = self.rerank_documents(question, vector_docs, top_k=k)
        
        # Step 5: Format context
        context = self._format_documents(reranked_docs)
        kg_context = self.format_kg_results(kg_results)
        
        # Step 6: Format chat history
        history_str = self._format_chat_history(chat_history)
        
        # Step 7: Generate answer
        try:
            chain = self.rag_prompt | self.llm | StrOutputParser()
            
            answer = chain.invoke({
                "context": context,
                "kg_context": kg_context,
                "chat_history": history_str,
                "question": question,
            })
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "answer": answer,
                "sources": self._extract_sources(reranked_docs),
                "source_documents": reranked_docs,
                "kg_results": kg_results,
                "expanded_queries": queries,
                "processing_time": processing_time,
                "timestamp": datetime.now().isoformat(),
            }
            
        except Exception as e:
            logger.error(f"Answer generation failed: {e}")
            return {
                "answer": "I apologize, but I encountered an error processing your question. Please try again or contact HR for assistance.",
                "sources": [],
                "source_documents": [],
                "kg_results": [],
                "expanded_queries": queries,
                "processing_time": 0,
                "error": str(e),
            }
    
    def _format_documents(self, documents: List[Document]) -> str:
        """Format documents for the prompt."""
        if not documents:
            return "No relevant documents found."
        
        formatted = []
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get('source', 'Unknown')
            category = doc.metadata.get('category', 'general')
            content = doc.page_content[:500]  # Limit content length
            
            formatted.append(
                f"[Document {i}] (Source: {source}, Category: {category})\n{content}\n"
            )
        
        return "\n".join(formatted)
    
    def _format_chat_history(self, chat_history: List[Dict[str, str]]) -> str:
        """Format chat history for the prompt."""
        if not chat_history:
            return "No previous conversation."
        
        formatted = []
        for msg in chat_history[-3:]:  # Last 3 exchanges
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            formatted.append(f"{role.capitalize()}: {content}")
        
        return "\n".join(formatted)
    
    def _extract_sources(self, documents: List[Document]) -> List[Dict[str, str]]:
        """Extract source information from documents."""
        sources = []
        seen = set()
        
        for doc in documents:
            source = doc.metadata.get('source', 'Unknown')
            if source not in seen:
                seen.add(source)
                sources.append({
                    'name': source,
                    'category': doc.metadata.get('category', 'general'),
                    'path': doc.metadata.get('file_path', ''),
                })
        
        return sources
    
    def add_documents_to_system(
        self,
        documents: List[Document],
        build_kg: bool = True,
    ) -> Dict[str, Any]:
        """
        Add documents to both vector store and knowledge graph.
        
        Args:
            documents: List of documents to add
            build_kg: Whether to build knowledge graph
            
        Returns:
            Statistics about added documents
        """
        stats = {
            'total_documents': len(documents),
            'vector_store_ids': [],
            'kg_entities': 0,
            'kg_relationships': 0,
        }
        
        # Add to vector store
        try:
            ids = self.vector_store.add_documents(documents)
            stats['vector_store_ids'] = ids
            logger.info(f"Added {len(ids)} documents to vector store")
        except Exception as e:
            logger.error(f"Failed to add documents to vector store: {e}")
        
        # Add to knowledge graph
        if build_kg and self.enable_kg and self.knowledge_graph:
            try:
                for i, doc in enumerate(documents):
                    doc_id = f"doc_{i}_{hash(doc.page_content)}"
                    
                    # Add document node
                    self.knowledge_graph.add_document_node(doc, doc_id)
                    
                    # Extract and add entities
                    self.knowledge_graph.extract_and_add_entities(doc, doc_id)
                    
                    # Extract and add relationships
                    self.knowledge_graph.create_relationships(doc.page_content, doc_id)
                
                # Get updated statistics
                kg_stats = self.knowledge_graph.get_graph_statistics()
                stats['kg_entities'] = kg_stats.get('total_nodes', 0)
                stats['kg_relationships'] = kg_stats.get('total_relationships', 0)
                
                logger.info(f"Added documents to knowledge graph")
            except Exception as e:
                logger.error(f"Failed to add documents to knowledge graph: {e}")
        
        return stats