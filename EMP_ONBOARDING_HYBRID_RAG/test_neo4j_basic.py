"""
MINIMAL NEO4J TEST - Step by step debugging
"""

from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

print("="*80)
print("NEO4J BASIC CONNECTIVITY TEST")
print("="*80)

# Step 1: Connect
print("\n[STEP 1] Connecting to Neo4j...")
try:
    driver = GraphDatabase.driver(
        os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
        auth=(os.getenv('NEO4J_USER', 'neo4j'), 
              os.getenv('NEO4J_PASSWORD', 'onboarding123'))
    )
    print("✅ Connected successfully")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    exit(1)

# Step 2: Clear database
print("\n[STEP 2] Clearing database...")
with driver.session() as session:
    result = session.run("MATCH (n) DETACH DELETE n")
    print(f"✅ Database cleared")

# Step 3: Create a simple node
print("\n[STEP 3] Creating test node...")
with driver.session() as session:
    result = session.run("""
        CREATE (p:Person {name: 'Test Person', type: 'Person'})
        RETURN p
    """)
    record = result.single()
    if record:
        print(f"✅ Created node: {dict(record['p'])}")
    else:
        print("❌ Node creation failed!")

# Step 4: Verify node exists
print("\n[STEP 4] Verifying node exists...")
with driver.session() as session:
    result = session.run("MATCH (n) RETURN n")
    records = list(result)
    print(f"✅ Found {len(records)} nodes in database")
    for rec in records:
        print(f"   - {dict(rec['n'])}")

# Step 5: Create a relationship
print("\n[STEP 5] Creating relationship...")
with driver.session() as session:
    result = session.run("""
        CREATE (p1:Person {name: 'Alice'})
        CREATE (p2:Person {name: 'Bob'})
        CREATE (p1)-[r:REPORTS_TO]->(p2)
        RETURN p1, r, p2
    """)
    record = result.single()
    if record:
        print(f"✅ Created relationship: Alice REPORTS_TO Bob")

# Step 6: Query everything
print("\n[STEP 6] Final state of database...")
with driver.session() as session:
    result = session.run("MATCH (n) RETURN n, labels(n) as labels")
    records = list(result)
    print(f"\n✅ Total nodes: {len(records)}")
    for rec in records:
        node = rec['n']
        labels = rec['labels']
        print(f"   - {labels}: {dict(node)}")
    
    result = session.run("MATCH ()-[r]->() RETURN type(r) as rel_type, count(r) as count")
    rels = list(result)
    print(f"\n✅ Total relationships: {sum(r['count'] for r in rels)}")
    for rel in rels:
        print(f"   - {rel['rel_type']}: {rel['count']}")

driver.close()

print("\n" + "="*80)
print("TEST COMPLETE - If you see nodes and relationships above, Neo4j works!")
print("="*80)
