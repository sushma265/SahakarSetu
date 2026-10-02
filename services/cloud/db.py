import sqlite3
import json
import os
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse

DATABASE_URL = os.environ.get("DATABASE_URL")
CLOUD_DB_PATH = os.environ.get("CLOUD_DB_PATH", "services/cloud/cloud_data.db")

def connect_db():
    if DATABASE_URL and DATABASE_URL.startswith("postgres"):
        import psycopg2
        return psycopg2.connect(DATABASE_URL), "postgres"
    return sqlite3.connect(CLOUD_DB_PATH), "sqlite"

def execute_query(conn, db_type, query, params=(), commit=False):
    cursor = DBCursor(conn, db_type)
    if db_type == "postgres":
        query = query.replace("?", "%s")
        # Very naive translation for INSERT OR REPLACE
        if "INSERT OR REPLACE INTO institutions" in query:
            query = query.replace("INSERT OR REPLACE INTO institutions (id, name, type, parent_id) VALUES (%s, %s, %s, %s)",
                                  "INSERT INTO institutions (id, name, type, parent_id) VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, type=EXCLUDED.type, parent_id=EXCLUDED.parent_id")
        elif "INSERT OR REPLACE INTO programmes" in query:
            query = query.replace("INSERT OR REPLACE INTO programmes (id, title, type, duration, delivery_mode, workflow_state) VALUES (%s, %s, %s, %s, %s, %s)",
                                  "INSERT INTO programmes (id, title, type, duration, delivery_mode, workflow_state) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET title=EXCLUDED.title, type=EXCLUDED.type, duration=EXCLUDED.duration, delivery_mode=EXCLUDED.delivery_mode, workflow_state=EXCLUDED.workflow_state")
        elif "INSERT OR REPLACE INTO nominations" in query:
            query = query.replace("INSERT OR REPLACE INTO nominations (id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                                  "INSERT INTO nominations (id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET status=EXCLUDED.status")
        elif "INSERT OR REPLACE INTO learner_keys" in query:
            query = query.replace("INSERT OR REPLACE INTO learner_keys (learner_id, public_key) VALUES (%s, %s)",
                                  "INSERT INTO learner_keys (learner_id, public_key) VALUES (%s, %s) ON CONFLICT (learner_id) DO UPDATE SET public_key=EXCLUDED.public_key")
        elif "INSERT OR REPLACE INTO learner_consent" in query:
            query = query.replace("INSERT OR REPLACE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (%s, %s, %s)",
                                  "INSERT INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (%s, %s, %s) ON CONFLICT (learner_id) DO UPDATE SET consent_given=EXCLUDED.consent_given, shared_skills=EXCLUDED.shared_skills")
        elif "INSERT OR REPLACE INTO quarantined_events" in query:
            query = query.replace("INSERT OR REPLACE INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'QUARANTINED', %s)",
                                  "INSERT INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'QUARANTINED', %s) ON CONFLICT (id) DO UPDATE SET status=EXCLUDED.status")

    cursor.execute(query, params)
    if commit:
        conn.commit()
    return cursor


class DBCursor:
    def __init__(self, conn, db_type):
        self.cursor = conn.cursor()
        self.db_type = db_type
        
    def execute(self, query, params=()):
        if self.db_type == "postgres":
            query = query.replace("?", "%s")
            if "INSERT OR REPLACE INTO institutions" in query:
                query = query.replace("INSERT OR REPLACE INTO institutions (id, name, type, parent_id) VALUES (%s, %s, %s, %s)", "INSERT INTO institutions (id, name, type, parent_id) VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, type=EXCLUDED.type, parent_id=EXCLUDED.parent_id")
            elif "INSERT OR REPLACE INTO programmes" in query:
                query = query.replace("INSERT OR REPLACE INTO programmes (id, title, type, duration, delivery_mode, workflow_state) VALUES (%s, %s, %s, %s, %s, %s)", "INSERT INTO programmes (id, title, type, duration, delivery_mode, workflow_state) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET title=EXCLUDED.title, type=EXCLUDED.type, duration=EXCLUDED.duration, delivery_mode=EXCLUDED.delivery_mode, workflow_state=EXCLUDED.workflow_state")
            elif "INSERT OR REPLACE INTO nominations" in query:
                query = query.replace("INSERT OR REPLACE INTO nominations (id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status) VALUES (%s, %s, %s, %s, %s, %s, %s)", "INSERT INTO nominations (id, sponsoring_org_id, sponsoring_org_name, candidate_name, candidate_phone, programme_id, status) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET status=EXCLUDED.status")
            elif "INSERT OR REPLACE INTO learner_keys" in query:
                query = query.replace("INSERT OR REPLACE INTO learner_keys (learner_id, public_key) VALUES (%s, %s)", "INSERT INTO learner_keys (learner_id, public_key) VALUES (%s, %s) ON CONFLICT (learner_id) DO UPDATE SET public_key=EXCLUDED.public_key")
            elif "INSERT OR REPLACE INTO learner_consent" in query:
                query = query.replace("INSERT OR REPLACE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (%s, %s, %s)", "INSERT INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (%s, %s, %s) ON CONFLICT (learner_id) DO UPDATE SET consent_given=EXCLUDED.consent_given, shared_skills=EXCLUDED.shared_skills")
            elif "INSERT OR REPLACE INTO quarantined_events" in query:
                query = query.replace("INSERT OR REPLACE INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'QUARANTINED', %s)", "INSERT INTO quarantined_events (id, device_id, learner_id, programme_id, type, payload, hlc, sig, status, reason) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'QUARANTINED', %s) ON CONFLICT (id) DO UPDATE SET status=EXCLUDED.status")
            
        self.cursor.execute(query, params)
        
    def fetchall(self):
        return self.cursor.fetchall()
        
    def fetchone(self):
        return self.cursor.fetchone()
        
    @property
    def rowcount(self):
        return self.cursor.rowcount

def connect_db(db_path=None):
    if DATABASE_URL and DATABASE_URL.startswith("postgres"):
        import psycopg2
        conn = psycopg2.connect(DATABASE_URL)
        return conn, "postgres"
    
    conn = sqlite3.connect(CLOUD_DB_PATH)
    return conn, "sqlite"

def init_db(db_path: str = CLOUD_DB_PATH):
    conn, db_type = connect_db(db_path)
    cursor = DBCursor(conn, db_type)

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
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
            synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learner_keys (
            learner_id TEXT PRIMARY KEY,
            public_key TEXT NOT NULL
    )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learner_consent (
            learner_id TEXT PRIMARY KEY,
            consent_given INTEGER DEFAULT 1,
            shared_skills TEXT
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

def save_event(event_dict: Dict[str, Any], db_path: str = CLOUD_DB_PATH) -> bool:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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
    except Exception as e:
        if 'IntegrityError' in str(type(e)) or 'UNIQUE constraint failed' in str(e):
            return False
        raise e
    finally:
        conn.close()

def get_all_events(db_path: str = CLOUD_DB_PATH) -> List[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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

def register_key(learner_id: str, public_key: str, db_path: str = CLOUD_DB_PATH):
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("INSERT OR REPLACE INTO learner_keys (learner_id, public_key) VALUES (?, ?)", (learner_id, public_key))
    conn.commit()
    conn.close()

def get_keys(db_path: str = CLOUD_DB_PATH) -> Dict[str, str]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("SELECT learner_id, public_key FROM learner_keys")
    rows = cursor.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

def set_consent(learner_id: str, consent: bool, shared_skills: List[str], db_path: str = CLOUD_DB_PATH):
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("INSERT OR REPLACE INTO learner_consent (learner_id, consent_given, shared_skills) VALUES (?, ?, ?)",
                   (learner_id, 1 if consent else 0, json.dumps(shared_skills)))
    conn.commit()
    conn.close()

def get_consents(db_path: str = CLOUD_DB_PATH) -> Dict[str, Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("SELECT learner_id, consent_given, shared_skills FROM learner_consent")
    rows = cursor.fetchall()
    conn.close()
    res = {}
    for r in rows:
        try:
            skills = json.loads(r[2]) if r[2] else []
            res[r[0]] = {"consent": bool(r[1]), "skills": skills}
        except json.JSONDecodeError:
            res[r[0]] = {"consent": False, "skills": []}
    return res

def get_institutions(db_path: str = CLOUD_DB_PATH) -> List[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("SELECT id, name, type, parent_id FROM institutions")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "type": r[2], "parent_id": r[3]} for r in rows]

def get_programmes(db_path: str = CLOUD_DB_PATH) -> List[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("SELECT id, title, type, duration, delivery_mode, workflow_state FROM programmes")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1], "type": r[2], "duration": r[3], "delivery_mode": r[4], "workflow_state": r[5]} for r in rows]

def update_programme_workflow(prog_id: str, new_state: str, db_path: str = CLOUD_DB_PATH) -> bool:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("UPDATE programmes SET workflow_state = ? WHERE id = ?", (new_state, prog_id))
    affected = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return affected

def get_nominations(db_path: str = CLOUD_DB_PATH) -> List[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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

def save_nomination(nom: Dict[str, Any], db_path: str = CLOUD_DB_PATH) -> bool:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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

def update_nomination_status(nom_id: str, new_status: str, db_path: str = CLOUD_DB_PATH) -> bool:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("UPDATE nominations SET status = ? WHERE id = ?", (new_status, nom_id))
    affected = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return affected

def save_quarantined_event(event_dict: Dict[str, Any], reason: str, db_path: str = CLOUD_DB_PATH) -> bool:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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

def get_quarantined_events(db_path: str = CLOUD_DB_PATH) -> List[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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

def get_quarantined_count(db_path: str = CLOUD_DB_PATH) -> int:
    init_db(db_path)
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("SELECT COUNT(*) FROM quarantined_events WHERE status = 'QUARANTINED'")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def update_quarantined_status(event_id: str, new_status: str, db_path: str = CLOUD_DB_PATH) -> Optional[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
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








def save_user(user_id: str, username: str, password_hash: str, role: str) -> bool:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    try:
        cursor.execute(
            "INSERT INTO users (id, username, password_hash, role) VALUES (?, ?, ?, ?)",
            (user_id, username, password_hash, role)
    )
        conn.commit()
        return True
    except Exception as e:
        if 'IntegrityError' in str(type(e)) or 'UNIQUE constraint failed' in str(e):
            return False
        raise e
    finally:
        conn.close()

def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    conn, db_type = connect_db()
    cursor = DBCursor(conn, db_type)
    cursor.execute("SELECT id, username, password_hash, role FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "id": row[0],
            "username": row[1],
            "password_hash": row[2],
            "role": row[3]
        }
    return None
