# backend/server.py
# The backend: a small API that checks one customer with our models.
# Run from the main project folder:   python backend/server.py
# It answers:  POST http://localhost:8000/api/check   (customer data in, risk result out)
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from predict import MODEL_NAMES, TEXT_COLUMNS, check_customer, load_models

PORT = int(os.environ.get('PORT', 8000))        # online (Render) gives us a port; on your PC it is 8000
HOST = '0.0.0.0' if 'PORT' in os.environ else 'localhost'
models, prep = load_models()

# Limits for each number (the same as in the form on the page)
LIMITS = {'loan_amnt': (500, 40000), 'term': (36, 60), 'emp_length': (0, 10),
          'annual_inc': (0, 1000000), 'dti': (0, 100), 'delinq_2yrs': (0, 40),
          'inq_last_6mths': (0, 40), 'open_acc': (0, 100), 'pub_rec': (0, 20),
          'revol_bal': (0, 1000000), 'revol_util': (0, 150), 'total_acc': (1, 200),
          'credit_history_years': (0, 60), 'fico': (600, 850)}


def clean(body):
    # Keep every number inside its limits, and make sure the text fields are there
    values = {}
    for name, (low, high) in LIMITS.items():
        values[name] = max(low, min(high, float(body[name])))
    for name in TEXT_COLUMNS:
        values[name] = str(body.get(name, ''))
    if values['initial_list_status'] not in ('f', 'w'):
        values['initial_list_status'] = 'f'
    if values['application_type'] != 'Joint App':
        values['application_type'] = 'Individual'
    return values


class Api(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Access-Control-Allow-Origin', '*')      # lets the frontend (another port) call us
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self._send(204, {})

    def do_GET(self):
        self._send(200, {'status': 'ok', 'models': MODEL_NAMES})

    def do_POST(self):
        if self.path != '/api/check':
            self._send(404, {'error': 'Unknown address'})
            return
        try:
            size = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(size) or b'{}')
            model_name = body.get('model', 'XGBoost')
            if model_name not in MODEL_NAMES:
                model_name = 'XGBoost'
            self._send(200, check_customer(clean(body), models, prep, model_name))
        except Exception as error:
            self._send(400, {'error': f'Could not check this customer: {error}'})


if __name__ == '__main__':
    print(f'Backend is running: http://{HOST}:{PORT}   (stop with Ctrl+C)')
    ThreadingHTTPServer((HOST, PORT), Api).serve_forever()
