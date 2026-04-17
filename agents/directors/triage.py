from agents.base import BaseAgent
from agents.micro.icd_coder import ICDCoder

class TriageDirector(BaseAgent):
    def __init__(self):
        super().__init__("TriageDirector")
        self.icd_coder = ICDCoder()

    def run(self, payload: dict) -> dict:
        self.logger.info(f"[TriageDirector] Processing patient {payload['patient_id']}")
        icd_result = self.icd_coder.run(payload)
        return {
            "patient_id": payload["patient_id"],
            "triage": icd_result
        }