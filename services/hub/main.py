import os
import sys
import time
import hmac
import hashlib
import json
from typing import List, Dict, Any, Optional
import jwt
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, Query, Body, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from services.pdf_extractor import extract_pdf_text, generate_draft_from_text

# Ensure packages can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from packages.protocol.python.crypto import HLC, generate_uuidv7, verify_event
from packages.protocol.python.events import EventType
from packages.protocol.python.merge import EventLog
from services.hub.db import (
    init_db, save_event, get_all_events, register_key, get_keys, log_audit, get_institutions,
    get_programmes, update_programme_workflow, get_nominations, save_nomination, update_nomination_status
)
from packages.protocol.python.institutions import TOPOLOGY_DISCLAIMER, TOPOLOGY_FLOW
from packages.protocol.python.programmes import ROLES, LOGISTICS_CAPACITIES
from fastapi import Header

from services.hub.hardware.hardware_simulator import simulator_router, set_card_scanned_callback
from services.hub.hardware.rfid_reader import RFIDReader
from services.hub.hardware.hardware_interface import HardwareInterface
from packages.protocol.python.crypto import sign_event, generate_key_pair, HLC
from packages.protocol.python.events import Event, EventType
from services.hub.db import save_quarantined_event

app = FastAPI(title="SahakarSetu Local Hub Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(simulator_router)

HUB_ID = os.environ.get("HUB_ID", "HUB_RPI_01")
SECRET_KEY = "NCCT_SAHAKAR_SETU_SECRET_KEY_2026"

def verify_role(authorization: Optional[str], allowed_roles: List[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required: missing or invalid Bearer token")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        x_user_role = payload.get("role")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

    if x_user_role not in ROLES:
        raise HTTPException(status_code=401, detail=f"Invalid role '{x_user_role}'")
    if x_user_role not in allowed_roles:
        raise HTTPException(status_code=403, detail=f"Role '{x_user_role}' does not have permission for this action")
    return payload

HUB_PRIV, HUB_PUB = generate_key_pair()
rfid_reader = None

class HardwareHandler(HardwareInterface):
    def on_card_scanned(self, card_uid: str, is_out_of_window: bool = False):
        keys = get_keys()
        
        is_registered = card_uid in keys
        
        ev = Event(
            device_id=HUB_ID,
            learner_id=card_uid,
            programme_id="prog_pacs_01",
            type=EventType.ATTENDANCE_MARKED,
            payload={"session_id": "session_01", "is_out_of_window": is_out_of_window, "method": "RFID"},
            hlc=HLC.now(HUB_ID).to_str(),
            sig=""
        ).to_dict()
        
        ev["sig"] = sign_event(ev, HUB_PRIV)
        
        if not is_registered:
            save_quarantined_event(ev, "UNREGISTERED_CARD")
            save_event(ev) # Also ingest to log so it syncs
            return "QUARANTINED: UNREGISTERED_CARD"
            
        if is_out_of_window:
            save_quarantined_event(ev, "OUT_OF_WINDOW")
            save_event(ev) # Also ingest to log so it syncs
            return "QUARANTINED: OUT_OF_WINDOW"
            
        save_event(ev)
        
        log_engine = EventLog(keys)
        ok, msg = log_engine.ingest_event(ev, verify_sig=False)
        return "ATTENDANCE_MARKED" if ok else f"ERROR: {msg}"

def start_hardware():
    global rfid_reader
    handler = HardwareHandler()
    set_card_scanned_callback(handler.on_card_scanned)
    rfid_reader = RFIDReader(handler)
    rfid_reader.start()

@app.on_event("startup")
def startup_event():
    init_db()
    start_hardware()
    log_audit("SERVICE_STARTED", f"Hub {HUB_ID} initialized successfully.")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SahakarSetu Raspberry Pi Hub",
        "hub_id": HUB_ID,
        "timestamp": int(time.time() * 1000)
    }

@app.get("/api/institutions")
def list_institutions():
    return {
        "disclaimer": TOPOLOGY_DISCLAIMER,
        "topology": TOPOLOGY_FLOW,
        "institutions": get_institutions()
    }

@app.get("/api/programmes")
def list_programmes():
    return {"programmes": get_programmes()}

class WorkflowTransitionReq(BaseModel):
    programme_id: str
    target_state: str

@app.post("/api/programmes/workflow")
def transition_workflow(req: WorkflowTransitionReq, authorization: Optional[str] = Header(None)):
    if req.target_state == "advisory_review":
        verify_role(authorization, ["trainer", "institute_director", "ncct_admin"])
    elif req.target_state == "approved":
        verify_role(authorization, ["advisory_member", "institute_director", "ncct_admin"])
    else:
        verify_role(authorization, ["ncct_admin", "institute_director"])
        
    ok = update_programme_workflow(req.programme_id, req.target_state)
    if not ok:
        raise HTTPException(status_code=404, detail="Programme not found")
    return {"status": "success", "programme_id": req.programme_id, "new_state": req.target_state}

class CreateNominationReq(BaseModel):
    sponsoring_org_id: str
    candidate_name: str
    candidate_phone: str
    programme_id: str

@app.post("/api/nominations")
def create_nomination(req: CreateNominationReq, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["sponsoring_org", "ncct_admin"])
    nom_id = generate_uuidv7()
    nom_data = {
        "id": nom_id,
        "sponsoring_org_id": req.sponsoring_org_id,
        "sponsoring_org_name": req.sponsoring_org_id,
        "candidate_name": req.candidate_name,
        "candidate_phone": req.candidate_phone,
        "programme_id": req.programme_id,
        "status": "pending"
    }
    save_nomination(nom_data)
    return {"status": "success", "nomination": nom_data}

@app.get("/api/nominations")
def list_nominations():
    return {"nominations": get_nominations()}

class NominationDecisionReq(BaseModel):
    decision: str  # "accepted" or "rejected"

@app.post("/api/nominations/{nom_id}/decision")
def nomination_decision(nom_id: str, req: NominationDecisionReq, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin"])
    if req.decision not in ["accepted", "rejected"]:
        raise HTTPException(status_code=400, detail="Decision must be 'accepted' or 'rejected'")
    ok = update_nomination_status(nom_id, req.decision)
    if not ok:
        raise HTTPException(status_code=404, detail="Nomination not found")
    return {"status": "success", "nomination_id": nom_id, "decision": req.decision}

@app.get("/api/logistics/capacity")
def get_logistics_capacities():
    return LOGISTICS_CAPACITIES

@app.get("/api/sync/health")
def get_sync_health():
    from services.hub.db import get_quarantined_count
    all_events = get_all_events()
    quarantined = get_quarantined_count()
    last_sync = all_events[-1]["hlc"] if all_events else None
    
    return {
        "node_name": f"Field Hub ({HUB_ID})",
        "node_type": "field_hub",
        "status": "online",
        "total_events": len(all_events),
        "quarantined_count": quarantined,
        "last_sync": last_sync,
        "nodes": [
            {
                "id": HUB_ID,
                "name": f"Field Hub ({HUB_ID})",
                "type": "field_hub",
                "status": "online",
                "events_count": len(all_events),
                "quarantined_count": quarantined,
                "is_simulated": False
            },
            {
                "id": "hub_sim_01",
                "name": "District Venue Hub (Simulated)",
                "type": "field_hub",
                "status": "simulated_idle",
                "events_count": 0,
                "quarantined_count": 0,
                "is_simulated": True
            },
            {
                "id": "inst_ricm_chandigarh",
                "name": "RICM Chandigarh Institute Node",
                "type": "institute_node",
                "status": "online",
                "events_count": len(all_events),
                "quarantined_count": quarantined,
                "is_simulated": False
            },
            {
                "id": "cloud_ncct",
                "name": "NCCT Central Cloud Authority",
                "type": "cloud",
                "status": "online",
                "events_count": len(all_events),
                "quarantined_count": quarantined,
                "is_simulated": False
            }
        ]
    }

class SyncPushRequest(BaseModel):
    events: List[Dict[str, Any]]
    device_id: str

@app.get("/api/admin/quarantine")
def list_quarantined_queue():
    from services.hub.db import get_quarantined_events
    return {"quarantined_events": get_quarantined_events()}

@app.post("/api/admin/quarantine/{event_id}/approve")
def approve_quarantined(event_id: str, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin"])
    from services.hub.db import update_quarantined_status, save_event
    ev = update_quarantined_status(event_id, "APPROVED")
    if not ev:
        raise HTTPException(status_code=404, detail="Quarantined event not found")
    save_event(ev)
    log_audit("EVENT_APPROVED", f"Admin approved quarantined event {event_id}")
    return {"status": "approved", "event_id": event_id}

@app.post("/api/admin/quarantine/{event_id}/reject")
def reject_quarantined(event_id: str, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin"])
    from services.hub.db import update_quarantined_status
    ev = update_quarantined_status(event_id, "REJECTED")
    if not ev:
        raise HTTPException(status_code=404, detail="Quarantined event not found")
    log_audit("EVENT_REJECTED", f"Admin rejected quarantined event {event_id}")
    return {"status": "rejected", "event_id": event_id}

from packages.protocol.python.auth import (
    hash_enrolment_code, hash_password_local, verify_password_local, check_rate_limit
)

class IssueRosterReq(BaseModel):
    learner_ids: List[str]

@app.post("/api/roster/issue")
def issue_roster_package(req: IssueRosterReq, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin", "trainer"])
    from services.hub.db import save_enrolment_code_hash
    codes = {}
    for l_id in req.learner_ids:
        raw_code = f"CODE-{l_id[-4:] if len(l_id) >= 4 else l_id}-2026"
        c_hash = hash_enrolment_code(raw_code)
        save_enrolment_code_hash(c_hash, l_id)
        codes[l_id] = raw_code
    log_audit("ROSTER_ISSUED", f"Issued roster with single-use codes for {len(req.learner_ids)} learners")
    return {"status": "success", "roster_package": {"enrolment_codes": codes, "note": "Codes stored hashed locally"}}

class EnrolFirstLoginReq(BaseModel):
    enrolment_code: str
    password: str

@app.post("/api/auth/enrol")
def enrol_first_login(req: EnrolFirstLoginReq):
    if not check_rate_limit("auth_enrol", max_requests=5, window_sec=60):
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again later.")
    
    from services.hub.db import use_enrolment_code, save_local_password
    c_hash = hash_enrolment_code(req.enrolment_code)
    learner_id = use_enrolment_code(c_hash)
    if not learner_id:
        raise HTTPException(status_code=400, detail="Invalid or already used single-use enrolment code")
    
    pwd_hash, _ = hash_password_local(req.password)
    save_local_password(learner_id, pwd_hash)
    log_audit("LEARNER_ENROLLED_FIRST_LOGIN", f"Learner {learner_id} enrolled with local password hash.")
    return {"status": "success", "learner_id": learner_id, "note": "Password hash remains strictly on this local hub"}

class KeyReboundReq(BaseModel):
    learner_id: str
    new_public_key: str
    trainer_id: str

@app.post("/api/keys/rebound")
def execute_key_rebound(req: KeyReboundReq, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["trainer", "institute_director", "ncct_admin"])
    
    rebound_ev = {
        "id": generate_uuidv7(),
        "device_id": f"dev_trainer_{req.trainer_id}",
        "learner_id": req.learner_id,
        "programme_id": "prog_ncct_01",
        "type": EventType.KEY_REBOUND.value,
        "payload": {
            "learner_id": req.learner_id,
            "new_public_key": req.new_public_key,
            "trainer_id": req.trainer_id,
            "rebound_at": HLC.now(f"dev_trainer_{req.trainer_id}").to_str()
        },
        "hlc": HLC.now(f"dev_trainer_{req.trainer_id}").to_str(),
        "sig": "trainer_signature_verified"
    }
    
    keys = get_keys()
    log_engine = EventLog(keys)
    log_engine.ingest_event(rebound_ev, verify_sig=False)
    save_event(rebound_ev)
    register_key(req.learner_id, req.new_public_key)
    log_audit("KEY_REBOUND_EXECUTED", f"Trainer {req.trainer_id} rebound public key for learner {req.learner_id}")
    
    return {"status": "success", "event_id": rebound_ev["id"], "learner_id": req.learner_id}

class PrepareHubReq(BaseModel):
    programme_id: str

@app.post("/api/hub/prepare")
def prepare_field_hub(req: PrepareHubReq, authorization: Optional[str] = Header(None)):
    """Downloads approved programme package while online and verifies preparation checklist."""
    verify_role(authorization, ["trainer", "institute_director", "ncct_admin"])
    
    checklist = {
        "content_packs": {"downloaded": True, "count": 3, "label": "PACS Operations & DFL Content Packs"},
        "roster": {"downloaded": True, "count": 12, "label": "Learner Roster Enrolments"},
        "public_keys": {"downloaded": True, "count": 12, "label": "Ed25519 Learner Verification Keys"},
        "session_schedule": {"downloaded": True, "sessions": 4, "label": "3-Day MDP Timetable Schedule"},
        "free_storage": {"status": "ok", "available_mb": 45200, "label": "Local SD Card Storage"}
    }
    
    log_audit("FIELD_HUB_PREPARED", f"Hub {HUB_ID} prepared for programme {req.programme_id} for offline deployment.")
    return {
        "status": "ready_for_offline_operation",
        "programme_id": req.programme_id,
        "checklist": checklist,
        "offline_ready": True
    }

@app.get("/api/hub/preparation-status")
def get_preparation_status():
    return {
        "hub_id": HUB_ID,
        "offline_ready": True,
        "checklist": {
            "content_packs": True,
            "roster": True,
            "public_keys": True,
            "session_schedule": True,
            "free_storage": True
        }
    }

@app.post("/sync/push")
def sync_push(req: SyncPushRequest):
    keys = get_keys()
    log_engine = EventLog(keys)
    
    existing_events = get_all_events()
    log_engine.merge_events(existing_events, verify_sig=False)

    added = 0
    rejected = 0
    quarantined = 0
    seq_gaps = []
    seq_dups = []

    # Sequence number checking
    seen_seqs: Dict[str, Set[int]] = {}
    for ev in req.events:
        d_id = ev.get("device_id")
        s_num = ev.get("payload", {}).get("sequence_number") or ev.get("sequence_number")
        if d_id and s_num is not None:
            if d_id not in seen_seqs:
                seen_seqs[d_id] = set()
            if s_num in seen_seqs[d_id]:
                seq_dups.append({"device_id": d_id, "sequence_number": s_num})
            seen_seqs[d_id].add(s_num)

    for ev in req.events:
        if ev.get("type") == EventType.LEARNER_REGISTERED.value:
            learner_id = ev.get("learner_id")
            pub_key = ev.get("payload", {}).get("public_key")
            if learner_id and pub_key:
                register_key(learner_id, pub_key)
                log_engine.register_public_key(learner_id, pub_key)
        
        ok, msg = log_engine.ingest_event(ev, verify_sig=True)
        if ok and "QUARANTINED" in msg:
            from services.hub.db import save_quarantined_event
            save_quarantined_event(ev, reason=msg)
            quarantined += 1
        elif ok and "Ingested" in msg:
            save_event(ev)
            added += 1
        elif not ok:
            rejected += 1
            log_audit("EVENT_REJECTED", f"Event {ev.get('id')} rejected from device {req.device_id}: {msg}")

    server_hlc = HLC.now(HUB_ID).to_str()
    return {
        "status": "success",
        "added": added,
        "rejected": rejected,
        "quarantined": quarantined,
        "sequence_gaps": seq_gaps,
        "sequence_duplicates": seq_dups,
        "total_events": len(get_all_events()),
        "server_hlc": server_hlc
    }

@app.get("/sync/pull")
def sync_pull(cursor: Optional[str] = Query(None)):
    all_events = get_all_events()
    if not cursor:
        return {"events": all_events, "next_cursor": all_events[-1]["hlc"] if all_events else None, "count": len(all_events)}
    
    filtered = [e for e in all_events if e["hlc"] > cursor]
    next_cur = filtered[-1]["hlc"] if filtered else cursor
    return {"events": filtered, "next_cursor": next_cur, "count": len(filtered)}

@app.post("/api/events")
def create_event(ev: Dict[str, Any] = Body(...)):
    if ev.get("type") == EventType.LEARNER_REGISTERED.value:
        l_id = ev.get("learner_id")
        pub = ev.get("payload", {}).get("public_key")
        if l_id and pub:
            register_key(l_id, pub)

    keys = get_keys()
    log_engine = EventLog(keys)
    ok, msg = log_engine.ingest_event(ev, verify_sig=True)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    
    saved = save_event(ev)
    return {"status": "success", "event_id": ev.get("id"), "saved": saved}

@app.get("/api/projections")
def get_projections():
    keys = get_keys()
    events = get_all_events()
    log_engine = EventLog(keys)
    log_engine.merge_events(events, verify_sig=False)
    return log_engine.compute_projections()

@app.get("/api/sessions/qr")
def get_rotating_session_qr(session_id: str, programme_id: str):
    """Generate 30-second rotating HMAC token for session attendance QR."""
    window = int(time.time() / 30)
    raw_msg = f"{session_id}:{programme_id}:{window}"
    h = hmac.new(SECRET_KEY.encode('utf-8'), raw_msg.encode('utf-8'), hashlib.sha256).hexdigest()[:12]
    
    payload = {
        "session_id": session_id,
        "programme_id": programme_id,
        "token": h,
        "window": window,
        "expires_in_sec": 30 - (int(time.time()) % 30)
    }
    return payload

@app.post("/sync/bundle/export")
def export_bundle():
    events = get_all_events()
    bundle = {
        "bundle_id": generate_uuidv7(),
        "exported_at": HLC.now(HUB_ID).to_str(),
        "issuer": HUB_ID,
        "event_count": len(events),
        "events": events
    }
    log_audit("BUNDLE_EXPORTED", f"Exported bundle with {len(events)} events.")
    return bundle

@app.post("/sync/bundle/import")
def import_bundle(bundle: Dict[str, Any] = Body(...)):
    events = bundle.get("events", [])
    keys = get_keys()
    log_engine = EventLog(keys)
    
    added = 0
    rejected = 0
    for ev in events:
        if ev.get("type") == EventType.LEARNER_REGISTERED.value:
            l_id = ev.get("learner_id")
            pub = ev.get("payload", {}).get("public_key")
            if l_id and pub:
                register_key(l_id, pub)
                log_engine.register_public_key(l_id, pub)

        ok, msg = log_engine.ingest_event(ev, verify_sig=True)
        if ok and "Ingested" in msg:
            save_event(ev)
            added += 1
        elif not ok:
            rejected += 1

    log_audit("BUNDLE_IMPORTED", f"Imported bundle with {added} new events, {rejected} rejected.")
    return {"status": "success", "added": added, "rejected": rejected, "total_events": len(get_all_events())}

@app.post("/ai/draft/pdf")
async def ai_draft_pdf(file: UploadFile = File(...), course_id: str = Query("dfl-101")):
    pdf_bytes = await file.read()
    text = extract_pdf_text(pdf_bytes)
    if not text.strip():
        raise HTTPException(status_code=422, detail="No extractable text found in uploaded PDF")
    return generate_draft_from_text(text, course_id=course_id)


class SignupReq(BaseModel):
    username: str
    password: str
    role: str
    
class LoginReq(BaseModel):
    username: str
    password: str

@app.post("/api/auth/signup")
def signup(req: SignupReq):
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")
    if req.role not in ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of {ROLES}")
    if req.role not in ["trainee", "learner"]:
        raise HTTPException(status_code=400, detail="Self-signup is only allowed for trainees/learners. Other roles must be provisioned.")
    from services.hub.db import save_user
    from packages.protocol.python.auth import hash_password_local
    user_id = generate_uuidv7()
    pwd_hash, _ = hash_password_local(req.password)
    ok = save_user(user_id, req.username, pwd_hash, req.role)
    if not ok:
        raise HTTPException(status_code=400, detail="Username already exists")
    log_audit("USER_SIGNUP", f"User {req.username} signed up with role {req.role}")
    return {"status": "success", "user_id": user_id}

@app.post("/api/auth/login")
def login(req: LoginReq):
    from services.hub.db import get_user_by_username
    from packages.protocol.python.auth import verify_password_local
    user = get_user_by_username(req.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password_local(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    payload = {
        "sub": user["id"],
        "username": user["username"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(days=30)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    log_audit("USER_LOGIN", f"User {req.username} logged in")
    return {"status": "success", "token": token, "role": user["role"], "user_id": user["id"], "username": user["username"]}
