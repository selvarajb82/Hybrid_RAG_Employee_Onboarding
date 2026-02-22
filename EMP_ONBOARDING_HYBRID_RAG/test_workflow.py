"""
SIMULATE DOCUMENT UPLOAD - Test the exact workflow
"""

import sys
import os
from dotenv import load_dotenv

load_dotenv()

print("="*80)
print("SIMULATING DOCUMENT UPLOAD WORKFLOW")
print("="*80)

# Import the actual modules
try:
    from knowledge_graph_v2 import KnowledgeGraph
    print("✅ Imported KnowledgeGraph from knowledge_graph_v2")
except ImportError as e:
    print(f"❌ Failed to import: {e}")
    print("Make sure knowledge_graph_v2.py is in the current directory")
    sys.exit(1)

# Initialize KG
print("\n[STEP 1] Initializing Knowledge Graph...")
kg = KnowledgeGraph(
    uri=os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
    user=os.getenv('NEO4J_USER', 'neo4j'),
    password=os.getenv('NEO4J_PASSWORD', 'onboarding123')
)

# Clear database
print("\n[STEP 2] Clearing database...")
kg.clear_graph()

# Create a mock document
print("\n[STEP 3] Creating mock document...")

sample_text = """
# Company Team Directory

## Executive Leadership

**CEO - David Martinez**
- Email: david.martinez@company.com
- Phone: ext. 1000
- Reports to: Board of Directors
- Location: New York Office

**CTO - Robert Chen**
- Email: robert.chen@company.com
- Phone: ext. 1002
- Reports to: CEO
- Location: San Francisco Office

**Senior Engineering Manager - James Wilson**
- Email: james.wilson@company.com
- Phone: ext. 2000
- Reports to: CTO
- Manages: DevOps Team, Platform Team
- Location: San Francisco Office
"""

print(f"✅ Mock document created ({len(sample_text)} chars)")

# Simulate what rag_pipeline does
print("\n[STEP 4] Simulating rag_pipeline workflow...")

# Create a mock Document object
class MockDocument:
    def __init__(self, content):
        self.page_content = content
        self.metadata = {'source': 'test.txt', 'category': 'test'}

doc = MockDocument(sample_text)
doc_id = "test_doc_123"

print("   4a. Calling add_document_node()...")
kg.add_document_node(doc, doc_id)

print("   4b. Calling extract_and_add_entities()...")
kg.extract_and_add_entities(doc, doc_id)

print("   4c. Calling create_relationships()...")
kg.create_relationships(doc.page_content, doc_id)

# Check what was created
print("\n[STEP 5] Checking Neo4j database...")
stats = kg.get_graph_statistics()

print(f"\n📊 Statistics:")
print(f"   Total nodes: {stats['total_nodes']}")
print(f"   Total relationships: {stats['total_relationships']}")
print(f"   Nodes by type: {stats['nodes_by_type']}")

# Query for specific people
print("\n[STEP 6] Querying for specific people...")
for person_name in ['David Martinez', 'Robert Chen', 'James Wilson']:
    results = kg.query_graph(person_name, limit=1)
    if results:
        print(f"✅ Found: {person_name}")
        node = results[0]['node']
        rels = results[0]['relationships']
        print(f"   Node data: {node}")
        print(f"   Relationships: {len(rels)}")
        for rel in rels[:3]:
            if rel.get('type'):
                print(f"      - {rel['type']} → {rel.get('node', {}).get('name', 'Unknown')}")
    else:
        print(f"❌ NOT FOUND: {person_name}")

# Verify in Neo4j directly
print("\n[STEP 7] Direct Neo4j verification...")
with kg.driver.session() as session:
    # Check Person nodes
    result = session.run("MATCH (p:Person) RETURN p.name as name")
    people = [r['name'] for r in result]
    print(f"✅ Person nodes in Neo4j: {people}")
    
    # Check all relationships
    result = session.run("""
        MATCH (a)-[r]->(b)
        RETURN a.name as source, type(r) as rel, b.name as target
        LIMIT 20
    """)
    rels = list(result)
    print(f"\n✅ Relationships in Neo4j ({len(rels)} total):")
    for rel in rels[:10]:
        print(f"   {rel['source']} --[{rel['rel']}]--> {rel['target']}")

kg.close()

print("\n" + "="*80)
print("SIMULATION COMPLETE")
print("="*80)
print("\nIf you see people and relationships above, the code WORKS!")
print("If Neo4j is empty, there's a bug in the extraction logic.")
