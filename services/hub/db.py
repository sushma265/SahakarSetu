import sqlite3
import json
import os
from typing import List, Dict, Any, Optional, Tuple
from packages.protocol.python.merge import EventLog
from packages.protocol.python.crypto import HLC, generate_uuidv7

HUB_DB_PATH = os.environ.get("HUB_DB_PATH", "services/hub/hub_data.db")

def init_db(db_path: str = HUB_DB_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA synchronous=FULL;")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            device_id TEXT NOT NULL,
            learner_id TEXT NOT NULL,
            programme_id TEXT NOT NULL,
            type TEXT NOT NULL,
            payload TEXT NOT NULL,
            hlc TEXT NOT NULL,
            sig TEXT NOT NULL,
            received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learner_keys (
            learner_id TEXT PRIMARY KEY,
            public_key TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id TEXT PRIMARY KEY,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            action TEXT NOT NULL,
            details TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS institutions (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            parent_id TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS programmes (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            type TEXT NOT NULL,
            duration TEXT NOT NULL,
            delivery_mode TEXT NOT NULL,
            workflow_state TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS nominations (
            id TEXT PRIMARY KEY,
            sponsoring_org_id TEXT NOT NULL,
            sponsoring_org_name TEXT NOT NULL,
            candidate_name TEXT NOT NULL,
            candidate_phone TEXT NOT NULL,
            programme_id TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quarantined_events (
            id TEXT PRIMARY KEY,
            device_id TEXT NOT NULL,
            learner_id TEXT NOT NULL,
            programme_id TEXT NOT NULL,
            type TEXT NOT NULL,
            payload TEXT NOT NULL,
            hlc TEXT NOT NULL,
            sig TEXT NOT NULL,
            status TEXT DEFAULT 'QUARANTINED',
            reason TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enrolment_codes (
            code_hash TEXT PRIMARY KEY,
            learner_id TEXT NOT NULL,
            is_used INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS local_passwords (
            learner_id TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    from packages.protocol.python.institutions import INSTITUTIONS_SEED
    for inst in INSTITUTIONS_SEED:
        cursor.execute("INSERT OR REPLACE INTO institutions (id, name, type, parent_id) VALUES (?, ?, ?, ?)",
                       (inst["id"], inst["name"], inst["type"], inst["parent_id"]))
    from packages.protocol.python.programmes import SEED_PROGRAMMES, SEED_NOMINATIONS
    for p in SEED_PROGRAMMES:
        cursor.execute("INSERT OR REPLACE INTO programmes (id, title, type, duration, delivery_mode, workflow_state) VALUES (?, ?, ?, ?, ?, ?)",
                       (p["id"], p["title"], p["type"], p["duration"], p["delivery_mode"], p["workflow_state"]))
    for n in SEED_NOMINATIONS:
        cursor.execute("INSERT OR REPLACE INTO nominations (id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (n["id"], n["sponsoring_org_id"], n["sponsoring_org_name"], n["candidate_name"], n["candidate_phone"], n["programme_id"], n["status"]))
    conn.commit()
    conn.close()

def save_event(event_dict: Dict[str, Any], db_path: str = HUB_DB_PATH) -> bool:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO events (id, device_id, learner_id, programme_id, type, payload, hlc, sig)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event_dict["id"],
            event_dict["device_id"],
            event_dict["learner_id"],
            event_dict["programme_id"],
            event_dict["type"],
            json.dumps(event_dict["payload"]),
            event_dict["hlc"],
            event_dict["sig"]
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Idempotent duplicate
        return False
    finally:
        conn.close()

def get_all_events(db_path: str = HUB_DB_PATH) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, device_id, learner_id, programme_id, type, payload, hlc, sig FROM events ORDER BY hlc ASC")
    rows = cursor.fetchall()
    conn.close()
    
    result = []
    for r in rows:
        result.append({
            "id": r[0],
            "device_id": r[1],
            "learner_id": r[2],
            "programme_id": r[3],
            "type": r[4],
            "payload": json.loads(r[5]),
            "hlc": r[6],
            "sig": r[7]
        })
    return result

def register_key(learner_id: str, public_key: str, db_path: str = HUB_DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO learner_keys (learner_id, public_key) VALUES (?, ?)", (learner_id, public_key))
    conn.commit()
    conn.close()

def get_keys(db_path: str = HUB_DB_PATH) -> Dict[str, str]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT learner_id, public_key FROM learner_keys")
    rows = cursor.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

def log_audit(action: str, details: str, db_path: str = HUB_DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO audit_logs (id, action, details) VALUES (?, ?, ?)", (generate_uuidv7(), action, details))
    conn.commit()
    conn.close()

def get_institutions(db_path: str = HUB_DB_PATH) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, type, parent_id FROM institutions")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "type": r[2], "parent_id": r[3]} for r in rows]

def get_programmes(db_path: str = HUB_DB_PATH) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, type, duration, delivery_mode, workflow_state FROM programmes")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1], "type": r[2], "duration": r[3], "delivery_mode": r[4], "workflow_state": r[5]} for r in rows]

def update_programme_workflow(prog_id: str, new_state: str, db_path: str = HUB_DB_PATH) -> bool:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("UPDATE programmes SET workflow_state = ? WHERE id = ?", (new_state, prog_id))
    affected = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return affected

def get_nominations(db_path: str = HUB_DB_PATH) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status FROM nominations")
    rows = cursor.fetchall()
    conn.close()
    return [{
        "id": r[0],
        "sponsoring_org_id": r[1],
        "sponsoring_org_name": r[2],
        "candidate_name": r[3],
        "candidate_phone": r[4],
        "programme_id": r[5],
        "status": r[6]
    } for r in rows]

def save_nomination(nom: Dict[str, Any], db_path: str = HUB_DB_PATH) -> bool:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO nominations (id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        nom["id"],
        nom["sponsoring_org_id"],
        nom.get("sponsoring_org_name", nom["sponsoring_org_id"]),
        nom["candidate_name"],
        nom["candidate_phone"],
        nom["programme_id"],
        nom.get("status", "pending")
    ))
    conn.commit()
    conn.close()
    return True

def update_nomination_status(nom_id: str, new_status: str, db_path: str = HUB_DB_PATH) -> bool:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("UPDATE nominations SET status = ? WHERE id = ?", (new_status, nom_id))
    affected = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return affected

def save_quarantined_event(event_dict: Dict[str, Any], reason: str, db_path: str = HUB_DB_PATH) -> bool:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'QUARANTINED', ?)
        """, (
            event_dict["id"],
            event_dict["device_id"],
            event_dict["learner_id"],
            event_dict["programme_id"],
            event_dict["type"],
            json.dumps(event_dict["payload"]),
            event_dict["hlc"],
            event_dict["sig"],
            reason
        ))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def get_quarantined_events(db_path: str = HUB_DB_PATH) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason, created_at FROM quarantined_events")
    rows = cursor.fetchall()
    conn.close()
    return [{
        "id": r[0],
        "device_id": r[1],
        "learner_id": r[2],
        "programme_id": r[3],
        "type": r[4],
        "payload": json.loads(r[5]),
        "hlc": r[6],
        "sig": r[7],
        "status": r[8],
        "reason": r[9],
        "created_at": r[10]
    } for r in rows]

def get_quarantined_count(db_path: str = HUB_DB_PATH) -> int:
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM quarantined_events WHERE status = 'QUARANTINED'")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def update_quarantined_status(event_id: str, new_status: str, db_path: str = HUB_DB_PATH) -> Optional[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, device_id, learner_id, programme_id, type, payload, hlc, sig, reason FROM quarantined_events WHERE id = ?", (event_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None
    cursor.execute("UPDATE quarantined_events SET status = ? WHERE id = ?", (new_status, event_id))
    conn.commit()
    conn.close()
    return {
        "id": row[0],
        "device_id": row[1],
        "learner_id": row[2],
        "programme_id": row[3],
        "type": row[4],
        "payload": json.loads(row[5]),
        "hlc": row[6],
        "sig": row[7],
        "reason": row[8],
        "status": new_status
    }

def save_enrolment_code_hash(code_hash: str, learner_id: str, db_path: str = HUB_DB_PATH):
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO enrolment_codes (code_hash, learner_id, is_used) VALUES (?, ?, 0)", (code_hash, learner_id))
    conn.commit()
    conn.close()

def use_enrolment_code(code_hash: str, db_path: str = HUB_DB_PATH) -> Optional[str]:
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT learner_id, is_used FROM enrolment_codes WHERE code_hash = ?", (code_hash,))
    row = cursor.fetchone()
    if not row or row[1] == 1:
        conn.close()
        return None
    cursor.execute("UPDATE enrolment_codes SET is_used = 1 WHERE code_hash = ?", (code_hash,))
    conn.commit()
    conn.close()
    return row[0]

def save_local_password(learner_id: str, password_hash: str, db_path: str = HUB_DB_PATH):
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO local_passwords (learner_id, password_hash) VALUES (?, ?)", (learner_id, password_hash))
    conn.commit()
    conn.close()

def get_local_password(learner_id: str, db_path: str = HUB_DB_PATH) -> Optional[str]:
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM local_passwords WHERE learner_id = ?", (learner_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def save_user(user_id: str, username: str, password_hash: str, role: str, db_path: str = HUB_DB_PATH) -> bool:
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (id, username, password_hash, role) VALUES (?, ?, ?, ?)",
            (user_id, username, password_hash, role)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_by_username(username: str, db_path: str = HUB_DB_PATH) -> Optional[Dict[str, Any]]:
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, password_hash, role FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "username": row[1], "password_hash": row[2], "role": row[3]}
    return None
