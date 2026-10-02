# SahakarSetu Raspberry Pi Hub Setup Guide (Hardware & Software)

## 1. Overview
The **SahakarSetu Local Hub** runs on a low-power single-board computer (such as a Raspberry Pi 4 or 5) operating as a Wi-Fi Access Point (AP) and local server. It enables village training centers, PACS offices, and rural institutes to register trainees, record attendance, stream course content, and verify credentials with **ZERO internet connectivity**.

---

## 2. Recommended Hardware Specifications
- **Single Board Computer**: Raspberry Pi 4 Model B (4GB/8GB RAM) or Raspberry Pi 5.
- **Storage**: 64GB High-End Endurance MicroSD Card (Class 10 U3) or M.2 NVMe SSD via PCIe HAT.
- **Power Supply**: 5V/3A USB-C Power Bank (10,000 mAh+ recommended for 8+ hours of uninterrupted field operation).
- **Wi-Fi Access Point**: External dual-band Wi-Fi Access Point (e.g. TP-Link Nano Router or Netgear AP) connected via Ethernet to the Pi.
  > **Note**: Built-in Raspberry Pi Wi-Fi supports approximately 5-10 concurrent client connections reliably. An external USB or Ethernet Wi-Fi AP is strongly recommended for larger training batches (25-50+ trainees).

---

## 3. Software Installation on Raspberry Pi

### Step 1: Install OS & Dependencies
```bash
sudo apt update && sudo apt install -y python3-pip python3-venv sqlite3 hostapd dnsmasq
```

### Step 2: Configure Wi-Fi Access Point (`SahakarSetu-Hub`)
Edit `/etc/hostapd/hostapd.conf`:
```ini
interface=wlan0
driver=nl80211
ssid=SahakarSetu-Hub-RICM
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
```

### Step 3: Run Hub FastAPI Service
```bash
cd /opt/sahakar-setu
python3 -m venv venv
source venv/bin/activate
pip install -r services/hub/requirements.txt

# Start local hub on port 8000
python3 -m uvicorn services.hub.main:app --host 0.0.0.0 --port 8000
```

---

## 4. Running locally on a Laptop (Demo Mode)
For demonstration and evaluation without a Raspberry Pi:
```bash
# Start Hub Service
npm run start:hub

# Start Cloud Service
npm run start:cloud

# Start PWA App
npm run dev:pwa
```
Open `http://localhost:3000` in your browser.

---

## 5. Security, Auth & Provisioning Protocol
1. **Password Hash Non-Replication**:
   Password hashes are NEVER replicated across nodes or synced to central cloud servers. Sync payloads include only `account_id`, `role`, and Ed25519 `public_key`.
2. **Roster Package & Single-Use Enrolment Codes**:
   While online, the Institute Node issues single-use enrolment codes (stored as SHA-256 hashes) to the Hub. Trainees set their password on first login at that Hub. Password PBKDF2-HMAC-SHA256 hashes (600,000 iterations) reside strictly on that specific Hub.
3. **Lost Hub Recovery Note**:
   Because password hashes are stored exclusively on local hub hardware for zero-knowledge privacy, **a lost or physically destroyed hub requires re-provisioning** of enrolment codes for attached field trainees.
4. **Key Re-Binding**:
   If a learner loses their key pair, key re-binding requires a trainer-signed `KEY_REBOUND` event audit-logged at the hub. Silent key recovery is strictly disallowed.

