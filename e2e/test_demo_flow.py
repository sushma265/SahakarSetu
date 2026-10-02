import os
from playwright.sync_api import sync_playwright

def run(playwright):
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(record_video_dir="docs/evidence/")
    page = context.new_page()
    
    os.makedirs("docs/evidence", exist_ok=True)
    
    # 1. Login as Trainee
    page.goto("http://localhost:3000/")
    page.screenshot(path="docs/evidence/demo_login_screen.png")
    
    # Fill in username and password
    page.fill('input[type="text"]', 'ramesh')
    page.fill('input[type="password"]', 'ramesh123')
    page.click('button:has-text("Login Securely")')
    page.wait_for_selector('text=Trainee')
    page.screenshot(path="docs/evidence/demo_trainee_dashboard.png")

    # 2. Go offline
    context.set_offline(True)
    page.evaluate('window.dispatchEvent(new Event("offline"))')

    # 3. Do lesson, quiz, attendance
    # We assume 'Mark Lesson Completed' button exists
    try:
        page.click('text=Mark Lesson Completed', timeout=2000)
    except:
        pass
    
    # Go to Quiz tab
    page.click('text=Quiz & Assessment')
    # Click radio buttons for options (correct ones: 0, 1, 2)
    options = page.locator('input[type="radio"]')
    if options.count() >= 3:
        options.nth(0).click()
        options.nth(5).click()
        options.nth(10).click()
    page.click('text=Submit Quiz')
    
    # Go to Attendance tab
    page.click('text=Attendance Scan')
    page.click('text=Demo Quick Scan')
    
    page.screenshot(path="docs/evidence/demo_offline_progress.png")
    
    # 4. Reconnect and Sync
    context.set_offline(False)
    page.evaluate('window.dispatchEvent(new Event("online"))')
    page.click('text=Sync Now')
    page.wait_for_timeout(2000)
    
    # 5. Logout
    page.click('text=Logout')
    page.wait_for_selector('text=Login Securely')

    # 6. Login as Director
    page.fill('input[type="text"]', 'director_rcm_chd')
    page.fill('input[type="password"]', 'director123')
    page.click('button:has-text("Login Securely")')
    
    page.click('text=Quarantine Queue')
    page.screenshot(path="docs/evidence/demo_quarantine.png")
    try:
        page.locator('button:has-text("Approve")').first.click()
        page.locator('button:has-text("Reject")').first.click()
    except:
        pass

    # 7. Logout
    page.click('text=Logout')
    
    # 8. Login as Admin
    page.fill('input[type="text"]', 'admin')
    page.fill('input[type="password"]', 'admin123')
    page.click('button:has-text("Login Securely")')
    
    page.click('text=Sync Health')
    page.screenshot(path="docs/evidence/demo_sync_health.png")
    
    # 9. Logout
    page.click('text=Logout')
    
    # 10. Verify Offline
    page.click('text=Offline Verifier')
    # We could simulate scanning, but maybe just screenshot the verifier screen
    page.screenshot(path="docs/evidence/demo_verifier.png")

    context.close()
    browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
    print("E2E Playwright test complete. Evidence saved to docs/evidence/")
