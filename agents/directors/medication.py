from agents.base import BaseAgent
from agents.micro.ddi_checker import DDIChecker
from agents.micro.allergy import AllergyChecker

class MedicationDirector(BaseAgent):
    def __init__(self):
        super().__init__("MedicationDirector")
        self.ddi_checker = DDIChecker()
        self.allergy_checker = AllergyChecker()

    def run(self, payload: dict) -> dict:
        self.logger.info(f"[MedicationDirector] Processing patient {payload['patient_id']}")
        ddi_result = self.ddi_checker.run(payload)
        allergy_result = self.allergy_checker.run(payload)
        return {
            "patient_id": payload["patient_id"],
            "medication": {
                "ddi": ddi_result,
                "allergy": allergy_result
            }
        }