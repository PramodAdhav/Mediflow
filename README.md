# MediFlow — Patient Admit Alert System
 
An AI-powered patient admission system that automates clinical triage and medication safety checks using a 2-level agent hierarchy, event-driven architecture, and a Neo4j knowledge graph.
 
---
 
## Overview
 
When a patient is admitted, MediFlow:
 
1. Accepts the admission via a REST API call
2. Publishes a `patient.admitted` event to Kafka
3. Two Domain Directors consume the event in parallel:
   - **Triage Director** — classifies symptoms to an ICD-10 code using a local LLM
   - **Medication Director** — checks for drug-drug interactions and allergy conflicts using Neo4j
4. Results are stored and exposed via REST endpoints
5. A browser-based frontend displays the full agent output
This is not a chatbot. Each agent is a discrete software component with a specific job, input validation, confidence thresholding, and audit logging.
 
---

## Architecture
 
```
POST /admit
    └── FastAPI
            └── Kafka (patient.admitted)
                    ├── Triage Director (Level 1)
                    │       └── ICD Coder (Level 2)  ← Ollama LLM
                    │
                    └── Medication Director (Level 1)
                            ├── DDI Checker (Level 2)  ← Neo4j
                            └── Allergy Checker (Level 2)  ← Neo4j
 
Results → stored in memory → GET /results/{patient_id}
```
 
### 2-Level Agent Hierarchy
 
| Level | Role | Agents |
|---|---|---|
| Level 1 — Domain Directors | Orchestrate, subscribe to Kafka, delegate work | Triage Director, Medication Director |
| Level 2 — Micro-Agents | Execute a single specific task | ICD Coder, DDI Checker, Allergy Checker |
 
---

## Agents
 
### BaseAgent (`agents/base.py`)
 
All agents inherit from `BaseAgent`. It provides:
- A named logger for every agent
- A `guard()` method that checks confidence scores and sets `requires_review: True` if below the threshold (default 0.7)
- Audit logging of every result
### ICD Coder (`agents/micro/icd_coder.py`)
 
- **Input:** `symptoms` (free text string)
- **Method:** Sends a structured prompt to Ollama (Gemma 2B) requesting a JSON response with `icd_code`, `description`, and `confidence`
- **Guardrail:** If confidence < 0.7, flags result for human review
- **Output:** ICD-10 code, diagnosis description, confidence score, review flag
### DDI Checker (`agents/micro/ddi_checker.py`)
 
- **Input:** `medications` (list of drug names)
- **Method:** Cypher query on Neo4j — finds any `INTERACTS_WITH` relationship between any two of the patient's medications
- **Output:** List of interactions with severity (HIGH / MODERATE / LOW)
### Allergy Checker (`agents/micro/allergy.py`)
 
- **Input:** `patient_id`, `medications`
- **Method:** Cypher query on Neo4j — fetches the patient's allergy list and checks for overlap with current medications
- **Output:** List of flagged medications, boolean alert
### Triage Director (`agents/directors/triage.py`)
 
- Subscribes to `patient.admitted` via Kafka
- Delegates to ICD Coder
- Publishes result to `triage.complete`
### Medication Director (`agents/directors/medication.py`)
 
- Subscribes to `patient.admitted` via Kafka
- Delegates to DDI Checker and Allergy Checker
- Publishes result to `medication.complete`
---
 