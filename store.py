import threading

results_store = {}
_lock = threading.Lock()

def save_result(patient_id: str, result: dict):
    with _lock:
        results_store[patient_id] = result

def get_result(patient_id: str):
    with _lock:
        return results_store.get(patient_id)

def get_all():
    with _lock:
        return dict(results_store)