from confluent_kafka import Consumer, Producer, KafkaError
import json
from agents.directors.triage import TriageDirector
from agents.directors.medication import MedicationDirector
from store import save_result

consumer = Consumer({
    "bootstrap.servers": "127.0.0.1:9092",
    "broker.address.family": "v4",
    "group.id": "mediflow-fresh-1",
    "auto.offset.reset": "latest"
})

consumer.subscribe(["patient.admitted"])

producer = Producer({
    "bootstrap.servers": "127.0.0.1:9092",
    "broker.address.family": "v4"
})

triage_director = TriageDirector()
medication_director = MedicationDirector()

def publish_result(topic, result):
    producer.produce(
        topic,
        value=json.dumps(result).encode("utf-8")
    )
    producer.flush()
    print(f"[Kafka] Published to '{topic}': {json.dumps(result, indent=2)}")

def start():
    print("[Consumer] Listening on 'patient.admitted'...")
    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    continue
                print(f"[Consumer] Error: {msg.error()}")
                continue

            payload = json.loads(msg.value().decode("utf-8"))
            print(f"\n[Consumer] Received event: {payload}")

            triage_result = triage_director.run(payload)
            publish_result("triage.complete", triage_result)

            medication_result = medication_director.run(payload)
            publish_result("medication.complete", medication_result)

            patient_id = payload["patient_id"]
            save_result(patient_id, {
                "patient_id": patient_id,
                "symptoms": payload["symptoms"],
                "medications": payload["medications"],
                "triage": triage_result["triage"],
                "medication": medication_result["medication"]
            })
            print(f"[Store] Saved results for {patient_id}")

    except KeyboardInterrupt:
        print("\n[Consumer] Shutting down.")
    finally:
        consumer.close()