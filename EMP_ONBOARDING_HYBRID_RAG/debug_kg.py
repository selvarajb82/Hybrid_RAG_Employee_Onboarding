"""
Debug script to check Neo4j knowledge graph data
Run this to see what entities and relationships exist
"""

from knowledge_graph import KnowledgeGraph
import os
from dotenv import load_dotenv

load_dotenv()

# Connect to Neo4j
kg = KnowledgeGraph(
    uri=os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
    user=os.getenv('NEO4J_USER', 'neo4j'),
    password=os.getenv('NEO4J_PASSWORD', 'onboarding123')
)

print("=" * 60)
print("KNOWLEDGE GRAPH DEBUG")
print("=" * 60)

# Get statistics
stats = kg.get_graph_statistics()
print("\n📊 Graph Statistics:")
print(f"  Total Nodes: {stats.get('total_nodes', 0)}")
print(f"  Total Relationships: {stats.get('total_relationships', 0)}")
print(f"\n  Nodes by Type:")
for node_type, count in stats.get('nodes_by_type', {}).items():
    print(f"    - {node_type}: {count}")

# Test query
print("\n" + "=" * 60)
print("🔍 Testing Query: 'IT'")
print("=" * 60)

results = kg.query_graph("IT", limit=5)
print(f"\nFound {len(results)} results\n")

for i, result in enumerate(results, 1):
    node = result.get('node', {})
    labels = result.get('labels', [])
    relationships = result.get('relationships', [])
    
    print(f"{i}. Node: {node.get('name', 'Unknown')}")
    print(f"   Labels: {', '.join(labels)}")
    print(f"   Relationships: {len(relationships)}")
    
    if relationships:
        for rel in relationships[:3]:
            rel_type = rel.get('type', 'UNKNOWN')
            rel_node = rel.get('node', {})
            print(f"     - {rel_type} → {rel_node.get('name', 'Unknown')}")
    print()

# Try another query
print("=" * 60)
print("🔍 Testing Query: 'Mike Rodriguez'")
print("=" * 60)

results = kg.query_graph("Mike Rodriguez", limit=5)
print(f"\nFound {len(results)} results\n")

for i, result in enumerate(results, 1):
    node = result.get('node', {})
    labels = result.get('labels', [])
    relationships = result.get('relationships', [])
    
    print(f"{i}. Node: {node.get('name', 'Unknown')}")
    print(f"   Labels: {', '.join(labels)}")
    if relationships:
        for rel in relationships[:5]:
            rel_type = rel.get('type', 'UNKNOWN')
            rel_node = rel.get('node', {})
            print(f"     - {rel_type} → {rel_node.get('name', 'Unknown')}")
    print()

# Get sample entities directly
print("=" * 60)
print("🔍 Getting All Person Entities")
print("=" * 60)

with kg.driver.session() as session:
    result = session.run("MATCH (p:Person) RETURN p.name as name LIMIT 10")
    people = [record['name'] for record in result]
    print(f"\nFound {len(people)} people:")
    for person in people:
        print(f"  - {person}")

print("\n" + "=" * 60)
print("🔍 Getting All Tool Entities")
print("=" * 60)

with kg.driver.session() as session:
    result = session.run("MATCH (t:Tool) RETURN t.name as name LIMIT 10")
    tools = [record['name'] for record in result]
    print(f"\nFound {len(tools)} tools:")
    for tool in tools:
        print(f"  - {tool}")

kg.close()
print("\n✅ Debug complete!")
