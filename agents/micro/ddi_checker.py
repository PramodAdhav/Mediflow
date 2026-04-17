from neo4j import GraphDatabase
from agents.base import BaseAgent
import os
from dotenv import load_dotenv

load_dotenv()

class DDIChecker(BaseAgent):
    def __init__(self):
        super().__init__("DDIChecker")
        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI"),
            auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
        )

    def run(self, payload: dict) -> dict:
        medications = payload["medications"]
        interactions = []

        with self.driver.session() as session:
            result = session.run("""
                UNWIND $meds AS m1
                UNWIND $meds AS m2
                MATCH (a:Drug {name: m1})-[r:INTERACTS_WITH]->(b:Drug {name: m2})
                WHERE m1 <> m2
                RETURN a.name AS drug1, b.name AS drug2, r.severity AS severity
            """, meds=medications)

            for record in result:
                interactions.append({
                    "drug1": record["drug1"],
                    "drug2": record["drug2"],
                    "severity": record["severity"]
                })

        result = {
            "interactions_found": len(interactions) > 0,
            "interactions": interactions
        }
        self.logger.info(f"[DDIChecker] Result: {result}")
        return result