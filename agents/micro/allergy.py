from neo4j import GraphDatabase
from agents.base import BaseAgent
import os
from dotenv import load_dotenv

load_dotenv()


class AllergyChecker(BaseAgent):
    def __init__(self):
        super().__init__("AllergyChecker")
        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI"),
            auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
        )
    
    def run(self, payload: dict) -> dict:
        patient_id = payload["patient_id"]
        medications = payload["medications"]
        flags = []

        with self.driver.session() as session:
            result = session.run("""
                MATCH (p:Patient {id: $pid})
                RETURN p.allergies AS allergies
            """, pid=patient_id)

            record = result.single()
            if record:
                allergies = record["allergies"]
                for med in medications:
                    if med in allergies:
                        flags.append(med)

        result = {
            "allergy_flags": flags,
            "allergy_alert": len(flags) > 0
        }
        self.logger.info(f"[AllergyChecker] Result: {result}")
        return result