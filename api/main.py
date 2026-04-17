from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from messaging.producer import publish
from store import get_result, get_all
import threading
from messaging.consumer import start
from fastapi.middleware.cors import CORSMiddleware



app = FastAPI(
    title="MediFlow — Patient Admit Alert System",
    description="""
## MediFlow AI Agent API

An AI-powered patient admission system that automatically analyses symptoms and medication safety using a 2-level agent hierarchy.

### How it works

1. **Admit a patient** via `POST /admit`
2. The event is published to **Kafka** (`patient.admitted` topic)
3. Two **Domain Directors** consume the event in parallel:
   - **Triage Director** → calls the ICD Coder micro-agent (LLM)
   - **Medication Director** → calls DDI Checker + Allergy micro-agents (Neo4j)
4. Results are published back to Kafka and stored
5. **Retrieve results** via `GET /results/{patient_id}`

### Tech Stack
- **FastAPI** — REST API layer
- **Kafka** — event-driven pub/sub backbone
- **Neo4j** — knowledge graph (drugs, interactions, allergies)
- **Ollama (Gemma 2B)** — local LLM inference
- **Guardrails** — confidence thresholding + human escalation flags
    """,
    version="1.0.0"
)

# Start consumer in background thread
thread = threading.Thread(target=start, daemon=True)
thread.start()


class AdmitRequest(BaseModel):
    patient_id: str
    symptoms: str
    medications: list[str]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "patient_id": "P002",
                    "symptoms": "chest pain and shortness of breath",
                    "medications": ["Warfarin", "Aspirin"]
                }
            ]
        }
    }


@app.post(
    "/admit",
    summary="Admit a patient",
    description="""
Admits a patient into the system and triggers the AI agent pipeline.

- Publishes a `patient.admitted` event to Kafka
- Triage and Medication directors process the event asynchronously
- Results are available at `GET /results/{patient_id}` once processed
    """,
    tags=["Patient"]
)
def admit_patient(req: AdmitRequest):
    event = {
        "patient_id": req.patient_id,
        "symptoms": req.symptoms,
        "medications": req.medications
    }
    publish("patient.admitted", event)
    return {
        "status": "admitted",
        "message": f"Patient {req.patient_id} admitted. Agents are processing.",
        "event": event
    }


@app.get(
    "/results/{patient_id}",
    summary="Get agent results for a patient",
    description="""
Returns the combined output of all agents for a given patient.

Includes:
- **Triage result** — ICD-10 code, diagnosis description, confidence score, review flag
- **DDI result** — drug-drug interaction findings with severity
- **Allergy result** — allergy flags based on patient profile in Neo4j

> Note: Results are available only after agents have processed the event.
> If you get a 404, wait a moment and retry.
    """,
    tags=["Results"]
)
def get_results(patient_id: str):
    result = get_result(patient_id)
    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"No results found for patient {patient_id}. Either the patient hasn't been admitted or agents are still processing."
        )
    return result


@app.get(
    "/results",
    summary="Get all processed patient results",
    description="Returns results for all patients processed in the current session.",
    tags=["Results"]
)
def get_all_results():
    all_results = get_all()
    if not all_results:
        return {"message": "No results yet. Admit a patient first.", "results": {}}
    return {"count": len(all_results), "results": all_results}


@app.get(
    "/health",
    summary="Health check",
    description="Returns the health status of the API.",
    tags=["System"]
)
def health():
    return {"status": "ok", "service": "MediFlow"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)