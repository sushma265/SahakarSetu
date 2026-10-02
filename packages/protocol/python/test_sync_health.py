from fastapi.testclient import TestClient
from services.hub.main import app as hub_app
from services.cloud.main import app as cloud_app

client_hub = TestClient(hub_app)
client_cloud = TestClient(cloud_app)

def test_sync_health_hub_endpoint():
    res = client_hub.get("/api/sync/health")
    assert res.status_code == 200
    data = res.json()
    assert "node_name" in data
    assert data["node_type"] == "field_hub"
    assert "quarantined_count" in data
    assert "nodes" in data
    simulated_nodes = [n for n in data["nodes"] if n.get("is_simulated")]
    assert len(simulated_nodes) > 0
    for sn in simulated_nodes:
        assert sn["status"] == "simulated_idle" or "Simulated" in sn["name"]

def test_sync_health_cloud_endpoint():
    res = client_cloud.get("/api/sync/health")
    assert res.status_code == 200
    data = res.json()
    assert data["node_type"] == "cloud"
    assert "quarantined_count" in data
    assert "nodes" in data
    simulated_nodes = [n for n in data["nodes"] if n.get("is_simulated")]
    assert len(simulated_nodes) > 0
