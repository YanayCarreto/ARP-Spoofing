# server/main.py
from http.server import ThreadingHTTPServer
from server.storage import AlertStorage
from server.api import AlertRequestHandler

def run_server(host: str = "0.0.0.0", port: int = 8080):
    AlertRequestHandler.storage = AlertStorage()
    server = ThreadingHTTPServer((host, port), AlertRequestHandler)
    print(f"[*] Servidor central REST escuchando en http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Servidor detenido.")
    finally:
        server.server_close()

if __name__ == "__main__":
    run_server()