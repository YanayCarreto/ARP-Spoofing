import socket
import struct

ETH_P_ARP = 0x0806

def create_raw_socket(interface: str) -> socket.socket:
    """Crea y enlaza un socket crudo AF_PACKET para capturar tramas ARP."""
    sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(ETH_P_ARP))
    sock.bind((interface, 0))
    return sock

def format_mac(raw_mac: bytes) -> str:
    return ":".join(f"{b:02x}" for b in raw_mac)

def parse_arp_frame(frame: bytes) -> dict | None:
    """Extrae cabecera Ethernet (14 bytes) y payload ARP (28 bytes)."""
    if len(frame) < 42:
        return None
    eth_header = struct.unpack("!6s6sH", frame[:14])
    if eth_header[2] != ETH_P_ARP:
        return None

    arp_header = struct.unpack("!HHBBH6s4s6s4s", frame[14:42])
    return {
        "opcode": arp_header[4],  # 1 = Request, 2 = Reply
        "sender_mac": format_mac(arp_header[5]),
        "sender_ip": socket.inet_ntoa(arp_header[6]),
        "target_mac": format_mac(arp_header[7]),
        "target_ip": socket.inet_ntoa(arp_header[8]),
    }