# server/api.py
import json
from http.server import BaseHTTPRequestHandler
from server.storage import AlertStorage

class AlertRequestHandler(BaseHTTPRequestHandler):
    storage: AlertStorage = None

    def _send_json(self, status_code: int, body: dict | list):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/alerts":
            alerts = self.storage.get_all()
            self._send_json(200, {"total": len(alerts), "alerts": alerts})
        elif self.path == "/health":
            self._send_json(200, {"status": "ok"})
        else:
            self._send_json(404, {"error": "Endpoint no encontrado"})

    def do_POST(self):
        if self.path != "/alerts":
            self._send_json(404, {"error": "Endpoint no encontrado"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            saved = self.storage.add_alert(payload)
            self._send_json(201, {"message": "Alerta registrada", "alert": saved})
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"error": "JSON inválido"})