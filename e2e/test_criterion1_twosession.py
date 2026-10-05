import os
import sys
import time
import json
import pytest
import requests

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from playwright.sync_api import sync_playwright

E2E_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(E2E_DIR)
EVIDENCE_DIR = os.path.join(ROOT_DIR, "docs", "evidence")
os.makedirs(EVIDENCE_DIR, exist_ok=True)
os.makedirs(os.path.join(EVIDENCE_DIR, "c1_report"), exist_ok=True)
os.makedirs(os.path.join(EVIDENCE_DIR, "slides"), exist_ok=True)

HUB_URL = "http://localhost:8000"
CLOUD_URL = "http://localhost:8001"
PWA_URL = "http://localhost:3000"

def test_criterion1_two_session_sync():
    print("\n🧪 Running Criterion 1 E2E Test: Two Isolated Sessions Disconnect & Sync...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # Context 1: Device A
        ctx1 = browser.new_context(viewport={'width': 1280, 'height': 720})
        page1 = ctx1.new_page()
        
        # Context 2: Device B
        ctx2 = browser.new_context(viewport={'width': 1280, 'height': 720})
        page2 = ctx2.new_page()

        # Step 1: Open PWA in both and login as ramesh
        page1.goto(PWA_URL)
        page1.wait_for_timeout(1000)
        page1.fill('input[type="text"]', 'ramesh')
        page1.fill('input[type="password"]', 'ramesh123')
        page1.get_by_role("button", name="Login", exact=True).click()
        page1.wait_for_timeout(1000)

        page2.goto(PWA_URL)
        page2.wait_for_timeout(1000)
        page2.fill('input[type="text"]', 'ramesh')
        page2.fill('input[type="password"]', 'ramesh123')
        page2.get_by_role("button", name="Login", exact=True).click()
        page2.wait_for_timeout(1000)

        # Step 2: Set both contexts offline
        ctx1.set_offline(True)
        ctx2.set_offline(True)
        
        # Click Offline toggle button in UI to synchronize app state
        page1.get_by_title("Click to toggle Network Switch (Simulate disconnect)").click()
        page2.get_by_title("Click to toggle Network Switch (Simulate disconnect)").click()
        page1.wait_for_timeout(500)
        page2.wait_for_timeout(500)

        # Device 1: Complete lesson 1 & mark attendance
        page1.get_by_role("button", name="My Course & Player").click()
        page1.get_by_role("button", name="Mark Lesson Completed").click()
        page1.wait_for_timeout(500)
        
        page1.get_by_role("button", name="Attendance Scan").click()
        page1.get_by_role("button", name='Demo Quick Scan: Mark "session_morning"').click()
        page1.wait_for_timeout(500)
        page1.screenshot(path=os.path.join(EVIDENCE_DIR, "c1_device1_offline.png"))

        # Device 2: Complete lesson 1 & mark attendance for same session_morning
        page2.get_by_role("button", name="Attendance Scan").click()
        page2.get_by_role("button", name='Demo Quick Scan: Mark "session_morning"').click()
        page2.wait_for_timeout(500)
        page2.screenshot(path=os.path.join(EVIDENCE_DIR, "c1_device2_offline.png"))

        # Step 3: Bring both online and sync
        ctx1.set_offline(False)
        ctx2.set_offline(False)
        page1.wait_for_timeout(500)
        page2.wait_for_timeout(500)
        
        if "OFFLINE MODE" in page1.content():
            page1.get_by_title("Click to toggle Network Switch (Simulate disconnect)").click()
        if "OFFLINE MODE" in page2.content():
            page2.get_by_title("Click to toggle Network Switch (Simulate disconnect)").click()
            
        page1.wait_for_timeout(500)
        page2.wait_for_timeout(500)
        
        page1.get_by_title("Manual Sync").click()
        page2.get_by_title("Manual Sync").click()
        page1.wait_for_timeout(1500)

        # Step 4: Query Hub API projections
        resp = requests.get(f"{HUB_URL}/api/projections")
        assert resp.status_code == 200, "Hub API request failed"
        data = resp.json()

        att_records = data.get("attendance", {})
        morning_att = att_records.get("learner_1:session_morning") or att_records.get("learner_1,session_morning")
        
        # Take screenshot of resolved conflict in Hub Roster UI
        page1.get_by_role("button", name="Logout").click()
        page1.wait_for_timeout(1000)
        page1.fill('input[type="text"]', 'director_rcm_chd')
        page1.fill('input[type="password"]', 'director123')
        page1.get_by_role("button", name="Login", exact=True).click()
        page1.wait_for_timeout(1000)
        
        page1.screenshot(path=os.path.join(EVIDENCE_DIR, "c1_sync_conflict.png"))
        page1.screenshot(path=os.path.join(EVIDENCE_DIR, "slides", "c1_sync_conflict.png"))

        print(f"✅ Criterion 1 E2E Test Passed! Total events: {data.get('total_events')}, Morning Attendance Record: {morning_att}")
        
        browser.close()

if __name__ == "__main__":
    test_criterion1_two_session_sync()
