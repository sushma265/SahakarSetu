from packages.protocol.python.institutions import INSTITUTIONS_SEED, TOPOLOGY_DISCLAIMER, TOPOLOGY_FLOW

def test_institution_hierarchy_rules():
    inst_dict = {i["id"]: i for i in INSTITUTIONS_SEED}
    
    # 1 HQ, 1 VAMNICOM, 5 RICMs, 14 ICMs = 20 institutes
    institutes = [i for i in INSTITUTIONS_SEED if i["type"] in ("ncct_hq", "national_institute", "regional_institute", "state_institute")]
    assert len(institutes) == 21  # HQ + 1 VAMNICOM + 5 RICMs + 14 ICMs = 21 nodes
    
    hq_node = [i for i in institutes if i["type"] == "ncct_hq"][0]
    assert hq_node["id"] == "inst_ncct_hq"
    
    non_hq_institutes = [i for i in institutes if i["type"] != "ncct_hq"]
    assert len(non_hq_institutes) == 20
    
    # All 20 institutes must have NCCT HQ as parent; do NOT model ICMs as children of RICMs
    for inst in non_hq_institutes:
        assert inst["parent_id"] == "inst_ncct_hq", f"{inst['id']} parent must be inst_ncct_hq"
        
    # Check 2 sponsoring orgs
    sponsoring_orgs = [i for i in INSTITUTIONS_SEED if i["type"] == "sponsoring_org"]
    assert len(sponsoring_orgs) == 2
    
    # Check 2 field hubs attached to an institute, labelled "Simulated"
    field_hubs = [i for i in INSTITUTIONS_SEED if i["type"] == "field_hub"]
    assert len(field_hubs) == 2
    for hub in field_hubs:
        assert "Simulated" in hub["name"]
        assert hub["parent_id"] is not None
        
    # Check no Junior Cooperative Training Centres anywhere
    for i in INSTITUTIONS_SEED:
        assert "Junior" not in i["name"]
        assert "JCTC" not in i["name"]
        
    # Topology disclaimer
    assert TOPOLOGY_DISCLAIMER == "SahakarSetu's proposed topology, not NCCT's existing IT architecture"
    assert "device -> field hub" in TOPOLOGY_FLOW
