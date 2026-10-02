import os
import time
from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_DIR = os.path.join(ROOT_DIR, "docs", "evidence")
SLIDES_DIR = os.path.join(EVIDENCE_DIR, "slides")
os.makedirs(EVIDENCE_DIR, exist_ok=True)
os.makedirs(SLIDES_DIR, exist_ok=True)

PWA_URL = "http://localhost:3000"

def capture_all():
    print("[+] Starting evidence screenshot capture across all PWA tabs...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = ctx.new_page()

        page.goto(PWA_URL)
        page.wait_for_timeout(1500)

        # 1. Trainee Dashboard
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "trainee.png"))
        print(" Saved trainee.png")

        # 2. Trainer Course Builder
        page.get_by_role("button", name="Trainer").click()
        page.wait_for_timeout(600)
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "trainer.png"))
        print(" Saved trainer.png")

        # 3. Hub / Institution Session
        page.get_by_role("button", name="Hub / Inst").click()
        page.wait_for_timeout(600)
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "institution.png"))
        print(" Saved institution.png")

        # 4. NCCT Admin Dashboard & Sync Health
        page.get_by_role("button", name="NCCT Admin").click()
        page.wait_for_timeout(600)
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "admin.png"))
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "sync_health_dashboard.png"), full_page=True)
        print(" Saved admin.png & sync_health_dashboard.png")

        # 4b. Quarantine Queue Screen
        q_elem = page.locator("#quarantine-queue-section")
        if q_elem.count() > 0:
            q_elem.scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            q_elem.screenshot(path=os.path.join(EVIDENCE_DIR, "quarantine_queue.png"))
        else:
            page.screenshot(path=os.path.join(EVIDENCE_DIR, "quarantine_queue.png"))
        print(" Saved quarantine_queue.png")

        # 5. Employer Search
        page.get_by_role("button", name="Employer").click()
        page.wait_for_timeout(600)
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "employer.png"))
        print(" Saved employer.png")

        # 6. Offline Verify
        page.get_by_role("button", name="Offline Verify").click()
        page.wait_for_timeout(600)
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "verify.png"))
        print(" Saved verify.png")

        # 7. Benchmark Suite (/bench)
        try:
            btn = page.get_by_role("button", name="/bench")
            if btn.count() > 0:
                btn.click()
                page.wait_for_timeout(600)
                try:
                    page.get_by_role("button", name="Run Benchmark Suite").click()
                    page.wait_for_timeout(2000)
                except Exception:
                    pass
                page.screenshot(path=os.path.join(EVIDENCE_DIR, "bench.png"))
                print(" Saved bench.png")
        except Exception as e:
            print(" Skipping bench screenshot:", e)

        # 8. Career Bot
        try:
            btn = page.get_by_role("button", name="Career Bot")
            if btn.count() > 0:
                btn.click()
                page.wait_for_timeout(600)
                page.screenshot(path=os.path.join(EVIDENCE_DIR, "career.png"))
                print(" Saved career.png")
        except Exception as e:
            print(" Skipping career screenshot:", e)

        browser.close()
    print("[+] All evidence screenshots saved successfully in docs/evidence/")

if __name__ == "__main__":
    capture_all()
