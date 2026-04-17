from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()

URI = os.getenv("NEO4J_URI")
AUTH = (os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))

driver = GraphDatabase.driver(URI, auth=AUTH)

def seed(tx):
    tx.run("MATCH (n) DETACH DELETE n")  # clear existing

    # Drugs
    tx.run("""
        UNWIND $drugs AS d
        CREATE (:Drug {name: d})
    """, drugs=[
        "Warfarin", "Aspirin", "Ibuprofen",
        "Metformin", "Lisinopril", "Amoxicillin"
    ])

    # Interactions
    tx.run("""
        MATCH (a:Drug {name: $a}), (b:Drug {name: $b})
        CREATE (a)-[:INTERACTS_WITH {severity: $s}]->(b)
    """, a="Warfarin", b="Aspirin", s="HIGH")

    tx.run("""
        MATCH (a:Drug {name: $a}), (b:Drug {name: $b})
        CREATE (a)-[:INTERACTS_WITH {severity: $s}]->(b)
    """, a="Warfarin", b="Ibuprofen", s="HIGH")

    tx.run("""
        MATCH (a:Drug {name: $a}), (b:Drug {name: $b})
        CREATE (a)-[:INTERACTS_WITH {severity: $s}]->(b)
    """, a="Metformin", b="Lisinopril", s="MODERATE")

    # Patients
    tx.run("""
        UNWIND $patients AS p
        CREATE (:Patient {id: p.id, name: p.name, allergies: p.allergies})
    """, patients=[
        {"id": "P001", "name": "John Doe",  "allergies": ["Penicillin"]},
        {"id": "P002", "name": "Jane Smith","allergies": ["Aspirin"]},
    ])

with driver.session() as session:
    session.execute_write(seed)
    print("Neo4j seeded successfully.")

driver.close()
