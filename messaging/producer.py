from confluent_kafka import Producer
import json

producer = Producer({
    "bootstrap.servers": "127.0.0.1:9092",
    "broker.address.family": "v4"
})


def publish(topic: str, message:dict):
    producer.produce(
        topic,
        key=message.get("patient_id", "unknown"),
        value=json.dumps(message).encode("utf-8")
    )
    producer.flush()
    print(f"[Kafka] Published to '{topic}': {message}")