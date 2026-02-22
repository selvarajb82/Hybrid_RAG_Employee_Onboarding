"""
Clear Neo4j Knowledge Graph and Prepare for Fresh Upload
"""

from knowledge_graph import KnowledgeGraph
import os
from dotenv import load_dotenv

load_dotenv()

print("="*80)
print("CLEARING NEO4J KNOWLEDGE GRAPH")
print("="*80)

kg = KnowledgeGraph(
    uri=os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
    user=os.getenv('NEO4J_USER', 'neo4j'),
    password=os.getenv('NEO4J_PASSWORD', 'onboarding123')
)

# Check current state
print("\n📊 Current State:")
stats = kg.get_graph_statistics()
print(f"   Nodes: {stats.get('total_nodes', 0)}")
print(f"   Relationships: {stats.get('total_relationships', 0)}")

# Clear everything
print("\n🗑️  Clearing all nodes and relationships...")
kg.clear_graph()

# Verify cleared
stats_after = kg.get_graph_statistics()
print(f"\n✅ After clearing:")
print(f"   Nodes: {stats_after.get('total_nodes', 0)}")
print(f"   Relationships: {stats_after.get('total_relationships', 0)}")

kg.close()

print("\n" + "="*80)
print("✅ NEO4J CLEARED!")
print("="*80)
print("\n📋 NEXT STEPS:")
print("1. Make sure you've replaced knowledge_graph.py with the strict version")
print("2. Go to Streamlit → Documents tab")
print("3. Upload all 6 documents:")
print("   - benefits_guide.txt")
print("   - engineering_guide.txt")
print("   - company_policies.txt")
print("   - it_setup_guide.txt")
print("   - team_directory.txt")
print("   - first_week_checklist.txt")
print("4. Check 'Build Knowledge Graph'")
print("5. Click 'Process Documents'")
print("6. Wait for completion")
print("7. Test with: 'Who is Sarah Chen?'")
print("\n✨ You should now see clean, accurate entities!")
