"""
MedShield AI — Central Network Config
Change IPs here ONLY. Everything else reads from this file.
"""

# ── Laptop IPs (change these to match your actual network) ──────────────────
PUMP_IP       = "192.168.1.10"   # Laptop 1 — this machine
ATTACKER_IP   = "192.168.1.20"   # Laptop 2
MEDSHIELD_IP  = "192.168.1.30"   # Laptop 3

# ── Ports ───────────────────────────────────────────────────────────────────
PUMP_PORT      = 5000
MEDSHIELD_PORT = 8000

# ── Derived URLs ─────────────────────────────────────────────────────────────
PUMP_URL       = f"http://{PUMP_IP}:{PUMP_PORT}"
MEDSHIELD_URL  = f"http://{MEDSHIELD_IP}:{MEDSHIELD_PORT}"

# ── Device identity ──────────────────────────────────────────────────────────
DEVICE_ID  = "InsulinPump_001"
DEVICE_MAC = "AA:BB:CC:DD:EE:01"
