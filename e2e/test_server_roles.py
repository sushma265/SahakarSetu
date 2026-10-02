import requests
import subprocess

def test_server_roles():
    print("Running reset_demo.py to ensure clean DB...")
    subprocess.run(["python", "scripts/reset_demo.py"], check=True)

    cloud_url = "http://localhost:8001"

    print("1. Testing 401 without token...")
    resp = requests.get(f"{cloud_url}/api/admin/quarantine")
    assert resp.status_code == 401, f"Expected 401, got {resp.status_code}"

    print("2. Testing 403 for wrong role (trainee requesting admin data)...")
    login_resp = requests.post(f"{cloud_url}/api/auth/login", json={"username": "ramesh", "password": "ramesh123"})
    assert login_resp.status_code == 200
    trainee_token = login_resp.json()["token"]

    resp = requests.get(f"{cloud_url}/api/admin/quarantine", headers={"Authorization": f"Bearer {trainee_token}"})
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}"

    print("3. Testing 403 for employer requesting non-consented data...")
    login_emp = requests.post(f"{cloud_url}/api/auth/login", json={"username": "employer1", "password": "employer123"})
    assert login_emp.status_code == 200
    emp_token = login_emp.json()["token"]

    # Trainee explicitly revokes consent
    rev_resp = requests.post(f"{cloud_url}/api/consent", headers={"Authorization": f"Bearer {trainee_token}"}, json={"learner_id": "learner_1", "consent": False, "shared_skills": []})
    assert rev_resp.status_code == 200

    # Employer tries to access it
    resp = requests.get(f"{cloud_url}/api/employer/learner/learner_1", headers={"Authorization": f"Bearer {emp_token}"})
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}"

    print("4. Testing 403 for employer requesting learner with malformed consent data...")
    resp = requests.get(f"{cloud_url}/api/employer/learner/learner_malformed", headers={"Authorization": f"Bearer {emp_token}"})
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}"

    print("5. Testing 400 for high-privilege self-signup...")
    signup_resp = requests.post(f"{cloud_url}/api/auth/signup", json={"username": "fake_admin", "password": "password123", "role": "ncct_admin"})
    assert signup_resp.status_code == 400, f"Expected 400, got {signup_resp.status_code}"
    
    signup_resp2 = requests.post(f"{cloud_url}/api/auth/signup", json={"username": "fake_trainee", "password": "password123", "role": "trainee"})
    assert signup_resp2.status_code == 200, f"Expected 200, got {signup_resp2.status_code}: {signup_resp2.text}"

    print("PASS: test_server_roles passed successfully.")
if __name__ == "__main__":
    test_server_roles()
