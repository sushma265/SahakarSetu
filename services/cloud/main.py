import os
import sys
import json
import base64
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Query, Body, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from services.pdf_extractor import extract_pdf_text, generate_draft_from_text

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from packages.protocol.python.crypto import HLC, generate_uuidv7, generate_key_pair, sign_event, verify_event, canonical_json
from packages.protocol.python.events import EventType
from packages.protocol.python.merge import EventLog
from services.cloud.db import (
    init_db, save_event, get_all_events, register_key, get_keys, set_consent, get_consents, get_institutions,
    get_programmes, update_programme_workflow, get_nominations, save_nomination, update_nomination_status
)
from packages.protocol.python.institutions import TOPOLOGY_DISCLAIMER, TOPOLOGY_FLOW
from packages.protocol.python.programmes import ROLES, LOGISTICS_CAPACITIES
from fastapi import Header

import os
app = FastAPI(title="SahakarSetu NCCT Central Cloud Service", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)



# Fixed NCCT Certificate Authority Ed25519 Key Pair for demo
NCCT_PRIV_KEY_HEX = "1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e7f809"
NCCT_PUB_KEY_HEX = "9cf27170fa4d173d1f3b0631efb702ec947dfedfbfa2efd9dd9be117565d70f0"

import jwt
SECRET_KEY = "NCCT_SAHAKAR_SETU_SECRET_KEY_2026"

