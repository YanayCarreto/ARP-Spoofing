import threading

class AlertStorage:
    def __init__(self):
        self._alerts: list[dict] = []
        self._lock = threading.Lock()

    def add_alert(self, alert: dict) -> dict:
        with self._lock:
            alert["id"] = len(self._alerts) + 1
            self._alerts.append(alert)
            return alert

    def get_all(self) -> list[dict]:
        with self._lock:
            return list(self._alerts)