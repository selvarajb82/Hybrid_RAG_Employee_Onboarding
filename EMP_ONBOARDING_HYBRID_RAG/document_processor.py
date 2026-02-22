"""
Document Processor Module
Handles document parsing, chunking, and preprocessing for the RAG system.
"""

import os
import re
from typing import List, Dict, Any
from pathlib import Path
import logging

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import pypdf
from docx import Document as DocxDocument
import pdfplumber

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process various document types and prepare them for the RAG pipeline."""
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separators: List[str] = None
    ):
        """
        Initialize the document processor.
        
        Args:
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            separators: List of separators for text splitting
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Default separators optimized for onboarding documents
        self.separators = separators or [
            "\n\n\n",  # Section breaks
            "\n\n",    # Paragraph breaks
            "\n",      # Line breaks
            ". ",      # Sentence breaks
            " ",       # Word breaks
            ""
        ]
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=self.separators,
            length_function=len,
        )
    
    def process_file(self, file_path: str) -> List[Document]:
        """
        Process a file and return chunked documents.
        
        Args:
            file_path: Path to the file
            
        Returns:
            List of Document objects
        """
        file_extension = Path(file_path).suffix.lower()
        
        # Extract text based on file type
        if file_extension == '.pdf':
            text = self._extract_pdf_text(file_path)
        elif file_extension == '.docx':
            text = self._extract_docx_text(file_path)
        elif file_extension == '.txt':
            text = self._extract_txt_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        # Create metadata
        metadata = {
            "source": os.path.basename(file_path),
            "file_path": file_path,
            "file_type": file_extension,
        }
        
        # Add document-specific metadata
        metadata.update(self._extract_metadata(text, file_path))
        
        # Create chunks
        documents = self._create_chunks(text, metadata)
        
        logger.info(f"Processed {file_path}: {len(documents)} chunks created")
        return documents
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file using pdfplumber for better formatting."""
        text = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        # Clean the text
                        page_text = self._clean_text(page_text)
                        text.append(f"[Page {page_num}]\n{page_text}")
        except Exception as e:
            logger.warning(f"pdfplumber failed, falling back to pypdf: {e}")
            # Fallback to pypdf
            with open(file_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        page_text = self._clean_text(page_text)
                        text.append(f"[Page {page_num}]\n{page_text}")
        
        return "\n\n".join(text)
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        doc = DocxDocument(file_path)
        paragraphs = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    paragraphs.append(row_text)
        
        text = "\n\n".join(paragraphs)
        return self._clean_text(text)
    
    def _extract_txt_text(self, file_path: str) -> str:
        """Extract text from TXT file."""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            text = file.read()
        return self._clean_text(text)
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,;:!?\-\'\"\(\)\[\]\/]', '', text)
        
        # Normalize line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        return text.strip()
    
    def _extract_metadata(self, text: str, file_path: str) -> Dict[str, Any]:
        """Extract metadata from document text."""
        metadata = {}
        
        # Try to extract document title (first line or heading)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if len(line) > 10 and len(line) < 100:
                metadata['title'] = line
                break
        
        # Detect document category based on keywords
        categories = {
            'benefits': ['benefit', 'insurance', 'health', '401k', 'retirement', 'pto'],
            'policies': ['policy', 'procedure', 'guideline', 'code of conduct'],
            'tech_stack': ['technology', 'tools', 'software', 'development', 'engineering'],
            'onboarding': ['onboarding', 'orientation', 'welcome', 'getting started'],
            'culture': ['culture', 'values', 'mission', 'vision'],
        }
        
        text_lower = text.lower()
        for category, keywords in categories.items():
            if any(keyword in text_lower for keyword in keywords):
                metadata['category'] = category
                break
        
        # Count approximate words
        metadata['word_count'] = len(text.split())
        
        return metadata
    
    def _create_chunks(self, text: str, base_metadata: Dict[str, Any]) -> List[Document]:
        """Create overlapping chunks from text."""
        chunks = self.text_splitter.split_text(text)
        
        documents = []
        for i, chunk in enumerate(chunks):
            # Create metadata for this chunk
            chunk_metadata = base_metadata.copy()
            chunk_metadata.update({
                'chunk_id': i,
                'total_chunks': len(chunks),
                'chunk_size': len(chunk),
            })
            
            documents.append(Document(
                page_content=chunk,
                metadata=chunk_metadata
            ))
        
        return documents
    
    def process_directory(self, directory_path: str) -> List[Document]:
        """
        Process all supported files in a directory.
        
        Args:
            directory_path: Path to directory containing documents
            
        Returns:
            List of all Document objects
        """
        supported_extensions = ['.pdf', '.docx', '.txt']
        all_documents = []
        
        directory = Path(directory_path)
        for file_path in directory.rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    documents = self.process_file(str(file_path))
                    all_documents.extend(documents)
                except Exception as e:
                    logger.error(f"Error processing {file_path}: {e}")
        
        logger.info(f"Processed {len(all_documents)} total chunks from directory")
        return all_documents


def extract_entities_and_relationships(text: str) -> Dict[str, List[Dict[str, str]]]:
    """
    Extract entities and relationships for knowledge graph construction.
    This is a simple rule-based approach; can be enhanced with NER models.
    
    Args:
        text: Text to extract entities from
        
    Returns:
        Dictionary with entities and relationships
    """
    entities = []
    relationships = []
    
    # Simple patterns for IT onboarding entities
    patterns = {
        'person': r'\b([A-Z][a-z]+ [A-Z][a-z]+)\b',
        'team': r'\b(Engineering|HR|Finance|Marketing|Sales|Product|Design) [Tt]eam\b',
        'tool': r'\b(Slack|Jira|GitHub|Confluence|VS Code|IntelliJ|Docker|AWS|Azure)\b',
        'policy': r'\b([A-Z][a-z]+ [Pp]olicy)\b',
        'benefit': r'\b(health insurance|dental|vision|401k|PTO|vacation)\b',
    }
    
    for entity_type, pattern in patterns.items():
        matches = re.finditer(pattern, text)
        for match in matches:
            entities.append({
                'text': match.group(1) if match.lastindex else match.group(0),
                'type': entity_type,
                'start': match.start(),
                'end': match.end(),
            })
    
    # Extract simple relationships (can be enhanced)
    relationship_patterns = [
        (r'(.+) is (?:the |a )?(.+) for (.+)', ['subject', 'relation', 'object']),
        (r'(.+) manages (.+)', ['subject', 'MANAGES', 'object']),
        (r'(.+) reports to (.+)', ['subject', 'REPORTS_TO', 'object']),
    ]
    
    for pattern, labels in relationship_patterns:
        matches = re.finditer(pattern, text)
        for match in matches:
            if len(match.groups()) >= 3:
                relationships.append({
                    'subject': match.group(1).strip(),
                    'relation': match.group(2).strip() if 'relation' in labels else labels[1],
                    'object': match.group(3).strip(),
                })
    
    return {
        'entities': entities,
        'relationships': relationships,
    }
