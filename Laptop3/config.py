"""
MedShield AI — Central Network Config (Laptop 3 copy)
Keep this file identical to Interface/config.py (Laptop 1) and Laptop 2's
copy — change IPs here ONLY, on all three, when moving to real hardware.
"""

# ── Laptop IPs ────────────────────────────────────────────────────────────
# Local testing default: all 3 roles run as separate processes on this one
# machine, so every role points at localhost and only the port differs.
PUMP_IP       = "127.0.0.1"   # Laptop 1
ATTACKER_IP   = "127.0.0.1"   # Laptop 2
MEDSHIELD_IP  = "127.0.0.1"   # Laptop 3 — this machine

# When deploying to 3 real laptops on the same WiFi/router, replace with
# each machine's actual IPv4 address (from `ipconfig`), e.g.:
# PUMP_IP      = "192.168.1.10"
# ATTACKER_IP  = "192.168.1.20"
# MEDSHIELD_IP = "192.168.1.30"

# ── Ports ─────────────────────────────────────────────────────────────────
PUMP_PORT      = 5000
MEDSHIELD_PORT = 8000

# ── Derived URLs ──────────────────────────────────────────────────────────
PUMP_URL      = f"http://{PUMP_IP}:{PUMP_PORT}"
MEDSHIELD_URL = f"http://{MEDSHIELD_IP}:{MEDSHIELD_PORT}"

# ── Device identity ───────────────────────────────────────────────────────
DEVICE_ID  = "InsulinPump_001"
DEVICE_MAC = "AA:BB:CC:DD:EE:01"

MEDSHIELD_DEVICE_ID = "MedShield_L3"
