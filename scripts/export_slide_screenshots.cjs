const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT_DIR = path.resolve(__dirname, '..');
const SLIDES_DIR = path.join(ROOT_DIR, 'docs', 'evidence', 'slides');
fs.mkdirSync(SLIDES_DIR, { recursive: true });

const PWA_URL = 'http://localhost:3000';

async function exportScreenshots() {
  console.log('\n[+] Exporting 6 clean light-theme screenshots at 1280x720 to docs/evidence/slides/...');

  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await ctx.newPage();

  await page.goto(PWA_URL);
  await page.waitForTimeout(1000);

  // 1. Trainee My Learning (offline switch)
  await page.click('button:has-text("Trainee")');
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c1_trainee_offline.png') });

  // 2. Quiz View
  await page.click('button:has-text("Quiz & Assessment")');
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c1_quiz.png') });

  // 3. Sync status panel with resolved conflict
  await page.click('button:has-text("Hub / Inst")');
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c1_sync_conflict.png') });

  // 4. Certificate with QR
  await page.click('button:has-text("Trainee")');
  await page.waitForTimeout(300);
  await page.click('button:has-text("Certificates")');
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c2_cert_qr.png') });

  // 5. Offline Verify (valid and tampered view)
  await page.click('button:has-text("Offline Verify")');
  await page.waitForTimeout(300);
  await page.click('button:has-text("Load Valid Sample")');
  await page.click('button:has-text("Verify Signature Offline")');
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c2_verify_offline.png') });

  // 6. Admin aggregate dashboard
  await page.click('button:has-text("NCCT Admin")');
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c3_admin_aggregates.png') });

  console.log('[+] Successfully exported all 6 light-theme screenshots to docs/evidence/slides/!');
  await browser.close();
}

exportScreenshots().catch(err => {
  console.error('[-] Screenshot export error:', err);
  process.exit(1);
});
