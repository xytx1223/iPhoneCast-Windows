"""iPhoneCast 2026-12-12. The UI explicitly selects one same-subnet interface."""
from ipaddress import ip_address, ip_network

BIND_HOST = "127.0.0.1"
SUBNET = ip_network("127.0.0.0/8")
ADVERTISE = True
PORT = 7000


def allowed(host):
    return ip_address(host) in SUBNET
