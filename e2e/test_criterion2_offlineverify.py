import os
import sys
import json
import pytest
from playwright.sync_api import sync_playwright

E2E_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(E2E_DIR)
EVIDENCE_DIR = os.path.join(ROOT_DIR, "docs", "evidence")
SLIDES_DIR = os.path.join(EVIDENCE_DIR, "slides")
os.makedirs(EVIDENCE_DIR, exist_ok=True)
os.makedirs(SLIDES_DIR, exist_ok=True)

PWA_URL = "http://localhost:3000"

def test_criterion2_offline_certificate_verification():
    print("\n🧪 Running Criterion 2 E2E Test: Offline Certificate Signature Verification...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={'width': 1280, 'height': 720})
        page = ctx.new_page()

        # Step 1: Load PWA online so Service Worker caches assets
        page.goto(PWA_URL)
        page.wait_for_timeout(1500)

        # Navigate to Offline Verify tab
        page.get_by_role("button", name="Verify a Certificate Offline (No Login)").click()
        page.wait_for_timeout(500)

        # Step 2: Turn context 100% OFFLINE
        ctx.set_offline(True)
        
        # Verify navigator.onLine is false
        is_online = page.evaluate("navigator.onLine")
        assert is_online is False, "Browser should report offline status"

        # Track network requests during offline verification
        network_requests = []
        page.on("request", lambda req: network_requests.append(req.url))

        # Test Case A: Valid Certificate Payload Verification
        page.get_by_role("button", name="Load Valid Sample").click()
        page.get_by_role("button", name="Verify Signature Offline").click()
        page.wait_for_timeout(500)

        # Assert no network requests were made
        assert len(network_requests) == 0, "Zero network requests should be made during offline verification"

        # Assert green verification banner
        assert page.locator("text=AUTHENTIC CERTIFICATE VERIFIED").is_visible()
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "c2_valid_verify.png"))

        # Test Case B: Tampered single character in payload
        page.get_by_role("button", name="Load Tampered Sample").click()
        page.get_by_role("button", name="Verify Signature Offline").click()
        page.wait_for_timeout(500)

        # Assert red tampered warning banner
        assert page.locator("text=INVALID / TAMPERED CERTIFICATE DETECTED").is_visible()
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "c2_tampered_payload.png"))
        page.screenshot(path=os.path.join(SLIDES_DIR, "c2_verify_offline.png"))

        print("✅ Criterion 2 E2E Test Passed! Signature verification works 100% offline with zero network requests.")
        browser.close()

if __name__ == "__main__":
    test_criterion2_offline_certificate_verification()
