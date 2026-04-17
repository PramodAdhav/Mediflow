import httpx
import json
from agents.base import BaseAgent

class ICDCoder(BaseAgent):
    def __init__(self):
        super().__init__("ICDCoder")

    def run(self, payload: dict) -> dict:
        symptoms = payload["symptoms"]

        prompt = f"""You are a medical coding assistant.
Given these symptoms, return ONLY a JSON object with:
- icd_code: the most relevant ICD-10 code
- description: short description of the diagnosis
- confidence: a float between 0 and 1

Symptoms: {symptoms}

Return only valid JSON, no extra text."""

        response = httpx.post("http://localhost:11434/api/generate", json={
            "model": "gemma:2b",
            "prompt": prompt,
            "stream": False
        }, timeout=60)

        raw = response.json()["response"].strip()

        # strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        result = json.loads(raw.strip())
        return self.guard(result)