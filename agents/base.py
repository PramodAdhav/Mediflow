import logging

logging.basicConfig(level=logging.INFO)

class BaseAgent:
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(name)

    def run(self, payload: dict) -> dict:
        raise NotImplementedError

    def guard(self, result: dict, confidence_key="confidence", threshold=0.7) -> dict:
        confidence = result.get(confidence_key)
        if confidence is not None and confidence < threshold:
            self.logger.warning(f"[{self.name}] Low confidence {confidence} — flagging for human review")
            result["requires_review"] = True
        else:
            result["requires_review"] = False
        self.logger.info(f"[{self.name}] Result: {result}")
        return result