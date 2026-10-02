import os
import sys
import time
from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLIDES_DIR = os.path.join(ROOT_DIR, "docs", "evidence", "slides")
os.makedirs(SLIDES_DIR, exist_ok=True)

PWA_URL = "http://localhost:3000"

def export_all_screenshots():
    print("📸 Exporting 6 clean light-theme screenshots at 1280x720 to docs/evidence/slides/...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={'width': 1280, 'height': 720})
        page = ctx.new_page()

        page.goto(PWA_URL)
        page.wait_for_timeout(1000)

        # 1. Trainee My Learning (offline switch)
        page.get_by_role("button", name="Trainee").click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SLIDES_DIR, "c1_trainee_offline.png"))

        # 2. Quiz View
        page.get_by_role("button", name="Quiz & Assessment").click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SLIDES_DIR, "c1_quiz.png"))

        # 3. Sync status panel with resolved conflict
        page.get_by_role("button", name="Hub / Inst").click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SLIDES_DIR, "c1_sync_conflict.png"))

        # 4. Certificate with QR
        page.get_by_role("button", name="Trainee").click()
        page.wait_for_timeout(300)
        page.get_by_role("button", name="Certificates (1)").click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SLIDES_DIR, "c2_cert_qr.png"))

        # 5. Offline Verify (valid and tampered side-by-side / verified view)
        page.get_by_role("button", name="Offline Verify").click()
        page.wait_for_timeout(300)
        page.get_by_role("button", name="Load Valid Sample").click()
        page.get_by_role("button", name="Verify Signature Offline").click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SLIDES_DIR, "c2_verify_offline.png"))

        # 6. Admin aggregate dashboard
        page.get_by_role("button", name="NCCT Admin").click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SLIDES_DIR, "c3_admin_aggregates.png"))

        print(f"✅ Successfully exported all 6 screenshots to {SLIDES_DIR}!")
        browser.close()

if __name__ == "__main__":
    export_all_screenshots()
