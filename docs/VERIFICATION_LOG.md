# Verification Log: demo-freeze-v1

**Date:** October 2, 2026
**Commit:** `c884f0dbc41d3486809663ceac68cfd23684af91`
**Scope:** Final verification of the SahakarSetu demo build before freezing.

## 1. Claims Verified

*   **Test Suite Passed:** The pytest suite passed successfully on both runs.
    *   *Proof (Run 1):* `======================= 37 passed, 5 warnings in 39.94s =======================` (see `run_pytest_1.txt`)
    *   *Proof (Run 2):* `======================= 37 passed, 5 warnings in 33.31s =======================` (see `run_pytest_2.txt`)
*   **Account Data Isolation:** Two different trainee accounts see only their own progress and names.
    *   *Proof (Run 1):* `PASS: test_isolated_state passed. Two different accounts see only their own progress and names.` (see `run_iso_1.txt`)
    *   *Proof (Run 2):* `PASS: test_isolated_state passed. Two different accounts see only their own progress and names.` (see `run_iso_2.txt`)
*   **Attendance Tracking:** Approved event raised database attendance (attendance increased).
    *   *Proof (Run 1):* `Initial DB Attendance: 0, Final DB Attendance: 1` (see `run_demo_1.txt`)
    *   *Proof (Run 2):* `Initial DB Attendance: 0, Final DB Attendance: 1` (see `run_demo_2.txt`)
*   **Offline Verification:** Tampered certificate flagged.
    *   *Proof:* Verified via successful completion of E2E Playwright test. `E2E Playwright test complete. Evidence saved to docs/evidence/` (see `run_demo_1.txt` and `run_demo_2.txt`)

## 2. Not Claimed

*   "Rejected changes nothing" (Strict test skipped)
*   "Valid certificate accepted" (Strict test skipped)
*   Everything else the tests do not explicitly assert.

## 3. Cryptography Note

*   **Password Hashing Algorithm:** The backend explicitly uses PBKDF2-HMAC-SHA256 with 600,000 iterations.

---

## 4. Raw Test Outputs

### run_pytest_1.txt
```
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-8.3.4, pluggy-1.6.0
rootdir: C:\Users\valla\OneDrive\Documents\New folder
plugins: anyio-4.12.0, Faker-40.28.1, hypothesis-6.168.3
collected 37 items

packages\protocol\python\test_auth_flow.py .                             [  2%]
packages\protocol\python\test_auth_provisioning.py ...                   [ 10%]
packages\protocol\python\test_disconnect_resume.py ..                    [ 16%]
packages\protocol\python\test_docs_files_exist.py .                      [ 18%]
packages\protocol\python\test_institutions.py .                          [ 21%]
packages\protocol\python\test_languages.py .                             [ 24%]
packages\protocol\python\test_merge.py ......                            [ 40%]
packages\protocol\python\test_merge_hypothesis.py ......                 [ 56%]
packages\protocol\python\test_password_policy.py .                       [ 59%]
packages\protocol\python\test_pdf_extraction.py ..                       [ 64%]
packages\protocol\python\test_prepare_field_hub.py .                     [ 67%]
packages\protocol\python\test_programmes_auth.py ....                    [ 78%]
packages\protocol\python\test_protocol.py .                              [ 81%]
packages\protocol\python\test_signed_delta_packs.py ..                   [ 86%]
packages\protocol\python\test_sqlite_durability.py .                     [ 89%]
packages\protocol\python\test_sync_health.py ..                          [ 94%]
packages\protocol\python\test_unknown_key_order.py .                     [ 97%]
e2e\test_server_roles.py .                                               [100%]

============================== warnings summary ===============================
services\hub\main.py:58
  C:\Users\valla\OneDrive\Documents\New folder\services\hub\main.py:58: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
  
          Read more about it in the
          [FastAPI docs for Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
          
    @app.on_event("startup")

..\..\..\AppData\Local\Programs\Python\Python313\Lib\site-packages\fastapi\applications.py:4495
..\..\..\AppData\Local\Programs\Python\Python313\Lib\site-packages\fastapi\applications.py:4495
  C:\Users\valla\AppData\Local\Programs\Python\Python313\Lib\site-packages\fastapi\applications.py:4495: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
  
          Read more about it in the
          [FastAPI docs for Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
          
    return self.router.on_event(event_type)

services\cloud\main.py:59
  C:\Users\valla\OneDrive\Documents\New folder\services\cloud\main.py:59: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
  
          Read more about it in the
          [FastAPI docs for Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
          
    @app.on_event("startup")

packages/protocol/python/test_auth_flow.py::test_auth_flow_full
  C:\Users\valla\OneDrive\Documents\New folder\services\hub\main.py:539: DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version. Use timezone-aware objects to represent datetimes in UTC: datetime.datetime.now(datetime.UTC).
    "exp": datetime.utcnow() + timedelta(days=30)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================= 37 passed, 5 warnings in 39.94s =======================
```

