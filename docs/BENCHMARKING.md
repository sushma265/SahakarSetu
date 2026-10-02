# SahakarSetu Benchmarking & Performance Measurement Guide

This document specifies the standard procedures for measuring cryptographic latency, event log deterministic merge plus domain validation performance, bundle size, and throttled page load times.

---

## 1. Microbenchmarking Cryptographic Operations

### A. Python Protocol Signature Verification
Run the python metrics benchmark harness:
```bash
python scripts/metrics.py
```
This measures:
- 1,000 events merge latency without signature verification (median of 20 runs).
- 1,000 events signature verification latency (median of 20 runs).
- Per-certificate verification latency.

### B. In-Browser / Node JS Verification Latency
1. Open the PWA at `http://localhost:3000`.
2. Click the `/bench` tab in the top navigation bar.
3. Click **Run In-Browser Benchmark (N=1000 Certs)**.
4. The page computes median and 95th percentile (p95) verification latency using `performance.now()`.
5. *Note*: Report the exact browser name and host OS. Indicate whether testing was performed on desktop Chrome or a physical low-end Android mobile phone.

---

## 2. PWA Page Load Under Network & CPU Throttling

### Manual Measurement Procedure (Chrome DevTools):
1. Build the production PWA app:
   ```bash
   npm --prefix apps/pwa run build
   npm --prefix apps/pwa run preview
   ```
2. Open Chrome in Incognito mode and navigate to `http://localhost:4173` (or `http://localhost:3000`).
3. Open **Chrome DevTools** (`F12` or `Ctrl+Shift+I`) \(\rightarrow\) **Performance** tab.
4. Set **Network throttling** to `Slow 4G` (or `Fast 4G`).
5. Set **CPU throttling** to `4x slowdown`.
6. Click **Reload and record** (`Ctrl+Shift+E`).
7. Record the **Largest Contentful Paint (LCP)** and **First Contentful Paint (FCP)** values.

---

## 3. Bundle Size Measurement
To report both raw and gzipped production bundle sizes:
```bash
npm --prefix apps/pwa run build
```
Inspect `dist/assets/index-*.js`:
- Raw bundle size: `dist/assets/index-*.js` bytes / 1024.
- Gzipped bundle size: `gzip -c dist/assets/index-*.js | wc -c` / 1024.