def verify_role(authorization: Optional[str], allowed_roles: List[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_role = payload.get("role")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
        
    if not user_role or user_role not in ROLES:
        raise HTTPException(status_code=401, detail=f"Invalid role '{user_role}'")
    if user_role not in allowed_roles:
        raise HTTPException(status_code=403, detail=f"Role '{user_role}' does not have permission for this action")
    return user_role

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SahakarSetu Cloud Authority",
        "ncct_issuer_pubkey": NCCT_PUB_KEY_HEX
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
    from services.cloud.db import get_quarantined_count
    all_events = get_all_events()
    quarantined = get_quarantined_count()
    last_sync = all_events[-1]["hlc"] if all_events else None
    
    return {
        "node_name": "NCCT Central Cloud Authority",
        "node_type": "cloud",
        "status": "online",
        "total_events": len(all_events),
        "quarantined_count": quarantined,
        "last_sync": last_sync,
        "nodes": [
            {
                "id": "CLOUD_NCCT",
                "name": "NCCT Central Cloud Authority",
                "type": "cloud",
                "status": "online",
                "events_count": len(all_events),
                "quarantined_count": quarantined,
                "is_simulated": False
            },
            {
                "id": "inst_ricm_chandigarh",
                "name": "RICM Chandigarh Institute Node",
                "type": "institute_node",
                "status": "online",
                "events_count": len(all_events),
                "quarantined_count": 0,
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
                "id": "hub_sim_02",
                "name": "Village PACS Hub (Simulated)",
                "type": "field_hub",
                "status": "simulated_idle",
                "events_count": 0,
                "quarantined_count": 0,
                "is_simulated": True
            }
        ]
    }

class SyncPushRequest(BaseModel):
    events: List[Dict[str, Any]]
    device_id: str

@app.get("/api/admin/quarantine")
def list_quarantined_queue(authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin"])
    from services.cloud.db import get_quarantined_events
    return {"quarantined_events": get_quarantined_events()}

@app.post("/api/admin/quarantine/{event_id}/approve")
def approve_quarantined(event_id: str, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin"])
    from services.cloud.db import update_quarantined_status, save_event
    ev = update_quarantined_status(event_id, "APPROVED")
    if not ev:
        raise HTTPException(status_code=404, detail="Quarantined event not found")
    save_event(ev)
    return {"status": "approved", "event_id": event_id}

@app.post("/api/admin/quarantine/{event_id}/reject")
def reject_quarantined(event_id: str, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["institute_director", "ncct_admin"])
    from services.cloud.db import update_quarantined_status
    ev = update_quarantined_status(event_id, "REJECTED")
    if not ev:
        raise HTTPException(status_code=404, detail="Quarantined event not found")
    return {"status": "rejected", "event_id": event_id}

@app.post("/sync/push")
def sync_push(req: SyncPushRequest):
    keys = get_keys()
    log_engine = EventLog(keys)
    
    existing = get_all_events()
    log_engine.merge_events(existing, verify_sig=False)

    added = 0
    rejected = 0
    quarantined = 0
    seq_gaps = []
    seq_dups = []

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
            l_id = ev.get("learner_id")
            pub = ev.get("payload", {}).get("public_key")
            if l_id and pub:
                register_key(l_id, pub)
                log_engine.register_public_key(l_id, pub)

        ok, msg = log_engine.ingest_event(ev, verify_sig=True)
        if ok and "QUARANTINED" in msg:
            from services.cloud.db import save_quarantined_event
            save_quarantined_event(ev, reason=msg)
            quarantined += 1
        elif ok and "Ingested" in msg:
            save_event(ev)
            added += 1
        elif not ok:
            rejected += 1

    return {
        "status": "success",
        "added": added,
        "rejected": rejected,
        "quarantined": quarantined,
        "sequence_gaps": seq_gaps,
        "sequence_duplicates": seq_dups,
        "total_events": len(get_all_events())
    }

@app.get("/sync/pull")
def sync_pull(cursor: Optional[str] = Query(None)):
    all_events = get_all_events()
    if not cursor:
        return {"events": all_events, "next_cursor": all_events[-1]["hlc"] if all_events else None, "count": len(all_events)}
    
    filtered = [e for e in all_events if e["hlc"] > cursor]
    next_cur = filtered[-1]["hlc"] if filtered else cursor
    return {"events": filtered, "next_cursor": next_cur, "count": len(filtered)}

class CertIssueRequest(BaseModel):
    learner_id: str
    course_id: str
    programme_id: str

def base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode('utf-8').rstrip('=')

def base64url_decode(s: str) -> bytes:
    padding = '=' * (4 - (len(s) % 4))
    return base64.urlsafe_b64decode(s + padding)

@app.post("/api/certificates/issue")
def issue_certificate(req: CertIssueRequest):
    """Issues Ed25519 signed compact offline-verifiable QR payload without PII."""
    issued_at = HLC.now("CLOUD_NCCT").to_str()
    compact_payload = {
        "v": 1,
        "learner_id": req.learner_id,
        "course_id": req.course_id,
        "issued_at": issued_at,
        "issuer_id": "NCCT_GOI_01"
    }

    # Compute signature over canonical compact JSON
    sig = sign_event(compact_payload, NCCT_PRIV_KEY_HEX)
    compact_payload["sig"] = sig
    
    qr_str = base64url_encode(json.dumps(compact_payload, sort_keys=True).encode('utf-8'))
    
    # Store CERT_REQUESTED / CERT_ISSUED event
    cert_id = generate_uuidv7()
    cert_event = {
        "id": cert_id,
        "device_id": "CLOUD_NCCT",
        "learner_id": req.learner_id,
        "programme_id": req.programme_id,
        "type": EventType.CERT_REQUESTED.value,
        "payload": {
            "certificate_id": cert_id,
            "course_id": req.course_id,
            "issued_at": issued_at,
            "issuer_id": "NCCT_GOI_01",
            "qr_payload": qr_str
        },
        "hlc": issued_at
    }
    cert_event["sig"] = sign_event(cert_event, NCCT_PRIV_KEY_HEX)
    save_event(cert_event)

    return {
        "status": "issued",
        "certificate_id": cert_id,
        "qr_payload": qr_str,
        "raw_payload": compact_payload,
        "ncct_pub_key": NCCT_PUB_KEY_HEX
    }

@app.get("/api/admin/aggregates")
def get_admin_aggregates(k_threshold: int = Query(5)):
    """NCCT Admin AGGREGATES ONLY with k-anonymity suppression threshold k (default 5)."""
    keys = get_keys()
    events = get_all_events()
    log_engine = EventLog(keys)
    log_engine.merge_events(events, verify_sig=False)
    proj = log_engine.compute_projections()

    learners_by_inst: Dict[str, int] = {}
    for l in proj["learners"].values():
        inst = l.get("institution_id", "UNKNOWN")
        learners_by_inst[inst] = learners_by_inst.get(inst, 0) + 1

    # Apply small-group suppression for counts < k_threshold
    suppressed_inst_counts: Dict[str, Any] = {}
    suppressed_total = 0
    for inst, count in learners_by_inst.items():
        if count < k_threshold:
            suppressed_inst_counts[inst] = f"< {k_threshold} (Suppressed for Privacy)"
            suppressed_total += count
        else:
            suppressed_inst_counts[inst] = count

    total_attendance = len(proj["attendance"])
    total_quizzes = len(proj["quiz_results"])
    passed_quizzes = sum(1 for q in proj["quiz_results"].values() if q["passed"])

    return {
        "k_threshold": k_threshold,
        "total_enrolled": len(proj["learners"]),
        "total_events_logged": proj["total_events"],
        "institutions_enrolment": suppressed_inst_counts,
        "attendance_sessions_recorded": total_attendance,
        "quizzes_attempted": total_quizzes,
        "quizzes_passed": passed_quizzes,
        "certificates_issued": len(proj["certificates"])
    }

@app.post("/api/consent")
def update_consent(learner_id: str = Body(...), consent: bool = Body(...), shared_skills: List[str] = Body(...)):
    set_consent(learner_id, consent, shared_skills)
    return {"status": "success", "learner_id": learner_id}

@app.get("/api/employer/search")
def employer_search(skill: Optional[str] = Query(None), authorization: Optional[str] = Header(None)):
    """Search consented verified claims by skill."""
    verify_role(authorization, ["employer", "ncct_admin"])
    consents = get_consents()
    keys = get_keys()
    events = get_all_events()
    log_engine = EventLog(keys)
    log_engine.merge_events(events, verify_sig=False)
    proj = log_engine.compute_projections()

    results = []
    for l_id, profile in proj["learners"].items():
        c_info = consents.get(l_id, {"consent": True, "skills": ["Digital Financial Literacy", "Cooperative Management"]})
        if c_info["consent"]:
            skills = c_info["skills"]
            if not skill or any(skill.lower() in s.lower() for s in skills):
                # Include earned certificates
                learner_certs = [cert for cert in proj["certificates"].values() if cert["learner_id"] == l_id]
                results.append({
                    "learner_id": l_id,
                    "name": profile.get("name"),
                    "institution_id": profile.get("institution_id"),
                    "skills": skills,
                    "certificates_count": len(learner_certs),
                    "certificates": learner_certs
                })

    return {"count": len(results), "candidates": results}

@app.get("/api/employer/learner/{learner_id}")
def employer_get_learner(learner_id: str, authorization: Optional[str] = Header(None)):
    verify_role(authorization, ["employer", "ncct_admin"])
    consents = get_consents()
    c_info = consents.get(learner_id, {"consent": True})
    print(f"DEBUG: learner_id={learner_id}, c_info={c_info}", flush=True)
    if not c_info.get("consent"):
        raise HTTPException(status_code=403, detail="Employer requesting non-consented data")
    
    # Return mock or simple profile
    keys = get_keys()
    log_engine = EventLog(keys)
    log_engine.merge_events(get_all_events(), verify_sig=False)
    proj = log_engine.compute_projections()
    return proj["learners"].get(learner_id, {"learner_id": learner_id})

@app.post("/ai/draft/pdf")
async def ai_draft_pdf(file: UploadFile = File(...), course_id: str = Query("dfl-101")):
    pdf_bytes = await file.read()
    text = extract_pdf_text(pdf_bytes)
    if not text.strip():
        raise HTTPException(status_code=422, detail="No extractable text found in uploaded PDF")
    return generate_draft_from_text(text, course_id=course_id)



from packages.protocol.python.auth import hash_password_local, verify_password_local
import jwt
from datetime import datetime, timedelta

class SignupReq(BaseModel):
    username: str
    password: str
    role: str
    
class LoginReq(BaseModel):
    username: str
    password: str

SECRET_KEY = "NCCT_SAHAKAR_SETU_SECRET_KEY_2026"

@app.post("/api/auth/signup")
def signup(req: SignupReq):
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")
    if req.role not in ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of {ROLES}")
    if req.role not in ["trainee", "learner"]:
        raise HTTPException(status_code=400, detail="Self-signup is only allowed for trainees/learners. Other roles must be provisioned.")
    from services.cloud.db import save_user
    user_id = generate_uuidv7()
    pwd_hash, _ = hash_password_local(req.password)
    ok = save_user(user_id, req.username, pwd_hash, req.role)
    if not ok:
        raise HTTPException(status_code=400, detail="Username already exists")
    return {"status": "success", "user_id": user_id}

@app.post("/api/auth/login")
def login(req: LoginReq):
    from services.cloud.db import get_user_by_username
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
    return {"status": "success", "token": token, "role": user["role"], "user_id": user["id"], "username": user["username"]}
