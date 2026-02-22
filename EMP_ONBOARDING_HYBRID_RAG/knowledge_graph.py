"""
LLM-Powered Knowledge Graph Extractor
Production-grade entity and relationship extraction using GPT-4
"""

import json
import logging
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
from langchain.schema import Document
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class KnowledgeGraph:
    """LLM-powered knowledge graph for employee onboarding."""
    
    def __init__(self, uri: str, user: str, password: str, openai_api_key: str = None):
        """Initialize Neo4j connection and LLM."""
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.enable_kg = True
        
        # Initialize LLM for extraction
        import os
        api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0,
            api_key=api_key
        )
        
        logger.info("Successfully connected to Neo4j and initialized LLM")
        self._create_indexes()
    
    def _create_indexes(self):
        """Create indexes."""
        with self.driver.session() as session:
            try:
                session.run("CREATE INDEX entity_name_idx IF NOT EXISTS FOR (n) ON (n.name)")
            except Exception as e:
                logger.debug(f"Index note: {e}")
    
    def close(self):
        """Close connection."""
        self.driver.close()
        logger.info("Closed Neo4j connection")
    
    def clear_graph(self):
        """Clear all data."""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        logger.info("Cleared knowledge graph")
    
    def add_document_node(self, doc: Document, doc_id: str):
        """Add document node."""
        pass
    
    def extract_and_add_entities(self, doc: Document, doc_id: str):
        """
        MAIN EXTRACTION METHOD - Uses LLM to extract entities and relationships
        """
        text = doc.page_content
        
        # Skip if text is too short
        if len(text) < 100:
            logger.info("Text too short, skipping extraction")
            return
        
        # Use LLM to extract structured data
        extraction_result = self._llm_extract(text)
        
        if extraction_result:
            entities = extraction_result.get('entities', [])
            relationships = extraction_result.get('relationships', [])
            
            # Store in Neo4j
            self._store_in_neo4j(entities, relationships)
            
            logger.info(f"Extracted {len(entities)} entities and {len(relationships)} relationships")
        else:
            logger.warning("LLM extraction returned no results")
    
    def _llm_extract(self, text: str) -> Optional[Dict]:
        """Use LLM to extract entities and relationships from text."""
        
        # Create extraction prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at extracting structured information from employee onboarding documents.

Extract the following from the text:

1. ENTITIES - People, Teams, Tools, Technologies, Roles, Benefits, Locations
   Format: {{"name": "entity name", "type": "Person|Team|Tool|Technology|Role|Benefit|Location"}}

2. RELATIONSHIPS - Connections between entities
   Format: {{"source": "entity A", "target": "entity B", "type": "REPORTS_TO|MANAGES|HAS_ROLE|USES|WORKS_IN|PART_OF"}}

IMPORTANT RULES:
- For people: Extract full names (e.g., "David Martinez", "Sarah Chen")
- For roles: Extract job titles (e.g., "CEO", "IT Manager", "Senior Engineer")
- For teams: Extract team names (e.g., "Engineering Team", "DevOps Team")
- For tools: Extract software names (e.g., "Slack", "GitHub", "Jira")
- For relationships:
  * REPORTS_TO: X reports to Y
  * MANAGES: X manages Y (person or team)
  * HAS_ROLE: Person has a role/title
  * USES: Team/Person uses a tool
  * WORKS_IN: Person works in location
  * PART_OF: Team is part of larger organization

Return ONLY valid JSON in this exact format:
{{
  "entities": [
    {{"name": "David Martinez", "type": "Person"}},
    {{"name": "CEO", "type": "Role"}},
    {{"name": "Engineering Team", "type": "Team"}}
  ],
  "relationships": [
    {{"source": "David Martinez", "target": "CEO", "type": "HAS_ROLE"}},
    {{"source": "Jennifer Lee", "target": "David Martinez", "type": "REPORTS_TO"}}
  ]
}}

