import os
import time
import uuid
import sqlite3
import subprocess
from playwright.sync_api import sync_playwright

def check_attendance_count():
    conn = sqlite3.connect("services/hub/hub_data.db")
    c = conn.cursor()
    c.execute("SELECT count(*) FROM events WHERE type='ATTENDANCE_SCANNED'")
    cnt = c.fetchone()[0]
    conn.close()
    return cnt

def run(playwright):
    print("Running reset_demo.py to ensure clean DB...")
    subprocess.run(["python", "scripts/reset_demo.py"], check=True)

    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(record_video_dir="docs/evidence/")
    page = context.new_page()
    
    os.makedirs("docs/evidence", exist_ok=True)
    
    print("1. Login as Trainee")
    page.goto("http://localhost:3000/")
    page.screenshot(path="docs/evidence/demo_login_screen.png")
    
    page.fill('input[type="text"]', 'ramesh')
    page.fill('input[type="password"]', 'ramesh123')
    page.click('button:has-text("Login")')
    page.wait_for_selector('text=My Course & Player')
    page.screenshot(path="docs/evidence/demo_trainee_dashboard.png")

    print("2. Go offline")
    context.set_offline(True)
    page.evaluate('window.dispatchEvent(new Event("offline"))')
    page.wait_for_timeout(1000)

    print("3. Do lesson, quiz, attendance")
    try:
        page.click('button:has-text("Mark Lesson Completed")', timeout=2000)
    except:
        pass
    
    page.click('button:has-text("Quiz & Assessment")')
    options = page.locator('input[type="radio"]')
    if options.count() >= 3:
        options.nth(0).click()
        options.nth(5).click()
        options.nth(10).click()
    page.click('button:has-text("Submit Quiz & Sign Result Event")')
    page.wait_for_timeout(1000)
    
    page.click('button:has-text("Attendance Scan")')
    page.click('button:has-text("Demo Quick Scan")')
    page.wait_for_timeout(1000)
    
    page.screenshot(path="docs/evidence/demo_offline_progress.png")
    
    print("4. Reconnect and Sync")
    context.set_offline(False)
    page.evaluate('window.dispatchEvent(new Event("online"))')
    page.wait_for_timeout(1000)
    page.click('button[title="Manual Sync"]')
    page.wait_for_timeout(2000)
    
    print("5. Logout")
    page.click('button:has-text("Logout")')
    page.wait_for_selector('button:has-text("Login")')

    print("6. Login as Director")
    page.fill('input[type="text"]', 'director_rcm_chd')
    page.fill('input[type="password"]', 'director123')
    page.click('button:has-text("Login")')
    
    page.wait_for_selector('text=Programme Session Hub')
    page.screenshot(path="docs/evidence/demo_director.png")

    page.click('button:has-text("Logout")')
    page.wait_for_selector('button:has-text("Login")')
    
    print("7. Login as Admin and quarantine")
    page.fill('input[type="text"]', 'admin')
    page.fill('input[type="password"]', 'admin123')
    page.click('button:has-text("Login")')
    
    page.wait_for_selector('text=Quarantine Queue')
    page.wait_for_timeout(1000)
    page.screenshot(path="docs/evidence/sync_health_dashboard.png")
    page.screenshot(path="docs/evidence/quarantine_queue.png")
    
    initial_attendance = check_attendance_count()
    
    try:
        page.locator('button:has-text("Approve")').first.click()
        page.wait_for_timeout(1000)
        page.locator('button:has-text("Reject")').first.click()
        page.wait_for_timeout(1000)
    except Exception as e:
        print("No quarantine item to approve/reject:", e)

    final_attendance = check_attendance_count()
    
    print(f"Initial DB Attendance: {initial_attendance}, Final DB Attendance: {final_attendance}")
    assert final_attendance > initial_attendance, "Approved event did not increase attendance count"
        
    page.click('button:has-text("Logout")')
    page.wait_for_selector('button:has-text("Login")')
    
    print("8. Verify UI Attendance as Director")
    page.fill('input[type="text"]', 'director_rcm_chd')
    page.fill('input[type="password"]', 'director123')
    page.click('button:has-text("Login")')
    page.wait_for_selector('text=Live Attendance Log')
    page.wait_for_selector('text=1 Trainees Present')
    
    page.click('button:has-text("Logout")')
    page.wait_for_selector('button:has-text("Login")')

    print("9. Verify Offline (No Login)")
    page.click('button:has-text("Verify a Certificate")')
    page.wait_for_selector('text=Offline Certificate Verification')
    page.screenshot(path="docs/evidence/demo_verifier.png")
    
    context.set_offline(True)
    page.evaluate('window.dispatchEvent(new Event("offline"))')
    page.wait_for_timeout(1000)
    
    page.click('button:has-text("Load Valid Sample")')
    page.click('button:has-text("Verify Signature Offline")')
    page.wait_for_selector('text=AUTHENTIC CERTIFICATE VERIFIED')
    page.screenshot(path="docs/evidence/demo_verify_valid.png")
    
    page.click('button:has-text("Load Tampered Sample")')
    page.click('button:has-text("Verify Signature Offline")')
    page.wait_for_selector('text=INVALID / TAMPERED CERTIFICATE DETECTED!')
    page.screenshot(path="docs/evidence/demo_verify_tampered.png")

    context.close()
    browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
    print("E2E Playwright test complete. Evidence saved to docs/evidence/")
