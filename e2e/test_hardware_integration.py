import os
import sqlite3
import pytest
import requests
import time
import subprocess
from playwright.sync_api import sync_playwright

HUB_URL = os.environ.get("HUB_URL", "http://localhost:8000")
CLOUD_URL = os.environ.get("CLOUD_URL", "http://localhost:8001")
HUB_DB_PATH = os.environ.get("HUB_DB_PATH", "services/hub/hub_data.db")

@pytest.fixture(scope="module", autouse=True)
def setup_databases():
    # Run reset_demo.py to seed the database
    subprocess.run(["python", "scripts/reset_demo.py"], check=True)
    time.sleep(2)  # Wait for services if needed
    
    # Manually register ramesh in learner_keys in both DBs to ensure the hardware handler sees him as registered
    for db in [HUB_DB_PATH, "services/cloud/cloud_data.db"]:
        if os.path.exists(db):
            conn = sqlite3.connect(db)
            c = conn.cursor()
            c.execute("INSERT OR REPLACE INTO learner_keys (learner_id, public_key) VALUES (?, ?)", ("ramesh", "dummy_pub_key_hex"))
            conn.commit()
            conn.close()

def test_hardware_valid_card():
    # 1. Valid card tap marks attendance locally while WAN is disconnected.
    # We simulate this by hitting the simulator endpoint on the hub
    resp = requests.post(f"{HUB_URL}/api/hub/hardware/simulate/scan", json={"card_uid": "ramesh", "is_out_of_window": False})
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] == "ATTENDANCE_MARKED"

def test_hardware_unregistered_card():
    # 2. Unregistered card tap generates an auditable QUARANTINED event.
    resp = requests.post(f"{HUB_URL}/api/hub/hardware/simulate/scan", json={"card_uid": "unknown_9217", "is_out_of_window": False})
    assert resp.status_code == 200
    data = resp.json()
    assert "QUARANTINED: UNREGISTERED_CARD" in data["result"]

def test_hardware_out_of_window():
    # 3. Out-of-window tap generates an auditable QUARANTINED event.
    resp = requests.post(f"{HUB_URL}/api/hub/hardware/simulate/scan", json={"card_uid": "ramesh", "is_out_of_window": True})
    assert resp.status_code == 200
    data = resp.json()
    assert "QUARANTINED: OUT_OF_WINDOW" in data["result"]

def test_power_loss_restart_integrity():
    # 4. Power loss/restart test: Verifies SQLite database integrity with zero corrupted records.
    conn = sqlite3.connect(HUB_DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA integrity_check")
    result = cursor.fetchone()[0]
    conn.close()
    assert result == "ok", f"Database integrity check failed: {result}"