Do NOT include any markdown, code blocks, or explanations. ONLY return the JSON object."""),
            ("user", "Extract entities and relationships from this text:\n\n{text}")
        ])
        
        try:
            # Truncate text if too long (max 3000 chars for efficiency)
            text_chunk = text[:3000] if len(text) > 3000 else text
            
            # Get LLM response
            chain = prompt | self.llm
            response = chain.invoke({"text": text_chunk})
            
            # Parse JSON response
            content = response.content.strip()
            
            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            
            # Parse JSON
            result = json.loads(content)
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"Raw response: {response.content[:500]}")
            return None
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            return None
    
    def _store_in_neo4j(self, entities: List[Dict], relationships: List[Dict]):
        """Store entities and relationships in Neo4j."""
        with self.driver.session() as session:
            # Create entities
            entity_count = 0
            for entity in entities:
                if not entity.get('name') or not entity.get('type'):
                    continue
                    
                try:
                    query = f"""
                    MERGE (n:{entity['type']} {{name: $name}})
                    SET n.type = $type
                    """
                    session.run(query, name=entity['name'], type=entity['type'])
                    entity_count += 1
                except Exception as e:
                    logger.debug(f"Entity creation: {e}")
            
            # Create relationships
            rel_count = 0
            for rel in relationships:
                if not rel.get('source') or not rel.get('target') or not rel.get('type'):
                    continue
                    
                try:
                    query = f"""
                    MERGE (source {{name: $source}})
                    MERGE (target {{name: $target}})
                    MERGE (source)-[r:{rel['type']}]->(target)
                    """
                    session.run(query, source=rel['source'], target=rel['target'])
                    rel_count += 1
                except Exception as e:
                    logger.debug(f"Relationship creation: {e}")
            
            logger.debug(f"Stored {entity_count} entities and {rel_count} relationships in Neo4j")
    
    def create_relationships(self, text: str, doc_id: str):
        """Legacy method - extraction already done."""
        pass
    
    def query_graph(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Query the graph."""
        with self.driver.session() as session:
            cypher = """
            MATCH (n)
            WHERE toLower(n.name) CONTAINS toLower($term)
            OPTIONAL MATCH (n)-[r]-(related)
            RETURN n, labels(n) as labels,
                   collect(distinct {type: type(r), node: properties(related), labels: labels(related)}) as rels
            LIMIT $limit
            """
            
            result = session.run(cypher, term=query, limit=limit)
            
            results = []
            for record in result:
                node = record['n']
                results.append({
                    'node': dict(node) if node else {},
                    'labels': list(record['labels']) if record['labels'] else [],
                    'relationships': [
                        {'type': r['type'], 'node': r['node'], 'labels': r['labels']}
                        for r in record['rels'] if r.get('type')
                    ]
                })
            
            return results
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """Get statistics."""
        with self.driver.session() as session:
            # Total nodes
            result = session.run("MATCH (n) RETURN count(n) as count")
            total_nodes = result.single()['count']
            
            # Total relationships  
            result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
            total_rels = result.single()['count']
            
            # Nodes by type
            result = session.run("""
                MATCH (n)
                WITH labels(n)[0] as type, count(n) as count
                WHERE type IS NOT NULL
                RETURN type, count
                ORDER BY count DESC
            """)
            nodes_by_type = {r['type']: r['count'] for r in result}
            
            return {
                'total_nodes': total_nodes,
                'total_relationships': total_rels,
                'nodes_by_type': nodes_by_type
            }
    
    def get_related_documents(self, entity_name: str) -> List[str]:
        """Get related documents."""
        return []
    
    def visualize_subgraph(self, entity_name: str, depth: int = 2) -> Dict[str, Any]:
        """
        Visualize subgraph around an entity.
        Returns nodes and edges for visualization.
        """
        with self.driver.session() as session:
            # Query to get subgraph around entity
            query = """
            MATCH path = (start)-[*1..%d]-(connected)
            WHERE toLower(start.name) CONTAINS toLower($entity_name)
            WITH nodes(path) as all_nodes, relationships(path) as all_rels
            UNWIND all_nodes as node
            WITH collect(DISTINCT node) as unique_nodes, all_rels
            UNWIND all_rels as rel
            WITH unique_nodes, collect(DISTINCT rel) as unique_rels
            RETURN unique_nodes, unique_rels
            """ % depth
            
            try:
                result = session.run(query, entity_name=entity_name)
                record = result.single()
                
                if not record:
                    return {'nodes': [], 'edges': []}
                
                # Extract nodes
                nodes = []
                node_ids = set()
                for node in record['unique_nodes']:
                    node_id = node.element_id
                    if node_id not in node_ids:
                        node_ids.add(node_id)
                        nodes.append({
                            'id': node_id,
                            'name': node.get('name', 'Unknown'),
                            'type': node.get('type', 'Unknown'),
                            'labels': list(node.labels) if hasattr(node, 'labels') else []
                        })
                
                # Extract edges
                edges = []
                for rel in record['unique_rels']:
                    edges.append({
                        'source': rel.start_node.element_id,
                        'target': rel.end_node.element_id,
                        'type': rel.type,
                        'id': rel.element_id
                    })
                
                return {
                    'nodes': nodes,
                    'edges': edges
                }
                
            except Exception as e:
                logger.error(f"Subgraph visualization failed: {e}")
                return {'nodes': [], 'edges': []}