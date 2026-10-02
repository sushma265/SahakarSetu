from typing import List, Dict, Any, Optional

INSTITUTION_TYPES = {
    "NCCT_HQ": "ncct_hq",
    "NATIONAL": "national_institute",
    "REGIONAL": "regional_institute",
    "STATE": "state_institute",
    "FIELD_HUB": "field_hub",
    "SPONSORING_ORG": "sponsoring_org"
}

TOPOLOGY_DISCLAIMER = "SahakarSetu's proposed topology, not NCCT's existing IT architecture"
TOPOLOGY_FLOW = "device -> field hub (training venue) -> institute node (VAMNICOM, RICM or ICM) -> NCCT cloud"

INSTITUTIONS_SEED: List[Dict[str, Any]] = [
    # 1 HQ
    {"id": "inst_ncct_hq", "name": "NCCT HQ New Delhi", "type": "ncct_hq", "parent_id": None},
    
    # 1 National Institute
    {"id": "inst_vamnicom", "name": "VAMNICOM Pune", "type": "national_institute", "parent_id": "inst_ncct_hq"},
    
    # 5 RICMs
    {"id": "inst_ricm_bangalore", "name": "RICM Bangalore", "type": "regional_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_ricm_chandigarh", "name": "RICM Chandigarh", "type": "regional_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_ricm_gandhinagar", "name": "RICM Gandhinagar", "type": "regional_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_ricm_kalyani", "name": "RICM Kalyani", "type": "regional_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_ricm_patna", "name": "RICM Patna", "type": "regional_institute", "parent_id": "inst_ncct_hq"},
    
    # 14 ICMs
    {"id": "inst_icm_bhopal", "name": "ICM Bhopal", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_bhubaneswar", "name": "ICM Bhubaneswar", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_chennai", "name": "ICM Chennai", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_dehradun", "name": "ICM Dehradun", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_guwahati", "name": "ICM Guwahati", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_hyderabad", "name": "ICM Hyderabad", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_imphal", "name": "ICM Imphal", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_jaipur", "name": "ICM Jaipur", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_kannur", "name": "ICM Kannur", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_lucknow", "name": "ICM Lucknow", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_madurai", "name": "ICM Madurai", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_nagpur", "name": "ICM Nagpur", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_pune", "name": "ICM Pune", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    {"id": "inst_icm_thiruvananthapuram", "name": "ICM Thiruvananthapuram", "type": "state_institute", "parent_id": "inst_ncct_hq"},
    
    # 2 Sponsoring Organisations
    {"id": "sp_org_state_coop", "name": "State Cooperative Department (Sponsoring)", "type": "sponsoring_org", "parent_id": None},
    {"id": "sp_org_pacs_fed", "name": "PACS Cooperative Union (Sponsoring)", "type": "sponsoring_org", "parent_id": None},
    
    # 2 Field Hubs attached to an institute, labelled "Simulated"
    {"id": "hub_sim_01", "name": "Field Hub - District Venue (Simulated)", "type": "field_hub", "parent_id": "inst_ricm_chandigarh"},
    {"id": "hub_sim_02", "name": "Field Hub - PACS Venue (Simulated)", "type": "field_hub", "parent_id": "inst_ricm_patna"}
]
