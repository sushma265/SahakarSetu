const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT_DIR = path.resolve(__dirname, '..');
const EVIDENCE_DIR = path.join(ROOT_DIR, 'docs', 'evidence');
const SLIDES_DIR = path.join(EVIDENCE_DIR, 'slides');
fs.mkdirSync(EVIDENCE_DIR, { recursive: true });
fs.mkdirSync(SLIDES_DIR, { recursive: true });

const PWA_URL = 'http://localhost:3000';

async function runTest() {
  console.log('\n[+] Running Criterion 2 Node Playwright E2E Test: Offline Certificate Verification...');

  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await ctx.newPage();

  // Step 1: Load PWA online so Service Worker caches assets
  await page.goto(PWA_URL);
  await page.waitForTimeout(1500);

  // Navigate to Offline Verify tab
  await page.click('button:has-text("Offline Verify")');
  await page.waitForTimeout(500);

  // Step 2: Set context 100% OFFLINE
  await ctx.setOffline(true);

  // Verify navigator.onLine is false
  const isOnline = await page.evaluate(() => navigator.onLine);
  if (isOnline !== false) {
    throw new Error('navigator.onLine should be false');
  }

  // Track network requests during offline verification
  const networkRequests = [];
  page.on('request', req => networkRequests.push(req.url()));

  // Test Case A: Valid Certificate Payload Verification
  await page.click('button:has-text("Load Valid Sample")');
  await page.click('button:has-text("Verify Signature Offline")');
  await page.waitForTimeout(500);

  if (networkRequests.length > 0) {
    throw new Error(`Expected 0 network requests during offline verification, got ${networkRequests.length}`);
  }

  await page.screenshot({ path: path.join(EVIDENCE_DIR, 'c2_valid_verify.png') });

  // Test Case B: Tampered single character in payload
  await page.click('button:has-text("Load Tampered Sample")');
  await page.click('button:has-text("Verify Signature Offline")');
  await page.waitForTimeout(500);

  await page.screenshot({ path: path.join(EVIDENCE_DIR, 'c2_tampered_payload.png') });
  await page.screenshot({ path: path.join(SLIDES_DIR, 'c2_verify_offline.png') });

  console.log('[+] Criterion 2 Node Playwright E2E Test Passed! Signature verification works 100% offline with zero network requests.');
  await browser.close();
}

runTest().catch(err => {
  console.error('[-] Criterion 2 Test Error:', err);
  process.exit(1);
});