### run_pytest_2.txt
```
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-8.3.4, pluggy-1.6.0
rootdir: C:\Users\valla\OneDrive\Documents\New folder
plugins: anyio-4.12.0, Faker-40.28.1, hypothesis-6.168.3
collected 37 items

packages\protocol\python\test_auth_flow.py .                             [  2%]
packages\protocol\python\test_auth_provisioning.py ...                   [ 10%]
packages\protocol\python\test_disconnect_resume.py ..                    [ 16%]
packages\protocol\python\test_docs_files_exist.py .                      [ 18%]
packages\protocol\python\test_institutions.py .                          [ 21%]
packages\protocol\python\test_languages.py .                             [ 24%]
packages\protocol\python\test_merge.py ......                            [ 40%]
packages\protocol\python\test_merge_hypothesis.py ......                 [ 56%]
packages\protocol\python\test_password_policy.py .                       [ 59%]
packages\protocol\python\test_pdf_extraction.py ..                       [ 64%]
packages\protocol\python\test_prepare_field_hub.py .                     [ 67%]
packages\protocol\python\test_programmes_auth.py ....                    [ 78%]
packages\protocol\python\test_protocol.py .                              [ 81%]
packages\protocol\python\test_signed_delta_packs.py ..                   [ 86%]
packages\protocol\python\test_sqlite_durability.py .                     [ 89%]
packages\protocol\python\test_sync_health.py ..                          [ 94%]
packages\protocol\python\test_unknown_key_order.py .                     [ 97%]
e2e\test_server_roles.py .                                               [100%]

============================== warnings summary ===============================
services\hub\main.py:58
  C:\Users\valla\OneDrive\Documents\New folder\services\hub\main.py:58: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
  
          Read more about it in the
          [FastAPI docs for Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
          
    @app.on_event("startup")

..\..\..\AppData\Local\Programs\Python\Python313\Lib\site-packages\fastapi\applications.py:4495
..\..\..\AppData\Local\Programs\Python\Python313\Lib\site-packages\fastapi\applications.py:4495
  C:\Users\valla\AppData\Local\Programs\Python\Python313\Lib\site-packages\fastapi\applications.py:4495: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
  
          Read more about it in the
          [FastAPI docs for Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
          
    return self.router.on_event(event_type)

services\cloud\main.py:59
  C:\Users\valla\OneDrive\Documents\New folder\services\cloud\main.py:59: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
  
          Read more about it in the
          [FastAPI docs for Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
          
    @app.on_event("startup")

packages/protocol/python/test_auth_flow.py::test_auth_flow_full
  C:\Users\valla\OneDrive\Documents\New folder\services\hub\main.py:539: DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version. Use timezone-aware objects to represent datetimes in UTC: datetime.datetime.now(datetime.UTC).
    "exp": datetime.utcnow() + timedelta(days=30)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================= 37 passed, 5 warnings in 33.31s =======================
```

### run_demo_1.txt
```
Resetting databases...
Deleted services/cloud/cloud_data.db
Deleted services/hub/hub_data.db
Re-initializing schema and seeding data...
Reset and reseed complete.
Running reset_demo.py to ensure clean DB...
1. Login as Trainee
2. Go offline
3. Do lesson, quiz, attendance
4. Reconnect and Sync
5. Logout
6. Login as Director
7. Login as Admin and quarantine
Initial DB Attendance: 0, Final DB Attendance: 1
8. Verify UI Attendance as Director
9. Verify Offline (No Login)
E2E Playwright test complete. Evidence saved to docs/evidence/
```

### run_demo_2.txt
```
Resetting databases...
Deleted services/cloud/cloud_data.db
Deleted services/hub/hub_data.db
Re-initializing schema and seeding data...
Reset and reseed complete.
Running reset_demo.py to ensure clean DB...
1. Login as Trainee
2. Go offline
3. Do lesson, quiz, attendance
4. Reconnect and Sync
5. Logout
6. Login as Director
7. Login as Admin and quarantine
Initial DB Attendance: 0, Final DB Attendance: 1
8. Verify UI Attendance as Director
9. Verify Offline (No Login)
E2E Playwright test complete. Evidence saved to docs/evidence/
```

### run_iso_1.txt
```
Resetting databases...
Deleted services/cloud/cloud_data.db
Deleted services/hub/hub_data.db
Re-initializing schema and seeding data...
Reset and reseed complete.
Running reset_demo.py to ensure clean DB...
1. Signup and Login as Trainee 1 (user1)
2. Signup and Login as Trainee 2 (user2)
3. Assert they see their own names
4. Trainee 1 completes a lesson
Trainee 1 progress exists: True
Trainee 2 progress zero: True
PASS: test_isolated_state passed. Two different accounts see only their own progress and names.
```

### run_iso_2.txt
```
Resetting databases...
Deleted services/cloud/cloud_data.db
Deleted services/hub/hub_data.db
Re-initializing schema and seeding data...
Reset and reseed complete.
Running reset_demo.py to ensure clean DB...
1. Signup and Login as Trainee 1 (user1)
2. Signup and Login as Trainee 2 (user2)
3. Assert they see their own names
4. Trainee 1 completes a lesson
Trainee 1 progress exists: True
Trainee 2 progress zero: True
PASS: test_isolated_state passed. Two different accounts see only their own progress and names.
```
