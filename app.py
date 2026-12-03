from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
from src.calculator import add


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        # 1. Проверка здоровья
        if parsed.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())

        # 2. Сложение
        elif parsed.path == '/add':
            params = parse_qs(parsed.query)
            try:
                a = float(params['a'][0])
                b = float(params['b'][0])
                result = add(a, b)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"result": result}).encode())
            except (KeyError, ValueError):
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid parameters"}).encode())
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8080), Handler)
    print("Starting server on 0.0.0.0:8080")
    server.serve_forever()
