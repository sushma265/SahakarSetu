import os
import sqlite3
import json
import uuid
import sys
import hashlib
from datetime import datetime, timedelta

def get_hlc():
    return f"{datetime.utcnow().isoformat()}Z-seed-node"

def hash_pwd(password):
    salt = b"demo_salt_123456"
    salt_hex = salt.hex()
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 600000).hex()
    return f"pbkdf2_sha256${salt_hex}${pwd_hash}"

def seed():
    db_url = os.environ.get("DATABASE_URL")
    if db_url and not ("localhost" in db_url or "127.0.0.1" in db_url or "sqlite" in db_url):
        print("ERROR: DATABASE_URL is set to a remote or production database. Refusing to seed.")
        sys.exit(1)
        
    os.makedirs('services/cloud', exist_ok=True)
    os.makedirs('services/hub', exist_ok=True)
    
    # We will seed both hub and cloud for local demo purposes
    for db_path in ['services/cloud/cloud_data.db', 'services/hub/hub_data.db']:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # 1. Seed Accounts
        accounts = [
            ("ramesh", "ramesh123", "trainee"),
            ("trainer1", "trainer123", "trainer"),
            ("director_rcm_chd", "director123", "institute_director"),
            ("admin", "admin123", "ncct_admin"),
            ("employer1", "employer123", "employer"),
            ("sponsor1", "sponsor123", "sponsoring_org"),
        ]
        
        for username, pwd, role in accounts:
            c.execute("INSERT OR IGNORE INTO users (id, username, password_hash, role) VALUES (?, ?, ?, ?)",
                      (str(uuid.uuid4()), username, hash_pwd(pwd), role))
        
        # 2. Seed Employer Candidates
        c.execute('''CREATE TABLE IF NOT EXISTS learner_consent (
            learner_id TEXT PRIMARY KEY,
            consent_given INTEGER DEFAULT 1,
            shared_skills TEXT
        )''')
        c.execute("INSERT OR IGNORE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                  ("learner_1", 1, '["Digital Financial Literacy", "UPI", "PACS Operations"]'))
        c.execute("INSERT OR IGNORE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                  ("learner_2", 1, '["Digital Financial Literacy", "Accounting"]'))
        c.execute("INSERT OR IGNORE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                  ("learner_3", 0, "[]"))
        c.execute("INSERT OR IGNORE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                  ("learner_4", 0, "[]"))
        c.execute("INSERT OR IGNORE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                  ("learner_5", 0, "[]"))
        # Add a malformed one for the test
        c.execute("INSERT OR IGNORE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                  ("learner_malformed", 1, "invalid_json_data"))
        
        # 3. Seed Programme
        c.execute("INSERT OR IGNORE INTO programmes (id, title, type, duration, delivery_mode, workflow_state) VALUES (?, ?, ?, ?, ?, ?)",
                  ("prog_pacs_01", "PACS Operations & DFL", "MDP", "3 Days", "Offline", "approved"))
        
        # 4. Seed Quarantined Event (Out of Window)
        q_id = str(uuid.uuid4())
        payload = json.dumps({"session_id": "day_2_session", "scanned_at": (datetime.utcnow() - timedelta(days=1)).isoformat()})
        c.execute("INSERT OR IGNORE INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (q_id, "hub_rpi_01", "learner_1", "prog_pacs_01", "ATTENDANCE_SCANNED", payload, get_hlc(), "mock_sig", "QUARANTINED", "OUT_OF_WINDOW_OR_EXPIRED"))
        
        # 5. Seed Quarantined Event (Unknown Key)
        q_id2 = str(uuid.uuid4())
        c.execute("INSERT OR IGNORE INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (q_id2, "hub_rpi_01", "learner_8", "prog_pacs_01", "ATTENDANCE_SCANNED", payload, get_hlc(), "bad_sig", "QUARANTINED", "UNKNOWN_KEY"))

        conn.commit()
        conn.close()

if __name__ == "__main__":
    seed()
    print("Seeded demo data successfully.")
