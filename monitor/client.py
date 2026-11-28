import json
import time
import urllib.request
import urllib.error

def send_alert_with_retry(server_url: str, alert: dict, retries: int = 3, delay: int = 2) -> bool:
    """Envía una alerta JSON por POST con reintentos si el servidor no responde."""
    payload = json.dumps(alert).encode("utf-8")
    req = urllib.request.Request(
        server_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=3) as response:
                if response.status in (200, 201):
                    print(f"[OK] Alerta enviada ({alert['rule']})")
                    return True
        except (urllib.error.URLError, TimeoutError) as err:
            print(f"[WARN] Intento {attempt}/{retries} fallido al contactar servidor: {err}")
            if attempt < retries:
                time.sleep(delay)

    print("[ERROR] No se pudo entregar la alerta tras los reintentos configurados.")
    return False