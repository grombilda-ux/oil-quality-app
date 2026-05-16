import http.server
import json
import csv
import io
import urllib.parse
from database import init_db, add_log, get_logs
from api_client import get_models, train_model, predict, compute_metrics

HOST = '0.0.0.0'
PORT = 8000

def csv_to_dicts(csv_text):
    reader = csv.DictReader(io.StringIO(csv_text))
    return [row for row in reader]

class OilAppHandler(http.server.BaseHTTPRequestHandler):
    
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/' or parsed.path == '/index.html':
            self.serve_html('templates/index.html')
        elif parsed.path == '/api/logs':
            self.send_json(get_logs())
        elif parsed.path == '/api/models':
            models = get_models()
            add_log("get_models", models)
            self.send_json(models)
        else:
            self.send_error(404)
    
    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get('Content-Length', 0))
        
        if length == 0:
            self.send_json({"error": "empty body"})
            return
            
        raw_body = self.rfile.read(length).decode()
        print(f"[DEBUG] {parsed.path} <- {raw_body[:200]}")
        body = json.loads(raw_body)
        
        if parsed.path == '/api/train':
            model_name = body.get('model_name', '')
            csv_text = body.get('csv_data', '')
            start_row = int(body.get('start_row', 0))
            end_row = int(body.get('end_row', 0))
            
            all_data = csv_to_dicts(csv_text)
            if end_row == 0 or end_row > len(all_data):
                end_row = len(all_data)
            train_data = all_data[start_row:end_row]
            
            result = train_model(model_name, train_data)
            add_log("train", {"model": model_name, "range": f"{start_row}-{end_row}", "result": result})
            self.send_json(result)
            
        elif parsed.path == '/api/predict':
            csv_text = body.get('csv_data', '')
            model_id = body.get('model_id', '')
            start_row = int(body.get('start_row', 0))
            end_row = int(body.get('end_row', 0))
            
            print(f"[PREDICT DEBUG] body keys: {list(body.keys())}")
            print(f"[PREDICT DEBUG] model_id from body: '{model_id}'")
            
            all_data = csv_to_dicts(csv_text)
            if end_row == 0 or end_row > len(all_data):
                end_row = len(all_data)
            test_data = all_data[start_row:end_row]
            
            print(f"[PREDICT] Calling api_client.predict with model_id='{model_id}', rows={len(test_data)}")
            result = predict(model_id, test_data)
            print(f"[PREDICT] API result: {result}")
            add_log("predict", {"model_id": model_id, "result": result})
            self.send_json(result)
            
        elif parsed.path == '/api/metrics':
            csv_text = body.get('csv_data', '')
            data = csv_to_dicts(csv_text)
            true_vals = [float(row.get('true', 0)) for row in data]
            pred_vals = [float(row.get('predicted', 0)) for row in data]
            result = compute_metrics(true_vals, pred_vals)
            add_log("metrics", result)
            self.send_json(result)
        else:
            self.send_error(404)
    
    def serve_html(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            html = f.read()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def send_json(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

if __name__ == '__main__':
    init_db()
    print(f"Server: http://{HOST}:{PORT}")
    http.server.HTTPServer((HOST, PORT), OilAppHandler).serve_forever()