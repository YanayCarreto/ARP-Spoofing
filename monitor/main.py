import json
from monitor.capture import create_raw_socket, parse_arp_frame
from monitor.detector import ARPDetector
from monitor.client import send_alert_with_retry

def run_monitor(config_path: str = "config.json"):
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    sock = create_raw_socket(cfg["interface"])
    detector = ARPDetector(cfg["gateway_ip"], cfg["gateway_mac"], cfg["sensor_id"])
    print(f"[*] Monitor escuchando ARP en {cfg['interface']} (Gateway confiable: {cfg['gateway_ip']} -> {cfg['gateway_mac']})")

    try:
        while True:
            raw_frame, _ = sock.recvfrom(65535)
            packet = parse_arp_frame(raw_frame)
            if not packet:
                continue
            alert = detector.analyze_packet(packet)
            if alert:
                print(f"[ALERTA] {alert['description']}")
                send_alert_with_retry(
                    cfg["server_url"],
                    alert,
                    cfg.get("retry_attempts", 3),
                    cfg.get("retry_delay_sec", 2),
                )
    except KeyboardInterrupt:
        print("\n[*] Monitor detenido.")
    finally:
        sock.close()

if __name__ == "__main__":
    run_monitor()