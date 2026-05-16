import http.client
import json

BASE_URL = "5.129.248.80:8000"

def get_models():
    conn = http.client.HTTPConnection(BASE_URL)
    conn.request("GET", "/models")
    response = conn.getresponse()
    data = json.loads(response.read().decode())
    conn.close()
    return data

def train_model(model_name, train_data):
    conn = http.client.HTTPConnection(BASE_URL)
    headers = {"Content-Type": "application/json"}
    # Конвертируем строки в числа где возможно
    clean_data = []
    for row in train_data:
        clean_row = {}
        for k, v in row.items():
            try:
                clean_row[k] = float(v)
            except:
                clean_row[k] = v
        clean_data.append(clean_row)
    body = json.dumps({"model": model_name, "data": clean_data})
    conn.request("POST", "/train", body=body, headers=headers)
    response = conn.getresponse()
    data = json.loads(response.read().decode())
    conn.close()
    return data

def predict(model_id, test_data):
    print(f"[API] Sending predict: model_id='{model_id}', data_count={len(test_data)}")
    conn = http.client.HTTPConnection(BASE_URL)
    headers = {"Content-Type": "application/json"}
    clean_data = []
    for row in test_data:
        clean_row = {}
        for k, v in row.items():
            try:
                clean_row[k] = float(v)
            except:
                clean_row[k] = v
        clean_data.append(clean_row)
    body = json.dumps({"model_id": model_id, "data": clean_data})
    print(f"[API] Request body (first 200 chars): {body[:200]}")
    conn.request("POST", "/predict", body=body, headers=headers)
    response = conn.getresponse()
    raw = response.read().decode()
    print(f"[API] Response: {raw}")
    conn.close()
    return json.loads(raw)

def compute_metrics(true_values, predicted_values):
    conn = http.client.HTTPConnection(BASE_URL)
    headers = {"Content-Type": "application/json"}
    body = json.dumps({"true": true_values, "predicted": predicted_values})
    conn.request("POST", "/metrics", body=body, headers=headers)
    response = conn.getresponse()
    data = json.loads(response.read().decode())
    conn.close()
    return data