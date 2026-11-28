from datetime import datetime, timezone

class ARPDetector:
    def __init__(self, gateway_ip: str, gateway_mac: str, sensor_id: str):
        self.gateway_ip = gateway_ip
        self.gateway_mac = gateway_mac.lower()
        self.sensor_id = sensor_id
        # Relación en memoria: { mac: set(ips_reclamadas) }
        self.mac_to_ips: dict[str, set[str]] = {}

    def analyze_packet(self, packet: dict) -> dict | None:
        mac = packet["sender_mac"].lower()
        ip = packet["sender_ip"]

        if ip == "0.0.0.0":  # Ignorar ARP Probes
            return None

        self.mac_to_ips.setdefault(mac, set()).add(ip)

        # Regla 2: La IP del gateway aparece con una MAC distinta a la confiable
        if ip == self.gateway_ip and mac != self.gateway_mac:
            return self._build_alert(
                rule="REGLA_2_GATEWAY_MAC_SPOOF",
                description=f"IP del gateway ({ip}) anunciada por MAC no confiable {mac} (esperada: {self.gateway_mac})",
                attacker_mac=mac,
                spoofed_ip=ip,
            )

        # Regla 1: Una misma MAC reclama ser el gateway y además otra(s) IP de la red
        claimed_ips = self.mac_to_ips[mac]
        if self.gateway_ip in claimed_ips and len(claimed_ips) > 1:
            return self._build_alert(
                rule="REGLA_1_MITM_MULTI_IP",
                description=f"MAC {mac} reclama simultáneamente el gateway ({self.gateway_ip}) y otras IPs: {sorted(claimed_ips)}",
                attacker_mac=mac,
                spoofed_ip=ip,
            )

        return None

    def _build_alert(self, rule: str, description: str, attacker_mac: str, spoofed_ip: str) -> dict:
        return {
            "sensor_id": self.sensor_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": "CRITICAL",
            "rule": rule,
            "attacker_mac": attacker_mac,
            "spoofed_ip": spoofed_ip,
            "description": description,
        }