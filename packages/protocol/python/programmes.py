from typing import List, Dict, Any

PROGRAMME_TYPES = {
    "PGDM": {"name": "Post Graduate Diploma in Management", "duration": "2 years"},
    "DCBM": {"name": "Diploma in Cooperative Business Management", "duration": "36 weeks"},
    "HDCM": {"name": "Higher Diploma in Cooperative Management", "duration": "26/36/52 weeks"},
    "SECTORAL_DIPLOMA": {"name": "Sectoral Diploma", "duration": "10-12 weeks"},
    "MDP": {"name": "Management Development Programme", "duration": "3-5 days"},
    "SHORT_TERM": {"name": "Short-term programme", "duration": "1-2 days"}
}

DELIVERY_MODES = ["on_campus", "off_campus"]  # off_campus runs entirely on portable hub
WORKFLOW_STATES = ["draft", "advisory_review", "approved"]

ROLES = [
    "ncct_admin",
    "institute_director",
    "trainer",
    "advisory_member",
    "sponsoring_org",
    "trainee",
    "employer",
    "verify",
    "bench"
]

LOGISTICS_CAPACITIES = {
    "hostel": 120,
    "pgdm_hostel": 75,
    "auditorium": 200,
    "disclaimer": "Sample data, illustrative"
}

SEED_PROGRAMMES: List[Dict[str, Any]] = [
    {
        "id": "prog_pgdm_01",
        "title": "PGDM in Cooperative Management",
        "type": "PGDM",
        "duration": "2 years",
        "delivery_mode": "on_campus",
        "workflow_state": "approved"
    },
    {
        "id": "prog_hdcm_01",
        "title": "Higher Diploma in Cooperative Management (HDCM)",
        "type": "HDCM",
        "duration": "36 weeks",
        "delivery_mode": "on_campus",
        "workflow_state": "approved"
    },
    {
        "id": "prog_mdp_pacs",
        "title": "PACS Operations & Digital Governance (MDP)",
        "type": "MDP",
        "duration": "3-5 days",
        "delivery_mode": "off_campus",
        "workflow_state": "approved"
    },
    {
        "id": "prog_draft_01",
        "title": "Advanced Sectoral Diploma in Credit Cooperatives",
        "type": "SECTORAL_DIPLOMA",
        "duration": "12 weeks",
        "delivery_mode": "on_campus",
        "workflow_state": "draft"
    }
]

SEED_NOMINATIONS: List[Dict[str, Any]] = [
    {
        "id": "nom_01",
        "sponsoring_org_id": "sp_org_state_coop",
        "sponsoring_org_name": "State Cooperative Department (Sponsoring)",
        "candidate_name": "Suresh Kumar",
        "candidate_phone": "+919811122233",
        "programme_id": "prog_mdp_pacs",
        "status": "pending"
    },
    {
        "id": "nom_02",
        "sponsoring_org_id": "sp_org_pacs_fed",
        "sponsoring_org_name": "PACS Cooperative Union (Sponsoring)",
        "candidate_name": "Meena Kumari",
        "candidate_phone": "+919811122244",
        "programme_id": "prog_mdp_pacs",
        "status": "accepted"
    }
]
