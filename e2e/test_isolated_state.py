import os
from playwright.sync_api import sync_playwright
import time

import subprocess

def run(playwright):
    print("Running reset_demo.py to ensure clean DB...")
    subprocess.run(["python", "scripts/reset_demo.py"], check=True)

    browser = playwright.chromium.launch(headless=True)
    context1 = browser.new_context()
    page1 = context1.new_page()
    
    context2 = browser.new_context()
    page2 = context2.new_page()
    
    u1 = "user1_" + str(int(time.time()))
    u2 = "user2_" + str(int(time.time()))
    
    print("1. Signup and Login as Trainee 1 (user1)")
    page1.goto("http://localhost:3000/")
    page1.click('button:has-text("Don\'t have an account?")')
    page1.fill('input[type="text"]', u1)
    page1.fill('input[type="password"]', 'password123')
    page1.select_option('select', 'trainee')
    page1.click('button:has-text("Sign Up")')
    page1.wait_for_selector('text=Signup successful')
    page1.fill('input[type="text"]', u1)
    page1.fill('input[type="password"]', 'password123')
    page1.click('button:has-text("Login")')
    page1.wait_for_selector('text=My Course & Player')

    print("2. Signup and Login as Trainee 2 (user2)")
    page2.goto("http://localhost:3000/")
    page2.click('button:has-text("Don\'t have an account?")')
    page2.fill('input[type="text"]', u2)
    page2.fill('input[type="password"]', 'password123')
    page2.select_option('select', 'trainee')
    page2.click('button:has-text("Sign Up")')
    page2.wait_for_selector('text=Signup successful')
    page2.fill('input[type="text"]', u2)
    page2.fill('input[type="password"]', 'password123')
    page2.click('button:has-text("Login")')
    page2.wait_for_selector('text=My Course & Player')

    print("3. Assert they see their own names")
    content1 = page1.content()
    content2 = page2.content()
    assert u1 in content1, "Trainee 1 name not found in dashboard"
    assert u2 in content2, "Trainee 2 name not found in dashboard"
    
    print("4. Trainee 1 completes a lesson")
    try:
        page1.click('button:has-text("Mark Lesson Completed")', timeout=2000)
        page1.wait_for_timeout(1000)
    except:
        pass
    
    # Reload page2 to ensure progress isn't leaked
    page2.reload()
    page2.wait_for_selector('text=My Course & Player')
    
    progress1 = page1.locator('text=33%').count() > 0 or page1.locator('text=Completed & Signed').count() > 0
    progress2 = page2.locator('text=0%').count() > 0 and page2.locator('text=Completed & Signed').count() == 0
    
    print("Trainee 1 progress exists:", progress1)
    print("Trainee 2 progress zero:", progress2)
    
    assert progress1, "Trainee 1 didn't get progress"
    assert progress2, "Trainee 2 erroneously got progress from Trainee 1"
    
    print("PASS: test_isolated_state passed. Two different accounts see only their own progress and names.")

    context1.close()
    context2.close()
    browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
